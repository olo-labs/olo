// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.ololabs.toolgate.control.adapter.*;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Directory;
import io.ololabs.toolgate.control.domain.Ids;
import io.ololabs.toolgate.contracts.*;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.io.ByteArrayOutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.KeyPairGenerator;
import java.security.interfaces.RSAPrivateCrtKey;
import java.security.interfaces.RSAPublicKey;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;
import static org.junit.jupiter.api.Assertions.*;

final class ClientReleasesTest {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final String BASE = "mirror/eclipse-temurin", REPOSITORY = "toolgate/client-tools";
    @TempDir Path directory;
    private HttpServer server;
    @AfterEach void stop() { if (server != null) server.stop(0); }

    /** A minimal OCI Distribution registry that challenges with a bearer token, as hosted registries do. */
    static final class Registry {
        final Map<String, byte[]> blobs = new ConcurrentHashMap<>(); // repo + "@" + digest
        final Map<String, String[]> manifests = new ConcurrentHashMap<>(); // repo + "@" + digest -> {mediaType, body}
        final Map<String, String> uploads = new ConcurrentHashMap<>();
        int mounts, copies;
        void blob(String repo, byte[] bytes) { blobs.put(repo + "@" + OciImages.sha256(bytes), bytes); }
        String manifest(String repo, String mediaType, byte[] bytes) { String d = OciImages.sha256(bytes); manifests.put(repo + "@" + d, new String[]{mediaType, new String(bytes, StandardCharsets.UTF_8)}); return d; }
    }
    private Registry registry; private String origin;

    private void start() throws Exception {
        registry = new Registry();
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        origin = "http://127.0.0.1:" + server.getAddress().getPort();
        server.createContext("/token", exchange -> {
            var auth = exchange.getRequestHeaders().getFirst("Authorization");
            if (!("Basic " + Base64.getEncoder().encodeToString("robot:secret".getBytes(StandardCharsets.UTF_8))).equals(auth)) { send(exchange, 401, new byte[0], null); return; }
            send(exchange, 200, "{\"token\":\"registry-token\"}".getBytes(StandardCharsets.UTF_8), "application/json");
        });
        server.createContext("/v2/", this::v2);
        server.start();
    }
    private void v2(HttpExchange exchange) throws java.io.IOException {
        if (!"Bearer registry-token".equals(exchange.getRequestHeaders().getFirst("Authorization"))) {
            exchange.getResponseHeaders().add("WWW-Authenticate", "Bearer realm=\"" + origin + "/token\",service=\"registry\"");
            send(exchange, 401, new byte[0], null); return;
        }
        String path = exchange.getRequestURI().getRawPath(), query = Optional.ofNullable(exchange.getRequestURI().getRawQuery()).orElse("");
        String method = exchange.getRequestMethod(); byte[] body = exchange.getRequestBody().readAllBytes();
        if (path.contains("/blobs/uploads/") && method.equals("POST")) {
            String repo = path.substring(4, path.indexOf("/blobs/uploads/"));
            var params = params(query);
            if (params.containsKey("mount")) {
                var source = registry.blobs.get(params.get("from") + "@" + params.get("mount"));
                if (source != null) { registry.blobs.put(repo + "@" + params.get("mount"), source); registry.mounts++; send(exchange, 201, new byte[0], null); return; }
            }
            String id = UUID.randomUUID().toString(); registry.uploads.put(id, repo);
            exchange.getResponseHeaders().add("Location", "/v2/" + repo + "/blobs/uploads/" + id + "?state=x");
            send(exchange, 202, new byte[0], null); return;
        }
        if (path.contains("/blobs/uploads/") && method.equals("PUT")) {
            String id = path.substring(path.lastIndexOf('/') + 1); String repo = registry.uploads.remove(id); String digest = params(query).get("digest");
            if (repo == null || !OciImages.sha256(body).equals(digest)) { send(exchange, 400, new byte[0], null); return; }
            registry.blobs.put(repo + "@" + digest, body); registry.copies++; send(exchange, 201, new byte[0], null); return;
        }
        int blobs = path.lastIndexOf("/blobs/"), manifests = path.lastIndexOf("/manifests/");
        if (blobs > 0) {
            var bytes = registry.blobs.get(path.substring(4, blobs) + "@" + path.substring(blobs + 7));
            if (bytes == null) { send(exchange, 404, new byte[0], null); return; }
            send(exchange, 200, method.equals("HEAD") ? null : bytes, "application/octet-stream"); return;
        }
        if (manifests > 0) {
            String key = path.substring(4, manifests) + "@" + path.substring(manifests + 11);
            if (method.equals("PUT")) {
                if (!OciImages.sha256(body).equals(path.substring(manifests + 11))) { send(exchange, 400, new byte[0], null); return; }
                registry.manifests.put(key, new String[]{exchange.getRequestHeaders().getFirst("Content-Type"), new String(body, StandardCharsets.UTF_8)}); send(exchange, 201, new byte[0], null); return;
            }
            var m = registry.manifests.get(key);
            if (m == null) { send(exchange, 404, new byte[0], null); return; }
            send(exchange, 200, m[1].getBytes(StandardCharsets.UTF_8), m[0]); return;
        }
        send(exchange, 404, new byte[0], null);
    }
    private static Map<String, String> params(String query) {
        var out = new HashMap<String, String>();
        for (var pair : query.split("&")) { int eq = pair.indexOf('='); if (eq > 0) out.put(pair.substring(0, eq), java.net.URLDecoder.decode(pair.substring(eq + 1), StandardCharsets.UTF_8)); }
        return out;
    }
    private static void send(HttpExchange exchange, int status, byte[] body, String type) throws java.io.IOException {
        if (type != null) exchange.getResponseHeaders().add("Content-Type", type);
        exchange.sendResponseHeaders(status, body == null || body.length == 0 ? -1 : body.length);
        if (body != null && body.length > 0) exchange.getResponseBody().write(body);
        exchange.close();
    }

    /** The approved base as a two-platform index on the mirror repository. */
    private String seedBase() throws Exception {
        return seedBase(false);
    }
    private String seedBase(boolean python) throws Exception {
        var entries = new ArrayList<OciImages.Platform>();
        for (var arch : List.of("amd64", "arm64")) {
            byte[] layer = ("base layer " + arch).getBytes(StandardCharsets.UTF_8); registry.blob(BASE, layer);
            var config = (ObjectNode) JSON.readTree("{\"architecture\":\"" + arch + "\",\"os\":\"linux\",\"config\":{\"Env\":[\"PATH=/opt/java/openjdk/bin:/usr/bin\",\"JAVA_VERSION=jdk-21.0.12.1+1\"],\"Entrypoint\":[\"/__cacert_entrypoint.sh\"],\"Cmd\":[\"jshell\"]},"
                + "\"rootfs\":{\"type\":\"layers\",\"diff_ids\":[\"" + OciImages.sha256(("diff " + arch).getBytes(StandardCharsets.UTF_8)) + "\"]},\"history\":[{\"created_by\":\"base\"}]}");
            if (python) ((com.fasterxml.jackson.databind.node.ArrayNode) config.path("config").path("Env")).add("PYTHON_VERSION=3.12.14");
            byte[] configBytes = OciImages.bytes(config); registry.blob(BASE, configBytes);
            var manifest = JSON.createObjectNode().put("schemaVersion", 2).put("mediaType", OciImages.OCI_MANIFEST);
            manifest.putObject("config").put("mediaType", OciImages.OCI_CONFIG).put("digest", OciImages.sha256(configBytes)).put("size", configBytes.length);
            manifest.putArray("layers").addObject().put("mediaType", OciImages.OCI_LAYER).put("digest", OciImages.sha256(layer)).put("size", layer.length);
            byte[] bytes = OciImages.bytes(manifest); String digest = registry.manifest(BASE, OciImages.OCI_MANIFEST, bytes);
            entries.add(new OciImages.Platform("linux", arch, null, digest, bytes.length, OciImages.OCI_MANIFEST));
        }
        return registry.manifest(BASE, OciImages.OCI_INDEX, OciImages.index(entries));
    }

    /** A Java SDK package: a ClientTool and a route-free ServerTool devices can run, and a ServerTool needing routes. */
    static byte[] sdkPackage() throws Exception {
        return sdkPackage(false);
    }
    static byte[] sdkPackage(boolean python) throws Exception { return sdkPackage(python,false); }
    static byte[] sdkPackage(boolean python,boolean requiredKey) throws Exception { return sdkPackage(python,requiredKey,false); }
    /** With {@code trigger}, the package also exports the client POLL trigger {@code acme.greet/new-file} (ADR 058). */
    static byte[] sdkPackage(boolean python,boolean requiredKey,boolean trigger) throws Exception { return sdkPackage(python,requiredKey,trigger,"acme.greet"); }
    /** The same package under another id, so that two packages can be released to one device. */
    static byte[] sdkPackage(boolean python,boolean requiredKey,boolean trigger,String id) throws Exception {
        String mcp = id.substring(id.indexOf('.') + 1);
        var jar = new ByteArrayOutputStream();
        try (var zip = new ZipOutputStream(jar)) {
            zip.putNextEntry(new ZipEntry(python ? "_toolgate_index/package.json" : "META-INF/toolgate/package.json"));
            zip.write(("{\"tools\":[{\"name\":\"client_greet\",\"examples\":[{\"arguments\":\"{}\",\"expectedOutput\":\"{\\\"message\\\":\\\"Hello World\\\"}\"}]},"
                + "{\"name\":\"server_greet\",\"examples\":[{\"arguments\":\"{\\\"text\\\":\\\"Ada\\\"}\",\"expectedOutput\":\"{\\\"message\\\":\\\"Hello Ada\\\"}\"}]},"
                + "{\"name\":\"fetch\",\"examples\":[{\"arguments\":\"{}\",\"expectedOutput\":\"{}\"}]}]}").getBytes(StandardCharsets.UTF_8));
            zip.closeEntry();
            zip.putNextEntry(new ZipEntry("io/ololabs/toolgate/runtime/Main.class")); zip.write(new byte[]{1, 2, 3}); zip.closeEntry();
        }
        byte[] jarBytes = jar.toByteArray();
        String schema = "{\"type\":\"object\",\"additionalProperties\":false,\"properties\":{\"text\":{\"type\":\"string\",\"default\":\"World\",\"maxLength\":128}},\"required\":[]}";
        String output = "{\"type\":\"object\",\"additionalProperties\":false,\"properties\":{\"message\":{\"type\":\"string\"}},\"required\":[\"message\"]}";
        var files = new TreeMap<String, byte[]>(); var manifest = (ObjectNode) JSON.readTree("""
            {"schemaVersion":2,"kind":"SDK","id":"@ID@","version":"1.0.0","publisher":"Acme","sdk":{"language":"JAVA","version":"0.1.0","protocol":{"min":2,"max":2},"descriptorGeneration":1},
             "compatibility":{"contractsVersion":"@CONTRACTS@"},"runtimes":[{"runtimeId":"jvm","language":"java","version":"17"}],"credentialReferences":[],"connections":[],"composition":[],
             "limits":{"maxTools":64,"maxDescriptorBytes":1048576}}""".replace("@CONTRACTS@", io.ololabs.toolgate.contracts.ContractSet.VERSION).replace("@ID@", id));
        if (python) {
            ((ObjectNode) manifest.get("sdk")).put("language", "PYTHON");
            ((ObjectNode) manifest.get("runtimes").get(0)).put("runtimeId", "python").put("language", "python").put("version", "3.10");
        }
        var tools = manifest.putArray("tools"); com.fasterxml.jackson.databind.node.ArrayNode set = JSON.createArrayNode();
        for (var spec : List.of(new String[]{"client_greet", "CLIENT"}, new String[]{"fetch", "SERVER"}, new String[]{"server_greet", "SERVER"})) {
            var d = (ObjectNode) JSON.readTree("{\"descriptorGeneration\":1,\"toolId\":\"" + id + "/" + spec[0] + "\",\"mcpName\":\"" + mcp + "." + spec[0] + "\",\"kind\":\"" + spec[1] + "\",\"title\":\"Greet\",\"description\":\"Greets.\","
                + "\"inputSchema\":" + schema + ",\"outputSchema\":" + output + ",\"errors\":[],\"effect\":{\"safety\":\"READ_ONLY\",\"destructive\":false,\"openWorld\":false},\"businessKey\":{\"required\":false},"
                + "\"execution\":{\"async\":false,\"maxDurationMs\":30000},\"routes\":[],\"destinations\":[],\"httpAuth\":[],\"tcp\":[],\"variables\":{\"globals\":[],\"secrets\":[],\"claims\":[]},\"permissions\":[],\"toolsets\":[]}");
            d.withObject("/businessKey").put("namespace","AGENT");
            d.withObject("/execution").put("stateless",true).put("cancelIfAbandoned",true);
            if(requiredKey&&spec[0].equals("client_greet"))
                d.putObject("businessKey").put("required",true).put("namespace","DELEGATED_USER");
            if (spec[0].equals("client_greet")) d.putArray("permissions").add("DEVICE_FILES_READ").add("DEVICE_FILES_WRITE");
            if (spec[0].equals("fetch")) {
                d.set("routes", JSON.readTree("[{\"id\":\"items.get\",\"destination\":\"api\",\"method\":\"GET\",\"path\":\"/items\",\"query\":[],\"headers\":[],\"requestContentTypes\":[],\"maxRequestBytes\":0,\"maxResponseBytes\":65536,\"streaming\":\"NONE\",\"timeoutMs\":5000}]"));
                d.set("destinations", JSON.readTree("[{\"id\":\"api\",\"hostSetting\":\"ApiHost\",\"port\":443,\"spkiPins\":[]}]"));
                d.putArray("permissions").add("HTTP_ROUTE");
            }
            byte[] canonical = Canonical.bytes(d); String digest = Canonical.sha256(canonical);
            var tool = tools.addObject(); tool.set("descriptor", d); tool.put("toolDescriptorDigest", digest).put("runtimeId", python ? "python" : "jvm").put("entryPoint", python ? "toolgate.runtime" : ClientReleases.JAVA_SDK_MAIN); tool.putArray("artifactIds").add("app");
            set.addObject().put("toolId", id + "/" + spec[0]).put("toolDescriptorDigest", digest);
            files.put("tools/" + spec[0] + ".json", canonical);
        }
        if (trigger) {
            var d = (ObjectNode) JSON.readTree(io.ololabs.toolgate.packagearchive.TriggerPackages.clientDescriptor(id, "new-file"));
            byte[] canonical = Canonical.bytes(d); String digest = Canonical.sha256(canonical);
            var entry = manifest.putArray("triggers").addObject(); entry.set("descriptor", d);
            entry.put("triggerDescriptorDigest", digest).put("runtimeId", "jvm").put("entryPoint", ClientReleases.JAVA_SDK_MAIN).putArray("artifactIds").add("app");
            set.addObject().put("triggerId", id + "/new-file").put("triggerDescriptorDigest", digest);
            files.put("triggers/new-file.json", canonical);
            // descriptorSetDigest sorts tool and trigger entries by id.
            var sorted = new TreeMap<String, com.fasterxml.jackson.databind.JsonNode>();
            for (var item : set) sorted.put(item.has("toolId") ? item.get("toolId").asText() : item.get("triggerId").asText(), item);
            set = JSON.createArrayNode(); for (var item : sorted.values()) set.add(item);
        }
        String artifact = python ? "artifacts/tool.pyz" : "artifacts/app.jar";
        manifest.putArray("artifacts").addObject().put("artifactId", "app").put("path", artifact).put("mediaType", python ? "application/zip" : "application/java-archive").put("runtimeId", python ? "python" : "jvm").put("artifactDigest", Canonical.sha256(jarBytes)).put("sizeBytes", jarBytes.length);
        manifest.put("descriptorSetDigest", Canonical.digest(set));
        files.put(artifact, jarBytes); files.put("toolgate-package.json", JSON.writeValueAsBytes(manifest));
        var checksums = new StringBuilder();
        for (var e : files.entrySet()) checksums.append(Canonical.sha256(e.getValue()).substring(7)).append("  ").append(e.getKey()).append('\n');
        files.put("CHECKSUMS.sha256", checksums.toString().getBytes(StandardCharsets.UTF_8));
        return ServerPackagesTest.zip(files);
    }

    private record Rig(PostgresStore store, ContractCodec codec, Ids.TenantId tenant, DirectoryService.Actor admin, String digest, ClientReleases releases, RsaFleetCrypto crypto, LocalArtifactStore artifacts, FleetService fleet, byte[] bytes) {}

    private Rig rig(boolean signed, String credentials) throws Exception {
        return rig(signed, credentials, false);
    }
    private Rig rig(boolean signed, String credentials, boolean python) throws Exception {
        return rig(signed,credentials,python,false);
    }
    private Rig rig(boolean signed, String credentials, boolean python, boolean requiredKey) throws Exception { return rig(signed, credentials, python, requiredKey, false); }
    private Rig rig(boolean signed, String credentials, boolean python, boolean requiredKey, boolean trigger) throws Exception {
        start(); String baseDigest = seedBase(python);
        var codec = new ContractCodec(); var store = new PostgresStore(io.ololabs.toolgate.control.fixtures.Tenants.database(SqliteState.open(directory.resolve("releases.sqlite"))), codec);
        var tenant = io.ololabs.toolgate.control.fixtures.Tenants.id("fleet"); var admin = TestSupport.seed(store, codec, tenant, "root");
        byte[] bytes = sdkPackage(python,requiredKey,trigger);
        String digest = JSON.readTree(new ServerPackages(store, codec, null, java.time.Clock.systemUTC()).acceptTriggers(trigger).upload(admin, bytes, "upload").body()).get("packageDigest").asText();
        var generator = KeyPairGenerator.getInstance("RSA"); generator.initialize(2048);
        var organization = generator.generateKeyPair(); var release = generator.generateKeyPair();
        var crypto = new RsaFleetCrypto(codec, (RSAPrivateCrtKey) organization.getPrivate(), "org", List.of(trust("release", release.getPublic())), List.of(trust("org", organization.getPublic())), List.of());
        var endpoint = new EndpointService(store, codec, null, java.time.Clock.systemUTC(), true, io.ololabs.toolgate.control.fixtures.Tenants.id("fleet").value(), "server", "Organization", "https://control.example.test", "https://gateway.example.test");
        var fleet = new FleetService(store, codec, crypto, endpoint, java.time.Clock.systemUTC(), true, io.ololabs.toolgate.control.fixtures.Tenants.id("fleet").value(), "server");
        java.nio.file.Files.createDirectories(directory.resolve("artifacts"));
        var artifacts = new LocalArtifactStore(directory.resolve("artifacts"));
        var settings = ClientReleases.Settings.parse(REPOSITORY, BASE + "@" + baseDigest, "LINUX", "0.10.0-dev").withPythonBase(python ? BASE + "@" + baseDigest : null);
        var signer = signed ? new RsaPackageReleaseSigner(codec, (RSAPrivateCrtKey) release.getPrivate(), "release") : null;
        var releases = new ClientReleases(store, codec, new HttpsOciRegistry(origin, credentials, null), settings, signer, tenantId -> fleet, artifacts, java.time.Clock.systemUTC());
        return new Rig(store, codec, tenant, admin, digest, releases, crypto, artifacts, fleet, bytes);
    }
    private static FleetTrustKey trust(String kid, java.security.PublicKey key) {
        byte[] n = ((RSAPublicKey) key).getModulus().toByteArray(); if (n[0] == 0) n = Arrays.copyOfRange(n, 1, n.length);
        return new FleetTrustKey(kid, Base64.getUrlEncoder().withoutPadding().encodeToString(n), "AQAB");
    }

    @Test void pythonReleaseUsesItsApprovedBaseSdkIndexAndManagedRuntime() throws Exception {
        var rig = rig(true, "robot:secret", true);
        var result = JSON.readTree(rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "python-release").body());
        assertEquals("3.12.14", result.path("runtimeVersion").asText());
        var document = rig.codec.model(rig.codec.json(result.get("document")), FleetPackageDocument.class);
        assertEquals(LocalRuntimeKind.PYTHON_SDK, document.runtimes().getFirst().kind());
        assertEquals("acme.greet/python", document.runtimes().getFirst().id());
        assertTrue(document.tools().stream().allMatch(t -> t.runtimeId().equals("acme.greet/python")));
        assertTrue(document.tools().stream().allMatch(t -> t.entryPoint().equals("/opt/tool/acme.greet/tool.pyz")));
        assertEquals(2, document.tools().size());
        FleetService.validatePackage(document);
    }

    @Test void aSignedClientReleasePushesADeterministicImageAndPinsItInTheFleetDocument() throws Exception {
        var rig = rig(true, "robot:secret");
        var result = JSON.readTree(rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-1").body());
        String image = result.get("image").asText();
        assertTrue(image.startsWith("127.0.0.1:" + server.getAddress().getPort() + "/" + REPOSITORY + "@sha256:"), image);
        assertEquals("21.0.12+1", result.get("runtimeVersion").asText());
        // Exports devices can run are released; one needing Tool Host routes is reported, not weakened.
        var tools = new HashMap<String, JsonNode>(); result.get("tools").forEach(t -> tools.put(t.get("toolId").asText(), t));
        assertTrue(tools.get("acme.greet/client_greet").get("supported").asBoolean());
        assertTrue(tools.get("acme.greet/server_greet").get("supported").asBoolean());
        assertFalse(tools.get("acme.greet/fetch").get("supported").asBoolean());
        assertTrue(tools.get("acme.greet/fetch").get("reason").asText().contains("network"));

        // The index pins one manifest per base platform; each ends with the artifact layer on the mirrored base layer.
        String indexDigest = image.substring(image.indexOf('@') + 1);
        var index = JSON.readTree(registry.manifests.get(REPOSITORY + "@" + indexDigest)[1]);
        assertEquals(2, index.get("manifests").size());
        for (var entry : index.get("manifests")) {
            var manifest = JSON.readTree(registry.manifests.get(REPOSITORY + "@" + entry.get("digest").asText())[1]);
            assertEquals(2, manifest.get("layers").size());
            for (var layer : manifest.get("layers")) assertNotNull(registry.blobs.get(REPOSITORY + "@" + layer.get("digest").asText()));
            var config = JSON.readTree(registry.blobs.get(REPOSITORY + "@" + manifest.get("config").get("digest").asText()));
            assertFalse(config.get("config").has("Entrypoint")); assertFalse(config.get("config").has("Cmd"));
            assertEquals("65532:65532", config.get("config").get("User").asText());
            assertEquals(2, config.get("rootfs").get("diff_ids").size());
            assertEquals(OciImages.EPOCH, config.get("created").asText());
        }
        assertEquals(2, registry.mounts);

        // The document: one JAVA_SDK runtime on that image, a registration and a self-test per released export.
        var document = rig.codec.model(rig.codec.json(result.get("document")), FleetPackageDocument.class);
        FleetService.validatePackage(document);
        assertEquals(LocalRuntimeKind.JAVA_SDK, document.runtimes().getFirst().kind());
        assertEquals(image, document.runtimes().getFirst().image());
        assertEquals(List.of("acme.greet/client_greet", "acme.greet/server_greet"), document.tools().stream().map(LocalToolRegistration::toolId).toList());
        assertEquals("/opt/tool/acme.greet/tool.jar", document.tools().getFirst().entryPoint());
        // Device file access is signed into the registration; the route-free ServerTool gets none.
        assertEquals(LocalFileAccess.WRITE, document.tools().getFirst().fileAccess());
        assertEquals(LocalFileAccess.NONE, document.tools().get(1).fileAccess());
        for (var tool : document.tools()) InstalledProfiles.validate(tool, document.runtimes().getFirst());
        assertEquals("Hello Ada", document.selfTests().stream().filter(t -> t.toolId().equals("acme.greet/server_greet")).findFirst().orElseThrow().expectedOutput().get("message").asText());

        // Signed by the release key, mirrored, and recorded as a fleet release.
        var release = rig.codec.model(rig.codec.json(result.get("release")), FleetPackageRelease.class);
        var verified = rig.crypto.release(release.release());
        assertArrayEquals(Base64.getUrlDecoder().decode(result.get("documentBase64").asText()), verified.bytes());
        assertArrayEquals(verified.bytes(), rig.artifacts.download(release.manifestDigest(), release.sizeBytes()));

        // Directory records are disabled and match the profiles devices will report, extractor byte for byte.
        var entry = rig.store.transaction(rig.tenant, false, tx -> tx.load().entries().get(Ids.Kind.TOOL.id("acme.greet/client_greet")));
        assertFalse(entry.enabled());
        var profile = document.tools().getFirst().authorizationProfile();
        String extractor = rig.store.transaction(rig.tenant, false, tx -> tx.load().entries().get(Ids.Kind.EXTRACTOR.id(profile.tool().extractorId())).document());
        assertEquals(rig.codec.json(profile.extractor()), extractor);
        assertEquals(profile.tool().packageDigest(), rig.codec.model(entry.document(), ControlTool.class).packageDigest());
        for (var tool : document.tools()) {
            String key = Canonical.digest((JsonNode) rig.codec.value(rig.codec.json(List.of("client-release-effect/v1",
                tool.toolId(), tool.authorizationProfile().tool().packageDigest()))));
            String evidence = rig.store.transaction(rig.tenant, false, tx -> tx.packages().document(key));
            var safety = JSON.readTree(evidence);
            assertEquals(tool.toolId(), safety.path("toolId").asText());
            assertTrue(safety.path("safety").isTextual());
            assertEquals(2, safety.size());
        }

        // The same package releases to the same image and document.
        var again = JSON.readTree(rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-2").body());
        assertEquals(image, again.get("image").asText());
        assertEquals(result.get("manifestDigest"), again.get("manifestDigest"));
    }

    /** A deployment profile naming a device group releases the package once and rolls it out to the group's active devices. */
    private PackageProvisioning provisioning(Rig rig) {
        rig.store.transaction(rig.tenant, true, tx -> { var before = tx.load(); var entries = new HashMap<>(before.entries());
            TestSupport.put(entries, rig.codec, Ids.Kind.TOOL_GROUP, new ControlToolGroup("lab-tools", "Lab", true, 1L, List.of()));
            TestSupport.put(entries, rig.codec, Ids.Kind.DEVICE_GROUP, new ControlDeviceGroup("lab", "Lab", true, 1L, List.of()));
            TestSupport.put(entries, rig.codec, Ids.Kind.BINDING, new ControlExecutionBinding("lab-binding", "Lab", true, 1L, "lab-tools", "lab", List.of("invoke"), List.of(), true, false,null));
            tx.save(before, new Directory(before.revision() + 1, entries)); return null; });
        PackageProvisioning.CoreArtifacts core = (id, version) -> id.equals("acme.greet") && version.equals("1.0.0") ? new PackageProvisioning.Core(rig.digest, rig::bytes) : null;
        return new PackageProvisioning(rig.store, rig.codec, new ServerPackages(rig.store, rig.codec, null, java.time.Clock.systemUTC()), null, core, rig.releases, tenantId -> rig.fleet, java.time.Clock.systemUTC());
    }
    private static final String DEVICE_PROFILE = "{\"profileVersion\":2,\"profileId\":\"lab\",\"packages\":[{\"packageId\":\"acme.greet\",\"source\":\"PREBUILT_CORE\",\"version\":\"1.0.0\","
        + "\"required\":true,\"deviceGroupIds\":[\"lab\"],\"tools\":[{\"toolId\":\"acme.greet/client_greet\",\"toolGroupId\":\"lab-tools\"}],\"bindingIds\":[\"lab-binding\"]}]}";
    private static void join(Rig rig, String device) {
        rig.store.transaction(rig.tenant, true, tx -> { var before = tx.load(); var entries = new HashMap<>(before.entries());
            TestSupport.put(entries, rig.codec, Ids.Kind.DEVICE, new ControlDevice(device, device, true, 1L, "root"));
            TestSupport.put(entries, rig.codec, Ids.Kind.DEVICE_GROUP, new ControlDeviceGroup("lab", "Lab", true, 2L, List.of(device)));
            tx.save(before, new Directory(before.revision() + 1, entries));
            tx.saveEndpoint(new Store.EndpointRecord(device, DirectoryService.digest(device), rig.codec.json(new EndpointDeviceRecord(device, io.ololabs.toolgate.control.fixtures.Tenants.id("fleet").value(), "root", DirectoryService.digest(device),
                EndpointState.ACTIVE, 1L, System.currentTimeMillis(), 1L, null, null, null, null, null, null)), "public", "0".repeat(64), "{}"));
            return null; });
    }

    private static void observedPackage(Rig rig, long generation, PackageState state, long seen) {
        rig.store.transaction(rig.tenant, true, tx -> {
            var row = tx.endpoint("lab-1");
            var value = (ObjectNode)rig.codec.value(row.document());
            value.put("lastSeenUnixMs", seen);
            value.set("report", (JsonNode)rig.codec.value(rig.codec.json(new ClientReport("lab-1", "0.10.0", generation,
                List.of(new ReportedPackage("acme.greet", "1.0.0", state)), null))));
            tx.saveEndpoint(new Store.EndpointRecord(row.id(), row.fingerprint(), rig.codec.json(value), row.csr(), row.reportDigest(), row.acknowledgment()));
            return null;
        });
    }

    @Test void aProfileReleasesToTheActiveDevicesOfItsGroupsIncludingLaterOnes() throws Exception {
        var rig = rig(true, "robot:secret"); var provisioning = provisioning(rig);
        // No active device yet: released and activated, but PENDING.
        var first = JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body());
        var status = first.get("packages").get(0);
        assertEquals("PENDING", first.get("state").asText(), first.toString());
        assertTrue(status.get("reason").asText().contains("active device in lab"));
        assertEquals(0, status.get("deviceIds").size());
        var document = rig.fleet.document(rig.admin, "acme.greet", "1.0.0");
        assertNotNull(document, "the client release is recorded");
        String managed = document.tools().getFirst().authorizationProfile().tool().packageDigest();
        var tool = rig.store.transaction(rig.tenant, false, tx -> tx.load().entries().get(Ids.Kind.TOOL.id("acme.greet/client_greet")));
        assertTrue(tool.enabled());
        var binding = rig.codec.model(rig.store.transaction(rig.tenant, false, tx -> tx.load().entries().get(Ids.Kind.BINDING.id("lab-binding")).document()), ControlExecutionBinding.class);
        assertTrue(binding.allowedPackageDigests().contains(managed), binding.allowedPackageDigests().toString());

        // A device joins the group: the next application rolls the release out to it.
        join(rig, "lab-1");
        var second = JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body());
        assertEquals("PENDING", second.get("state").asText(), second.toString());
        assertEquals("lab-1", second.get("packages").get(0).get("deviceIds").get(0).asText());
        var targets = rig.fleet.targets(rig.admin, "acme.greet", "1.0.0", List.of("lab"));
        assertEquals(List.of("lab-1"), targets.assigned());

        // Reapplying changes nothing: no second rollout, same generation.
        var third = JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body());
        assertEquals(second.get("generation"), third.get("generation"));
        assertEquals(1, JSON.readTree(rig.fleet.rollouts(rig.admin, null).body()).get("items").size());
        long desired = rig.store.transaction(rig.tenant, false, tx -> tx.fleet().get(FleetStore.Kind.DESIRED, "lab-1").revision());
        observedPackage(rig, desired, PackageState.READY, System.currentTimeMillis());
        var ready = JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body());
        assertEquals("READY", ready.path("state").asText());
        var requested = rig.codec.model(DEVICE_PROFILE, io.ololabs.toolgate.contracts.v2.DeploymentProfile.class).packages().getFirst();
        var checks = new WorkflowDeviceReadiness(rig.codec, java.time.Clock.systemUTC());
        java.util.function.Supplier<String> blocker = () -> rig.store.transaction(rig.tenant, false,
            tx -> checks.blocker(tx, "lab", requested, ready.path("packages").get(0)));
        assertNull(blocker.get());
        // READY is recomputed from the exact applied generation and current device state.
        for (var state : List.of(PackageState.FAILED, PackageState.REVOKED, PackageState.ABSENT)) {
            observedPackage(rig, desired, state, System.currentTimeMillis());
            assertNotNull(blocker.get(), "publication must reject even while saved provisioning status is READY");
            assertEquals("PENDING", JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body()).path("state").asText());
        }
        observedPackage(rig, desired + 1, PackageState.READY, System.currentTimeMillis());
        assertEquals("PENDING", JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body()).path("state").asText());
        observedPackage(rig, desired, PackageState.READY, System.currentTimeMillis() - 180001);
        assertEquals("PENDING", JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body()).path("state").asText());
        observedPackage(rig, desired, PackageState.READY, System.currentTimeMillis());
        assertEquals("READY", JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body()).path("state").asText());
        rig.store.transaction(rig.tenant, true, tx -> {
            var row = tx.endpoint("lab-1"); var value = (ObjectNode)rig.codec.value(row.document());
            value.put("connectionApproved", false);
            tx.saveEndpoint(new Store.EndpointRecord(row.id(), row.fingerprint(), rig.codec.json(value), row.csr(), row.reportDigest(), row.acknowledgment()));
            return null;
        });
        assertTrue(blocker.get().contains("approved"));
        var other = io.ololabs.toolgate.control.fixtures.Tenants.id("other");
        TestSupport.seed(rig.store, rig.codec, other, "root");
        assertNotNull(rig.store.transaction(other, false, tx -> checks.blocker(tx, "lab", requested, ready.path("packages").get(0))), "tenant isolation");
    }

    /** Triggers module 5: a profile that declares a trigger assignment releases its trigger and assigns the device group. */
    @Test void aProfileDeclaringATriggerReleasesItAndAssignsItsDeviceGroups() throws Exception {
        var rig = rig(true, "robot:secret", false, false, true);
        var endpoint = new EndpointService(rig.store, rig.codec, null, java.time.Clock.systemUTC(), true, rig.tenant.value(), "server", "Organization", "https://control.example.test", "https://gateway.example.test");
        var triggers = new TriggerService(rig.store, rig.codec, rig.crypto, endpoint, java.time.Clock.systemUTC(), true, rig.tenant.value());
        var provisioning = provisioning(rig).triggers(tenantId -> triggers);
        String profile = DEVICE_PROFILE.replace("\"bindingIds\":[\"lab-binding\"]",
            "\"bindingIds\":[\"lab-binding\"],\"triggers\":[{\"assignment\":\"lab-inbox\",\"triggerId\":\"acme.greet/new-file\",\"config\":{\"folder\":\"inbox\"}}]");
        assertTrue(PackageProvisioning.declaresTriggers(JSON.readTree(profile)), "a profile with triggers enables them");
        assertFalse(PackageProvisioning.declaresTriggers(JSON.readTree(DEVICE_PROFILE)));
        join(rig, "lab-1");
        var applied = JSON.readTree(provisioning.apply(rig.admin, profile).body());
        assertEquals("PENDING", applied.get("state").asText(), applied.toString());
        assertEquals("[\"lab-inbox\"]", applied.get("packages").get(0).get("triggerAssignments").toString());
        // The signed release declares the trigger: devices learn how to run it only from there.
        var document = rig.fleet.document(rig.admin, "acme.greet", "1.0.0");
        var registration = document.triggers().getFirst();
        assertEquals("acme.greet/new-file", registration.triggerId());
        assertEquals(applied.path("packages").get(0).path("packageDigest").asText(), registration.packageDigest());
        assertEquals("READ", registration.fileAccess().name());
        assertEquals("acme.greet/jvm", registration.runtimeId());
        assertEquals(document.runtimes().getFirst().id(), registration.runtimeId());
        var assignment = JSON.readTree(triggers.get(rig.admin, "lab-inbox").body());
        assertEquals("[\"lab-1\"]", assignment.path("spec").path("target").path("devices").toString());
        assertTrue(assignment.path("spec").path("target").path("deviceGroups").isMissingNode());
        assertEquals("inbox", assignment.path("spec").path("config").path("folder").asText());
        assertEquals(1, assignment.path("metadata").path("configRevision").asInt());
        // Reapplying the same profile changes nothing; a changed config updates the assignment with its ETag.
        provisioning.apply(rig.admin, profile);
        assertEquals(1, JSON.readTree(triggers.get(rig.admin, "lab-inbox").body()).path("metadata").path("configRevision").asInt());
        provisioning.apply(rig.admin, profile.replace("\"folder\":\"inbox\"", "\"folder\":\"drop\""));
        var changed = JSON.readTree(triggers.get(rig.admin, "lab-inbox").body());
        assertEquals("drop", changed.path("spec").path("config").path("folder").asText());
        assertEquals(2, changed.path("metadata").path("configRevision").asInt());
        // Refusals before anything changes.
        assertEquals(400, assertThrows(Failure.class, () -> provisioning.apply(rig.admin, profile.replace("acme.greet/new-file", "other.pkg/new-file"))).status());
        assertEquals(400, assertThrows(Failure.class, () -> provisioning.apply(rig.admin, profile.replace("\"deviceGroupIds\":[\"lab\"],", "").replace(",\"tools\":[{\"toolId\":\"acme.greet/client_greet\",\"toolGroupId\":\"lab-tools\"}]", ""))).status());
    }

    /** Runtime ids are scoped to their release: two Java SDK packages roll out to one device (issue #274 hot-folder trigger). */
    @Test void twoJavaPackagesShareADeviceBecauseEachReleaseOwnsItsRuntime() throws Exception {
        var rig = rig(true, "robot:secret");
        join(rig, "lab-1");
        byte[] other = sdkPackage(false, false, true, "acme.watch");
        String otherDigest = JSON.readTree(new ServerPackages(rig.store, rig.codec, null, java.time.Clock.systemUTC()).acceptTriggers(true).upload(rig.admin, other, "upload-other").body()).get("packageDigest").asText();
        rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-greet");
        rig.releases.release(rig.admin, "{\"packageDigest\":\"" + otherDigest + "\"}", "release-watch");
        for (var id : List.of("acme.greet", "acme.watch"))
            rig.fleet.rollout(rig.admin, "{\"id\":\"lab-" + id.replace('.', '-') + "\",\"packageId\":\"" + id + "\",\"version\":\"1.0.0\",\"desiredPresence\":true,\"percentage\":100,\"deviceIds\":[\"lab-1\"]}", "roll-" + id.replace('.', '-'), "roll-" + id.replace('.', '-'));
        assertEquals(List.of("lab-1"), rig.fleet.targets(rig.admin, "acme.greet", "1.0.0", List.of("lab")).assigned());
        assertEquals(List.of("lab-1"), rig.fleet.targets(rig.admin, "acme.watch", "1.0.0", List.of("lab")).assigned());
        var greet = rig.fleet.document(rig.admin, "acme.greet", "1.0.0"); var watch = rig.fleet.document(rig.admin, "acme.watch", "1.0.0");
        assertEquals("acme.greet/jvm", greet.runtimes().getFirst().id());
        assertEquals("acme.watch/jvm", watch.runtimes().getFirst().id());
        assertTrue(greet.tools().stream().allMatch(t -> t.runtimeId().equals("acme.greet/jvm")));
        assertEquals("acme.watch/jvm", watch.triggers().getFirst().runtimeId());
    }
    @Test void deviceRuntimeIdsAreScopedToTheirPackageSoPackagesShareADevice() {
        // Every Java SDK package declares runtime "jvm"; a device rejects duplicate runtime ids across its packages.
        assertEquals("examples.hotfolder/jvm", ClientReleases.deviceRuntimeId("examples.hotfolder", ClientReleases.RUNTIME_ID));
        assertEquals("examples.hotfolder-watch/jvm", ClientReleases.deviceRuntimeId("examples.hotfolder-watch", ClientReleases.RUNTIME_ID));
        assertNotEquals(ClientReleases.deviceRuntimeId("a.one", "python"), ClientReleases.deviceRuntimeId("a.two", "python"));
        String longId = "a" + ".b".repeat(70);
        String hashed = ClientReleases.deviceRuntimeId(longId, ClientReleases.RUNTIME_ID);
        assertTrue(hashed.matches("^[a-f0-9]{64}/jvm$"), hashed);
        assertEquals(hashed, ClientReleases.deviceRuntimeId(longId, ClientReleases.RUNTIME_ID));
        assertNotEquals(hashed, ClientReleases.deviceRuntimeId(longId + ".c", ClientReleases.RUNTIME_ID));
    }

    @Test void devicesNeedTheReleaseKeyAndNothingIsSubstituted() throws Exception {
        var rig = rig(false, "robot:secret"); var provisioning = provisioning(rig);
        var result = JSON.readTree(provisioning.apply(rig.admin, DEVICE_PROFILE).body());
        assertEquals("FAILED", result.get("state").asText());
        assertTrue(result.get("packages").get(0).get("reason").asText().contains("package-release key"), result.toString());
        assertNull(rig.fleet.document(rig.admin, "acme.greet", "1.0.0"));
    }

    @Test void withoutTheReleaseKeyTheExactDocumentIsReturnedForTheReleaseAuthority() throws Exception {
        var rig = rig(false, "robot:secret");
        var result = JSON.readTree(rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-1").body());
        assertFalse(result.get("signed").asBoolean()); assertFalse(result.has("release"));
        byte[] bytes = Base64.getUrlDecoder().decode(result.get("documentBase64").asText());
        assertEquals(result.get("manifestDigest").asText(), FleetService.digest(bytes));
        assertThrows(Failure.class, () -> rig.artifacts.download(result.get("manifestDigest").asText(), bytes.length));
    }

    @Test void refusalsAreExplicit() throws Exception {
        var rig = rig(true, "robot:wrong");
        // Wrong registry credentials: the token is refused and nothing is released.
        assertEquals(503, assertThrows(Failure.class, () -> rig.releases.release(rig.admin, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-1")).status());
        assertEquals(404, assertThrows(Failure.class, () -> rig.releases.release(rig.admin, "{\"packageDigest\":\"sha256:" + "0".repeat(64) + "\"}", "release-2")).status());
        var reader = new DirectoryService.Actor(rig.tenant, "b".repeat(64), true, false, "mallory");
        assertThrows(Failure.class, () -> rig.releases.release(reader, "{\"packageDigest\":\"" + rig.digest + "\"}", "release-3"));
        assertNull(rig.store.transaction(rig.tenant, false, tx -> tx.load().entries().get(Ids.Kind.TOOL.id("acme.greet/client_greet"))));
    }

    @Test void layersAreDeterministicAndConfined() {
        var a = OciImages.layer("acme.greet", new byte[]{1, 2, 3}); var b = OciImages.layer("acme.greet", new byte[]{1, 2, 3});
        assertArrayEquals(a.gzip(), b.gzip()); assertEquals(a.diffId(), b.diffId());
        assertNotEquals(a.digest(), OciImages.layer("acme.greet", new byte[]{1, 2, 4}).digest());
        assertThrows(Failure.class, () -> OciImages.layer("../escape", new byte[]{1}));
        assertEquals("21.0.12+1", OciImages.javaVersion(JSON.createObjectNode().set("config", JSON.createObjectNode().set("Env", JSON.createArrayNode().add("JAVA_VERSION=jdk-21.0.12.1+1")))));
        assertEquals("17.0.9", OciImages.javaVersion(JSON.createObjectNode().set("config", JSON.createObjectNode().set("Env", JSON.createArrayNode().add("JAVA_VERSION=jdk-17.0.9+9")))));
        assertThrows(Failure.class, () -> OciImages.javaVersion(JSON.createObjectNode()));
    }
    @Test void clientKeyPolicyIsIncludedInTheSignedInstalledAuthorizationProfile() throws Exception {
        var rig=rig(true,"robot:secret",false,true);
        var result=JSON.readTree(rig.releases.release(rig.admin,"{\"packageDigest\":\""+rig.digest+"\"}","key-policy-release").body());
        var document=rig.codec.model(rig.codec.json(result.path("document")),FleetPackageDocument.class);
        var registration=document.tools().stream().filter(t->t.toolId().equals("acme.greet/client_greet")).findFirst().orElseThrow();
        var policy=registration.authorizationProfile().tool().definition().businessKeyPolicy();
        assertTrue(policy.required());
        assertEquals(BusinessKeyNamespace.DELEGATED_USER,policy.namespace());
        assertEquals(result.path("manifestDigest").asText(),FleetService.digest(rig.codec.json(document).getBytes(StandardCharsets.UTF_8)));
        var stored=rig.codec.model(rig.store.transaction(rig.tenant,false,tx->tx.load().entries().get(
                Ids.Kind.TOOL.id("acme.greet/client_greet"))).document(),ControlTool.class);
        assertEquals(policy,stored.definition().businessKeyPolicy());
        assertTrue(result.path("signed").asBoolean());
    }

}
