// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.JsonNode;
import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.contracts.v2.*;
import io.smallrye.jwt.build.Jwt;
import java.net.*;
import java.net.http.*;
import java.nio.file.*;
import java.security.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** Real packaged Control, tenant routing, SmallRye JWT and HTTP resources. The fixture seeds directory, device and package state. */
final class ApprovalHttpIntegrationTest {
    private static final String ISSUER = ApprovalQuorumIntegrationTest.ISSUER;
    private static final String API = "/api/control/v1/";
    private final ApprovalQuorumIntegrationTest fixture = new ApprovalQuorumIntegrationTest();
    private final HttpClient client = HttpClient.newBuilder().version(HttpClient.Version.HTTP_1_1)
        .connectTimeout(Duration.ofSeconds(3)).build();
    @TempDir Path temp;
    private EnterpriseOperationTest rig;
    private KeyPair keys;
    private Process server;
    private Path custody;
    private String origin;

    private static int port() throws Exception {
        try (var socket = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"))) {
            return socket.getLocalPort();
        }
    }

    private static KeyPair key() throws Exception {
        var generator = KeyPairGenerator.getInstance("RSA");
        generator.initialize(2048);
        return generator.generateKeyPair();
    }

    private static String protectedFile(Path folder, String name, String content) throws Exception {
        var file = Files.writeString(folder.resolve(name), content);
        if (Files.getFileStore(file).supportsFileAttributeView("posix")) {
            Files.setPosixFilePermissions(file, java.nio.file.attribute.PosixFilePermissions.fromString("rw-------"));
        }
        return file.toString();
    }

    @BeforeEach void start() throws Exception {
        fixture.temp = temp;
        EnterpriseOperationTest.signingKey();
        fixture.setup(true, true, true);
        rig = fixture.rig;
        var alice = io.ololabs.toolgate.control.domain.Ids.Kind.IDENTITY_BINDING.id("identity-alice");
        var identity = (com.fasterxml.jackson.databind.node.ObjectNode)rig.graph.codec.value(rig.graph.entries.get(alice).document());
        identity.put("issuer", ISSUER);
        rig.graph.add(alice.kind(), rig.graph.codec.model(identity.toString(), ControlIdentityBinding.class));
        rig.saveGraph();
        try (var probe = rig.keyPolicySource.getConnection()) {
            String password = System.getenv("CONTROL_TEST_PASSWORD");
            String url = probe.getMetaData().getURL();
            try (var platform = java.sql.DriverManager.getConnection(url, "control_provisioner", password);
                 var host = platform.prepareStatement("INSERT INTO control_tenant_hosts(hostname,tenant_id) VALUES('127.0.0.1',?)")) {
                host.setString(1, rig.gateway.tenant().value());
                host.executeUpdate();
            }
            keys = key();
            int http = port(), management = port();
            origin = "http://127.0.0.1:" + http;
            var runner = Path.of(System.getProperty("toolgate.control.runner"));
            custody = Files.createTempDirectory(runner.getParent().getParent(), "review-http-");
            var builder = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                "-jar", runner.toString()).redirectErrorStream(true).redirectOutput(temp.resolve("control.log").toFile());
            var env = builder.environment();
            env.put("QUARKUS_HTTP_HOST", "127.0.0.1");
            env.put("QUARKUS_HTTP_PORT", Integer.toString(http));
            env.put("QUARKUS_MANAGEMENT_HOST", "127.0.0.1");
            env.put("QUARKUS_MANAGEMENT_PORT", Integer.toString(management));
            env.put("QUARKUS_DATASOURCE_JDBC_URL", url);
            env.put("QUARKUS_DATASOURCE_USERNAME", "control_app");
            env.put("QUARKUS_DATASOURCE_PASSWORD", password);
            env.put("QUARKUS_FLYWAY_USERNAME", "control_migrator");
            env.put("QUARKUS_FLYWAY_PASSWORD", password);
            env.put("TOOLGATE_CONTROL_PLATFORM_USERNAME", "control_provisioner");
            env.put("TOOLGATE_CONTROL_PLATFORM_PASSWORD_PATH", protectedFile(custody, "platform", password));
            env.put("TOOLGATE_CONTROL_DEVELOPMENT_MODE", "true");
            env.put("TOOLGATE_CONTROL_EFFECT_ENABLED", "true");
            env.put("TOOLGATE_CONTROL_EFFECT_KEY_ID", "permit-key");
            var privateKey = Base64.getMimeEncoder(64, new byte[]{10}).encodeToString(EnterpriseOperationTest.key.getEncoded());
            env.put("TOOLGATE_CONTROL_EFFECT_PRIVATE_KEY_PATH", protectedFile(custody, "effect.pem",
                "-----BEGIN " + "PRIVATE KEY-----\n" + privateKey + "\n-----END " + "PRIVATE KEY-----\n"));
            env.put("TOOLGATE_DEFAULT_TENANT_ALIAS", "enterprise");
            env.put("MP_JWT_VERIFY_ISSUER", ISSUER);
            env.put("MP_JWT_VERIFY_AUDIENCES", "toolgate-control");
            var encoded = Base64.getMimeEncoder(64, new byte[]{10}).encodeToString(keys.getPublic().getEncoded());
            env.put("MP_JWT_VERIFY_PUBLICKEY_LOCATION", protectedFile(custody, "public.pem",
                "-----BEGIN PUBLIC KEY-----\n" + encoded + "\n-----END PUBLIC KEY-----\n"));
            server = builder.start();
            var ready = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + management + "/q/health/ready"))
                .timeout(Duration.ofSeconds(3)).build();
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(90);
            while (server.isAlive() && System.nanoTime() < deadline) {
                try {
                    if (client.send(ready, HttpResponse.BodyHandlers.discarding()).statusCode() == 200) return;
                } catch (java.io.IOException starting) { /* wait for the management listener */ }
                Thread.sleep(200);
            }
            fail("Control readiness failed: " + Files.readString(temp.resolve("control.log")).lines().reduce("", (x,y) -> y));
        }
    }

    @AfterEach void stop() throws Exception {
        if (server != null) {
            server.destroy();
            if (!server.waitFor(25, TimeUnit.SECONDS)) server.destroyForcibly().waitFor();
        }
        if (custody != null) {
            Files.deleteIfExists(custody.resolve("platform"));
            Files.deleteIfExists(custody.resolve("public.pem"));
            Files.deleteIfExists(custody.resolve("effect.pem"));
            Files.delete(custody);
        }
    }

    private Map<String,Object> claims(String user) {
        long now = Instant.now().getEpochSecond();
        return new HashMap<>(Map.of("iss", ISSUER, "aud", "toolgate-control", "sub", user + "-subject",
            "tenant_id", rig.gateway.tenant().value(), "user_id", user, "session_epoch", 1L,
            "iat", now, "exp", now + 300, "sid", "sid-" + user));
    }

    private Map<String,Object> evidence(String user, EnterpriseApprovalChallenge challenge) {
        var claims = claims(user);
        claims.put("nonce", challenge.nonce());
        claims.put("auth_time", Instant.now().getEpochSecond());
        claims.put("acr", "urn:example:mfa");
        claims.put("amr", List.of("pwd", "mfa"));
        return claims;
    }

    private JsonNode request(String path, Map<String,Object> claims, String body, String key, int expected) throws Exception {
        return request(path, claims, body, key, expected, keys.getPrivate());
    }

    private JsonNode request(String path, Map<String,Object> claims, String body, String key, int expected, PrivateKey signer) throws Exception {
        var token = Jwt.claims(claims).sign(signer);
        var builder = HttpRequest.newBuilder(URI.create(origin + API + path)).timeout(Duration.ofSeconds(20))
            .header("Authorization", "Bearer " + token);
        if (body != null) builder.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofString(body));
        if (key != null) builder.header("Idempotency-Key", key);
        var response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        assertEquals(expected, response.statusCode(), path + " " + response.body());
        if (expected >= 400) return null;
        assertEquals("no-store", response.headers().firstValue("Cache-Control").orElseThrow());
        return EffectGrantTest.JSON.readTree(response.body());
    }

    private EnterpriseApprovalChallenge challenge(String path, String user, long revision) throws Exception {
        var body = rig.graph.codec.json(new EnterpriseApprovalChallengeRequest(revision, "ask"));
        var issued = request(path + "/challenge", claims(user), body, null, 201);
        return rig.graph.codec.model(issued.toString(), EnterpriseApprovalChallenge.class);
    }

    private String operationDecision(long revision, EnterpriseApprovalChallenge challenge) {
        return rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(revision, "ask", EnterpriseReviewDecision.APPROVE, challenge.id()));
    }

    @Test void signedJsonReviewsRequireTwoIndependentQuorumsAndFreshSessionEvidence() throws Exception {
        var clock = Clock.systemUTC();
        rig.clock = clock;
        rig.operations = new io.ololabs.toolgate.control.application.EnterpriseOperations(rig.store, rig.graph.codec, rig.signer,
            clock, "control", "toolgate-client", 300000, 100);
        EnterpriseConformanceTest.endpoint(rig.store, rig.graph.codec, "device", clock.millis());
        var input = EffectGrantTest.JSON.readTree(rig.graph.codec.json(fixture.f.fixture.base.request("http-review")));
        ((com.fasterxml.jackson.databind.node.ObjectNode)input.path("context")).put("expiresAtUnixMs", clock.millis() + 240000);
        var call = rig.graph.codec.model(input.toString(), EnterpriseInvocationRequest.class);
        var pending = rig.graph.codec.model(fixture.f.fixture.base.submit(call).body(), EnterpriseInvocation.class);
        var approval = fixture.approval(pending.id());
        String op = "approvals/" + approval.id();
        String exact = "access/invocations/" + pending.id() + "/effect-consent";
        var initial = request(op, claims("admin"), null, null, 200);
        assertEquals(2, initial.at("/requirements/0/quorum").asInt());
        assertEquals("payment-mfa", initial.at("/requirements/0/stepUp/id").asText());
        var first = challenge(op, "admin", initial.path("revision").asLong());
        assertEquals("sha256:" + pending.requestDigest(), first.targetDigest());
        assertTrue(first.expiresAtUnixMs() <= pending.expiresAtUnixMs());
        var decision = operationDecision(approval.revision(), first);
        var valid = evidence("admin", first);
        request(op + "/decision", valid, decision, "invalid", 401, key().getPrivate());
        for (var field : List.of("iss", "aud", "exp")) {
            var rejected = new HashMap<>(valid);
            rejected.put(field, field.equals("exp") ? Instant.now().getEpochSecond() - 1 : "foreign");
            request(op + "/decision", rejected, decision, "invalid", 401);
        }
        for (var field : List.of("sid", "nonce", "auth_time", "acr", "amr")) {
            var rejected = new HashMap<>(valid);
            rejected.remove(field);
            rejected.put("mfa", true);
            request(op + "/decision", rejected, decision, "invalid", 403);
            rejected.put(field, switch (field) {
                case "auth_time" -> first.issuedAtUnixMs() / 1000 - 1;
                case "amr" -> List.of("pwd");
                default -> "wrong";
            });
            request(op + "/decision", rejected, decision, "invalid", 403);
        }
        var fractional = new HashMap<>(valid);
        fractional.put("auth_time", Instant.now().getEpochSecond() + 0.5);
        request(op + "/decision", fractional, decision, "invalid", 401);
        var other = new HashMap<>(valid);
        other.put("tenant_id", io.ololabs.toolgate.control.fixtures.Tenants.id("other").value());
        request(op + "/decision", other, decision, "invalid", 403);
        request(op + "/decision", evidence("charlie", first), decision, "invalid", 403);
        var forged = (com.fasterxml.jackson.databind.node.ObjectNode)EffectGrantTest.JSON.readTree(decision);
        forged.put("mfa", true);
        request(op + "/decision", valid, forged.toString(), "invalid", 400);
        assertTrue(fixture.approval(pending.id()).reviews().isEmpty());
        assertThrows(io.ololabs.toolgate.control.application.Failure.class, () -> rig.reserve(pending));
        var accepted = request(op + "/decision", valid, decision, "first", 200);
        assertEquals("PENDING", accepted.path("state").asText());
        assertEquals(accepted, request(op + "/decision", valid, decision, "first", 200));
        var wrongSession = new HashMap<>(valid);
        wrongSession.put("sid", "other-session");
        request(op + "/decision", wrongSession, decision, "first", 403);
        assertEquals(1, fixture.approval(pending.id()).reviews().size());
        request(op + "/decision", valid, decision, "new-key", 409);
        var next = request(op, claims("charlie"), null, null, 200);
        long revision = next.path("revision").asLong();
        var second = challenge(op, "charlie", revision);
        assertEquals("APPROVED", request(op + "/decision", evidence("charlie", second),
            operationDecision(revision, second), "second", 200).path("state").asText());
        assertThrows(io.ololabs.toolgate.control.application.Failure.class, () -> rig.reserve(fixture.f.invocation(pending.id())));
        for (var user : List.of("admin", "charlie")) {
            var view = request(exact, claims(user), null, null, 200);
            String digest = view.path("previewDigest").asText();
            assertEquals(digest, io.ololabs.toolgate.control.application.Canonical.arguments(view.path("preview")));
            assertEquals("olo://" + rig.gateway.tenant().value() + "/conversation/c1",
                view.at("/preview/slots/0/request/body/path").asText());
            long current = view.path("revision").asLong();
            var proof = challenge(exact, user, current);
            assertEquals(digest, proof.targetDigest());
            if (user.equals("admin")) {
                var mismatch = new EffectConsentApprovalRequest(first.targetDigest(), current, "ask", proof.id());
                request(exact + "/approve", evidence(user, proof), rig.graph.codec.json(mismatch), null, 409);
                var wrong = rig.graph.codec.json(new EffectConsentApprovalRequest(digest, current, "ask", first.id()));
                request(exact + "/approve", valid, wrong, null, 403);
            }
            var vote = rig.graph.codec.json(new EffectConsentApprovalRequest(digest, current, "ask", proof.id()));
            var result = request(exact + "/approve", evidence(user, proof), vote, null, 200);
            assertEquals(user.equals("admin") ? "PENDING" : "APPROVED", result.path("state").asText());
            request(exact + "/approve", evidence(user, proof), vote, null, 409);
        }
        assertEquals(EnterpriseInvocationState.QUEUED, fixture.f.invocation(pending.id()).state());
        var approved = request(exact, claims("admin"), null, null, 200);
        var revoke = new EffectConsentApprovalRequest(approved.path("previewDigest").asText(),
            approved.path("revision").asLong(), "ask", null);
        request(exact + "/revoke", claims("admin"), rig.graph.codec.json(revoke), null, 200);
        assertEquals(EnterpriseInvocationState.CANCELLED, fixture.f.invocation(pending.id()).state());
    }
}
