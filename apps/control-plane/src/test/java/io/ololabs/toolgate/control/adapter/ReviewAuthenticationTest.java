// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.adapter;

import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import io.ololabs.toolgate.contracts.*;
import io.smallrye.jwt.auth.principal.*;
import io.smallrye.jwt.build.Jwt;
import java.nio.file.Path;
import java.security.*;
import java.util.*;
import org.eclipse.microprofile.jwt.JsonWebToken;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** The actual pinned JWT implementation verifies signatures/issuer/audience before ingress facts are produced. */
final class ReviewAuthenticationTest {
    private static final String ISSUER="https://review-identity.example.test";
    @TempDir Path temp;
    private KeyPair keys;private DefaultJWTParser parser;private PostgresStore store;private ContractCodec codec;
    private Ids.TenantId tenant;private long now;
    @BeforeEach void setup() throws Exception {
        var generator=KeyPairGenerator.getInstance("RSA");generator.initialize(2048);keys=generator.generateKeyPair();
        var context=new JWTAuthContextInfo(keys.getPublic(),ISSUER);context.setExpectedAudience(Set.of("toolgate-control"));context.setClockSkew(0);
        parser=new DefaultJWTParser(context);now=System.currentTimeMillis()/1000;tenant=io.ololabs.toolgate.control.fixtures.Tenants.id("review-auth");
        codec=new ContractCodec();
        var source=SqliteState.open(temp.resolve("reviews.sqlite"));
        try(var probe=source.getConnection()){io.ololabs.toolgate.control.fixtures.Tenants.provision(probe,"review-auth");}
        store=new PostgresStore(source,codec);
        var entries=new HashMap<Ids.RecordId,Directory.Entry>();GroupGraph.defaults(entries,codec);
        entries.put(Kind.USER.id("reviewer"),codec.entry(Kind.USER,codec.json(new ControlUser("reviewer","Reviewer",true,1L,null,null,null))));
        var identity=new ControlIdentityBinding("reviewer-identity","Reviewer identity",true,1L,"reviewer",ISSUER,"reviewer-subject",1L,0L,now*1000,1L,"REVIEWED",0L);
        entries.put(Kind.IDENTITY_BINDING.id(identity.id()),codec.entry(Kind.IDENTITY_BINDING,codec.json(identity)));
        store.transaction(tenant,true,tx->{tx.save(tx.load(),new Directory(1L,entries));return null;});
    }
    private Map<String,Object> claims(){
        return new HashMap<>(Map.of("iss",ISSUER,"aud","toolgate-control","sub","reviewer-subject","user_id","reviewer",
            "tenant_id",tenant.value(),"session_epoch",1L,"iat",now,"exp",now+300));
    }
    private VerifiedActors actors(JsonWebToken jwt){
        var actors=new VerifiedActors();actors.jwt=jwt;actors.store=store;actors.codec=codec;actors.directory=new DirectoryService(store,codec,512,1048576);
        actors.request=new TenantRequest(){@Override public TenantRequestResolver.Context context(){return new TenantRequestResolver.Context(tenant,new TenantRequestResolver.Authority("reviews.example.test",443));}};
        actors.security=(io.quarkus.security.identity.SecurityIdentity)java.lang.reflect.Proxy.newProxyInstance(getClass().getClassLoader(),new Class<?>[]{io.quarkus.security.identity.SecurityIdentity.class},
            (proxy,method,args)->switch(method.getName()){case "isAnonymous"->false;case "hasRole"->false;default->throw new AssertionError("Unexpected identity access");});
        return actors;
    }
    @Test void signedStandardIdpClaimsBecomeSessionBoundEvidenceWithoutJwtRoleAuthority() throws Exception {
        var claims=claims();claims.put("sid","idp-session");claims.put("nonce","A".repeat(43));claims.put("auth_time",now);
        claims.put("acr","urn:example:mfa");claims.put("amr",List.of("pwd","mfa"));claims.put("groups",List.of("toolgate-admin"));
        var ingress=actors(parser.parse(Jwt.claims(claims).sign(keys.getPrivate())));var evidence=ingress.reviewAuthentication();
        assertEquals(ISSUER,evidence.issuer());assertEquals(Set.of("toolgate-control"),evidence.audiences());
        assertEquals(DirectoryService.digest(ISSUER+"\nreviewer-subject\nidp-session"),evidence.sessionDigest());
        assertEquals(now*1000,evidence.authenticatedAt());assertEquals("urn:example:mfa",evidence.acr());assertEquals(List.of("pwd","mfa"),evidence.amr());
        assertEquals("A".repeat(43),evidence.nonce());assertEquals(1,evidence.sessionEpoch());assertFalse(ingress.human().admin());
    }
    @Test void invalidSignaturesIssuersAudiencesAndExpiredTokensNeverReachIdentityIntake() throws Exception {
        for(String field:List.of("iss","aud","exp")){
            var claims=claims();claims.put(field,field.equals("exp")?now-1:"foreign");
            assertThrows(ParseException.class,()->parser.parse(Jwt.claims(claims).sign(keys.getPrivate())));
        }
        var generator=KeyPairGenerator.getInstance("RSA");generator.initialize(2048);var foreign=generator.generateKeyPair();
        assertThrows(ParseException.class,()->parser.parse(Jwt.claims(claims()).sign(foreign.getPrivate())));
        store.transaction(tenant,false,tx->{assertEquals(1L,codec.model(tx.load().entries().get(Kind.IDENTITY_BINDING.id("reviewer-identity")).document(),ControlIdentityBinding.class).attemptCount());return null;});
    }
    @Test void mfaBooleanCannotCreateStandardEvidenceAndMalformedClaimsAreRefused() throws Exception {
        var booleanOnly=claims();booleanOnly.put("mfa",true);
        var evidence=actors(parser.parse(Jwt.claims(booleanOnly).sign(keys.getPrivate()))).reviewAuthentication();
        assertNull(evidence.sessionDigest());assertNull(evidence.nonce());assertNull(evidence.authenticatedAt());assertNull(evidence.acr());assertTrue(evidence.amr().isEmpty());
        for(var invalid:List.of(Map.<String,Object>of("auth_time","now"),Map.<String,Object>of("auth_time",1.5),
                Map.<String,Object>of("sid",true),Map.<String,Object>of("amr",true),Map.<String,Object>of("amr",List.of("mfa","mfa")))){
            var claims=claims();claims.putAll(invalid);var jwt=parser.parse(Jwt.claims(claims).sign(keys.getPrivate()));
            assertEquals(401,assertThrows(Failure.class,()->actors(jwt).reviewAuthentication()).status());
        }
    }
}
