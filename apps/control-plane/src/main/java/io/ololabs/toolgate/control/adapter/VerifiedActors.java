// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.adapter;

import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids;
import io.ololabs.toolgate.contracts.ErrorCode;
import jakarta.enterprise.context.RequestScoped;
import jakarta.inject.Inject;
import org.eclipse.microprofile.jwt.JsonWebToken;

/** The HTTP security layer verifies JWT signatures, issuer and audience before this adapter runs.
 * Stable human identity is resolved once per request; IdP role names never grant directory access.
 * Dedicated machine routes retain their authenticated service roles and cannot become human admins.
 */
@RequestScoped
public class VerifiedActors {
    @Inject JsonWebToken jwt;
    @Inject PostgresStore store;
    @Inject ContractCodec codec;
    @Inject DirectoryService directory;
    @Inject TenantRequest request;
    @Inject io.quarkus.security.identity.SecurityIdentity security;
    @Inject org.eclipse.microprofile.config.Config config;
    long runtimeCredentialTtl=900;
    @jakarta.annotation.PostConstruct void configure() {
        runtimeCredentialTtl=config.getOptionalValue("toolgate.control.runtime.credential-ttl-seconds",Long.class).orElse(900L);
        if(runtimeCredentialTtl<1||runtimeCredentialTtl>2592000)throw new IllegalArgumentException("Invalid runtime credential lifetime");
    }
    private DirectoryService.Actor human; private long sessionEpoch;

    private DirectoryService.Actor principal() {return principal(900);}
    private DirectoryService.Actor principal(long lifetime) {
        if(security.isAnonymous())throw unauthorized();
        Object tenant=jwt.getClaim("tenant_id");long now=System.currentTimeMillis()/1000;
        if(!(tenant instanceof String value)||jwt.getIssuer()==null||jwt.getSubject()==null||jwt.getSubject().isBlank()
            ||jwt.getIssuedAtTime()>now||jwt.getIssuedAtTime()<now-lifetime||jwt.getExpirationTime()<=now
            ||jwt.getExpirationTime()<=jwt.getIssuedAtTime()||jwt.getExpirationTime()-jwt.getIssuedAtTime()>lifetime)throw unauthorized();
        TenantRequestResolver.principal(request.context(),value);
        try {return new DirectoryService.Actor(new Ids.TenantId(value),DirectoryService.digest(jwt.getIssuer()+"\n"+jwt.getSubject()),false);}
        catch(IllegalArgumentException invalid) {throw unauthorized();}
    }
    public DirectoryService.Actor human() {
        if(human!=null)return human;
        var principal=principal();Object user=jwt.getClaim("user_id"),epoch=jwt.getClaim("session_epoch");
        epoch=integerClaim(epoch);
        if(user!=null&&!(user instanceof String)||epoch!=null&&(!(epoch instanceof Number n)||!Double.isFinite(n.doubleValue())||n.doubleValue()!=n.longValue()||n.longValue()<1||n.longValue()>9007199254740991L))throw unauthorized();
        var identity=new IdentityIntake(store,codec).observe(principal.tenant(),jwt.getIssuer(),jwt.getSubject(),
            user instanceof String id?id:null,epoch instanceof Number n?n.longValue():null,
            jwt.getIssuedAtTime()*1000,jwt.getExpirationTime()*1000,System.currentTimeMillis());
        if(!identity.enabled())throw new Failure(ErrorCode.FORBIDDEN,403,"User awaits administrator enablement");
        sessionEpoch=identity.sessionEpoch();var session=DirectoryService.digest(jwt.getRawToken());
        var current=store.transaction(principal.tenant(),false,tx->ConsoleDeviceSessions.current(tx,codec,session,identity.userId(),System.currentTimeMillis()));
        human=directory.portalActor(principal.tenant(),principal.id(),identity.userId()).consoleSession(session,jwt.getExpirationTime()*1000,current);return human;
    }
    public long humanEpoch(){human();return sessionEpoch;}
    /** Values reach approval code only after the ingress verifies JWT signature, issuer, audience and lifetime. */
    public ReviewAuthentication reviewAuthentication() {
        var actor=human();if(actor.sessionExpiresAt()==null)throw unauthorized();String sid=stringClaim(jwt.getClaim("sid")),nonce=stringClaim(jwt.getClaim("nonce"));
        String acr=stringClaim(jwt.getClaim("acr"));
        Long authenticatedAt=authenticationTime();
        var amr=new java.util.ArrayList<String>();Object methods=jwt.getClaim("amr");
        if(methods!=null) {
            if(!(methods instanceof java.util.Collection<?> values)||values.size()>16)throw unauthorized();
            for(var value:(java.util.Collection<?>)methods) {
                var method=stringClaim(value);if(method==null||method.isBlank()||method.length()>256||amr.contains(method))throw unauthorized();amr.add(method);
            }
        }
        String session=sid==null?null:DirectoryService.digest(jwt.getIssuer()+"\n"+jwt.getSubject()+"\n"+sid);
        var audiences=jwt.getAudience();if(audiences==null||audiences.isEmpty())throw unauthorized();
        return new ReviewAuthentication(jwt.getIssuer(),audiences,session,humanEpoch(),actor.sessionExpiresAt(),authenticatedAt,acr,amr,nonce);
    }
    /** SmallRye coerces numeric dates to long and defaults missing dates to zero.
     * Inspect the exact JSON type only after human() has authenticated this signed token. */
    private Long authenticationTime() {
        var token=jwt.getRawToken();
        int first=token.indexOf('.'),last=token.lastIndexOf('.');
        if(first<1||last<=first+1||last==token.length()-1)throw unauthorized();
        try {
            var bytes=java.util.Base64.getUrlDecoder().decode(token.substring(first+1,last));
            var claims=(com.fasterxml.jackson.databind.JsonNode)codec.value(new String(bytes,java.nio.charset.StandardCharsets.UTF_8));
            var time=claims.get("auth_time");
            if(time==null)return null;
            if(!time.isIntegralNumber()||!time.canConvertToLong()||time.longValue()<0||time.longValue()>9007199254740L)throw unauthorized();
            return time.longValue()*1000;
        }catch(IllegalArgumentException|Failure invalid){throw unauthorized();}
    }
    private static String stringClaim(Object value) {
        if(value==null)return null;
        String result=value instanceof jakarta.json.JsonString string?string.getString():value instanceof String string?string:null;
        if(result==null||result.isBlank()||result.length()>2048||result.codePoints().anyMatch(Character::isISOControl))throw unauthorized();
        return result;
    }
    public DirectoryService.Actor management() {
        var actor=human();directory.requirePortal(actor,actor.userId());return actor;
    }
    public DirectoryService.Actor service(String role) {
        long lifetime=900;
        if(role.equals("toolgate-workflow-runtime")) {
            if(runtimeCredentialTtl<1||runtimeCredentialTtl>2592000)throw unauthorized();
            lifetime=runtimeCredentialTtl;
        }
        var actor=principal(lifetime);
        if(!security.hasRole(role))throw new Failure(ErrorCode.FORBIDDEN,403,"Service identity required");
        // Authentication roles are accepted only by explicit machine endpoints, never CRUD adapters.
        return actor;
    }
    public DirectoryService.Actor bundleReader() {
        return security.hasRole("toolgate-bundle-reader")?service("toolgate-bundle-reader"):management();
    }
    private static Failure unauthorized() {return new Failure(ErrorCode.UNAUTHORIZED,401,"Invalid verified identity");}
    /** MicroProfile custom numeric claims can arrive as JSON-P values. */
    static Object integerClaim(Object value) {
        if(value instanceof jakarta.json.JsonNumber number) {
            if(!number.isIntegral())throw unauthorized();
            try {return number.longValueExact();}catch(ArithmeticException invalid){throw unauthorized();}
        }
        return value;
    }
}
