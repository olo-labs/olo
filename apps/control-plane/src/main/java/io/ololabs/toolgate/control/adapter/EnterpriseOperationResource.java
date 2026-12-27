// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.adapter;

import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids;
import io.ololabs.toolgate.contracts.ErrorCode;
import io.smallrye.common.annotation.Blocking;
import jakarta.annotation.security.*;
import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.Response;
import io.vertx.ext.web.RoutingContext;

/** Human management, authenticated Gateway and certificate-bound client routes are explicit trust boundaries. */
@Path("/api/control/v1/access") @Produces("application/json") @Blocking
public class EnterpriseOperationResource {
    @Inject TenantRequest request;
    @Inject EnterpriseOperations operations;@Inject VerifiedActors actors;@Inject ContractCodec codec;
    @Inject EndpointService endpoints;@Inject PostgresStore store;@Inject RoutingContext routing;
    @Inject io.quarkus.security.identity.SecurityIdentity security;
    @Inject VaultResource vault;@Inject TargetStatusClient targetStatus;
    @Inject DirectoryService directory;
    @Inject ServerPackages packages;@Inject Correlation correlation;@Inject InsightsService insights;
    /** v2 bodies extend these endpoints for Tool Hosts; a v2 body is recognised by a field only it has. */
    private boolean v2(String document,String field){return ((com.fasterxml.jackson.databind.JsonNode)codec.value(body(document))).has(field);}
    @POST @Path("simulate") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response simulate(String document){return reply(directory.simulate(actors.management(),body(document)));}
    @POST @Path("shadow") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response shadow(String document){return reply(directory.shadow(actors.management(),document));}
    @POST @Path("human/catalog") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response humanCatalog(String document){var actor=actors.human();return reply(new HumanRuntime(store,codec,operations,endpoints.relay(),packages).catalog(actor,actors.humanEpoch(),body(document)));}
    @POST @Path("human/invocations") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response humanInvoke(@HeaderParam("Idempotency-Key")String key,String document){var actor=actors.human();return reply(new HumanRuntime(store,codec,operations,endpoints.relay(),packages).invoke(actor,actors.humanEpoch(),body(document),key));}
    @GET @Path("human/invocations/{id}/result") @io.quarkus.security.Authenticated
    public Response humanResult(@PathParam("id")String id){var actor=actors.human();return reply(new HumanRuntime(store,codec,operations,endpoints.relay(),packages).result(actor,actors.humanEpoch(),id));}
    @GET @Path("status") @io.quarkus.security.Authenticated public Response authorityStatus(){var a=actors.management();return reply(store.transaction(a.tenant(),false,tx->{new io.ololabs.toolgate.control.application.ManagementAccess(codec).requireAll(tx.load(),a.userId(),"access_snapshot.read",System.currentTimeMillis());long seq=tx.bundleSequence();var bundle=seq==0?null:tx.bundle(seq);var value=new io.ololabs.toolgate.contracts.EnterpriseAuthorityStatus(tx.load().revision(),tx.enterprise().authorizationEpoch(),seq,bundle==null?null:bundle.directoryRevision(),tx.enterprise().adoptions());return new Store.Reply(200,codec.json(value),tx.load().revision());}));}
    @GET @Path("operations") @io.quarkus.security.Authenticated public Response operationsStatus(){var a=actors.management();return reply(store.transaction(a.tenant(),false,tx->{new io.ololabs.toolgate.control.application.ManagementAccess(codec).requireAll(tx.load(),a.userId(),"access_snapshot.read",System.currentTimeMillis());return new Store.Reply(200,codec.json(tx.enterprise().operationalStatus(System.currentTimeMillis())),tx.load().revision());}));}
    private DirectoryService.Actor gateway(){return actors.service("toolgate-relay-gateway");}
    private DirectoryService.Actor reader(){return security.hasRole("toolgate-relay-gateway")?gateway():actors.human();}
    private Response reply(Store.Reply value){return Response.status(value.status()).header("Cache-Control","no-store").header("ETag","\""+value.revision()+"\"").entity(value.body()).build();}
    private String body(String value){if(value==null||value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>65536)throw Failure.validation();return value;}
    private java.security.cert.X509Certificate peer(){if(!routing.request().isSSL())throw unauthorized();try{return (java.security.cert.X509Certificate)routing.request().sslSession().getPeerCertificates()[0];}catch(Exception invalid){throw unauthorized();}}
    private Ids.TenantId tenant(){return request.tenant();}
    private static Failure unauthorized(){return new Failure(ErrorCode.UNAUTHORIZED,401,"Direct device certificate required");}
    @GET @Path("health") @RolesAllowed("toolgate-relay-gateway")
    public Response health(){var actor=gateway();store.transaction(actor.tenant(),false,tx->{tx.load();tx.enterprise().authorizationEpoch();return null;});return Response.ok("{\"ready\":true}").header("Cache-Control","no-store").build();}
    /** Gateway admission counters for Operator Insights (ADR 031); best-effort, deduplicated by (gateway, epoch, sequence). */
    @POST @Path("insights/admissions") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response insightsAdmissions(String document){var actor=gateway();var batch=codec.model(body(document),io.ololabs.toolgate.contracts.v2.InsightsAdmissionBatch.class);
        return Response.ok(codec.json(insights.ingest(actor.tenant(),batch,System.currentTimeMillis()))).header("Cache-Control","no-store").build();}
    /** DETAILED Insights spans from the Gateway, for invocations of its own tenant (ADR 031 §9). */
    @POST @Path("insights/spans") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response insightsSpans(String document){var actor=gateway();var batch=codec.model(body(document),io.ololabs.toolgate.contracts.v2.InsightsSpanBatch.class);
        return Response.ok(codec.json(insights.ingestSpans(actor.tenant(),tx->new InsightsService.SpanSender(io.ololabs.toolgate.contracts.v2.InsightsSpanSource.GATEWAY,null),null,batch,System.currentTimeMillis()))).header("Cache-Control","no-store").build();}
    @POST @Path("invocations") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response submit(String document){return reply(operations.submit(gateway(),body(document)));}
    @POST @Path("invocations/cancel") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response cancelFromGateway(String document){return reply(operations.cancelFromGateway(gateway(),body(document)));}
    @POST @Path("invocations/reserve") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response reserve(String document){return reply(v2(document,"audience")?packages.permit(gateway(),document,correlation.id()):operations.reserve(gateway(),body(document)));}
    /** Pull mode: the Gateway hands Control a dispatch for a Tool Host that fetches its calls, then polls for the answer. */
    @POST @Path("dispatches") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response relay(String document){return reply(packages.relay(gateway(),PackageResource.large(document)));}
    @GET @Path("dispatches/{id}") @RolesAllowed("toolgate-relay-gateway")
    public Response relayed(@PathParam("id")String id){return reply(packages.relayed(gateway(),id));}
    @GET @Path("operations/evidence") @io.quarkus.security.Authenticated
    public Response evidence(@QueryParam("after")String after,@QueryParam("limit")@DefaultValue("50")int limit){return reply(operations.evidenceExport(actors.human(),after,limit));}
    @GET @Path("invocations") @io.quarkus.security.Authenticated
    public Response invocations(@QueryParam("after")String after,@QueryParam("limit")@DefaultValue("50")int limit){return reply(operations.page(actors.human(),after,limit));}
    @POST @Path("invocations/{id}/reconciliation") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response propose(@PathParam("id")String id,@HeaderParam("Idempotency-Key")String key,String document){return reply(operations.proposeReconciliation(actors.human(),id,body(document),key));}
    @POST @Path("invocations/{id}/effects/{effect}/lookup") @io.quarkus.security.Authenticated
    public Response lookupEffect(@PathParam("id")String id,@PathParam("effect")String effect){
        return reply(new TargetLookups(store,codec,operations,vault::service,targetStatus).lookup(actors.human(),id,effect));
    }
    @GET @Path("reconciliations/{id}") @io.quarkus.security.Authenticated
    public Response reconciliation(@PathParam("id")String id){return reply(operations.reconciliation(actors.human(),id));}
    @POST @Path("reconciliations/{id}/decision") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response reconcile(@PathParam("id")String id,String document){return reply(operations.reconcile(actors.human(),id,body(document)));}
    @POST @Path("invocations/{id}/status") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response callerStatus(@PathParam("id")String id,String document){return reply(operations.readFromGateway(gateway(),id,body(document)));}
    @POST @Path("invocations/{id}/history") @Consumes("application/json") @RolesAllowed("toolgate-relay-gateway")
    public Response callerHistory(@PathParam("id")String id,@QueryParam("cursor")String cursor,
            @QueryParam("limit")@DefaultValue("50")int limit,String document){
        return reply(operations.historyFromGateway(gateway(),id,body(document),cursor,limit));
    }
    @GET @Path("invocations/{id}/history") @io.quarkus.security.Authenticated
    public Response history(@PathParam("id")String id,@QueryParam("cursor")String cursor,
            @QueryParam("limit")@DefaultValue("50")int limit){return reply(operations.history(reader(),id,cursor,limit));}
    @GET @Path("invocations/{id}") @io.quarkus.security.Authenticated
    public Response invocation(@PathParam("id")String id){return reply(operations.get(reader(),id));}
    @GET @Path("invocations/{id}/effect-consent") @io.quarkus.security.Authenticated
    public Response effectConsent(@PathParam("id")String id){return reply(operations.effectConsent(actors.human(),id));}
    @POST @Path("invocations/{id}/effect-consent/approve") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response approveEffectConsent(@PathParam("id")String id,String document){return reply(operations.decideEffectConsentAuthenticated(actors.human(),actors.reviewAuthentication(),id,body(document),false));}
    @POST @Path("invocations/{id}/effect-consent/revoke") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response revokeEffectConsent(@PathParam("id")String id,String document){return reply(operations.decideEffectConsent(actors.human(),id,body(document),true));}
    @POST @Path("invocations/{id}/effect-consent/challenge") @Consumes("application/json") @io.quarkus.security.Authenticated
    public Response effectConsentChallenge(@PathParam("id")String id,String document){return reply(operations.reviewChallenge(actors.human(),actors.reviewAuthentication(),id,body(document),true));}
    @POST @Path("invocations/{id}/cancel") @io.quarkus.security.Authenticated
    public Response cancel(@PathParam("id")String id,@HeaderParam("If-Match")String etag){if(etag==null||!etag.matches("\"[1-9][0-9]{0,15}\""))throw Failure.validation();long revision=Long.parseLong(etag.substring(1,etag.length()-1));if(revision>9007199254740991L)throw Failure.validation();return reply(operations.cancel(actors.human(),id,revision));}
    @POST @Path("permits/consume") @Consumes("application/json") @PermitAll
    public Response consume(String document){var certificate=peer();java.util.function.Function<Store.Session,String> device=tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId();
        return reply(operations.consumeInvocation(tenant(),device,body(document)));}
    @POST @Path("native-permits/consume") @Consumes("application/json") @PermitAll
    public Response consumeNative(String document){var certificate=peer();return reply(operations.consume(tenant(),
        tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),body(document)));}
    @POST @Path("invocations/{id}/heartbeat") @Consumes("application/json") @PermitAll
    public Response heartbeat(@PathParam("id")String id,String document){var certificate=peer();return reply(operations.heartbeat(tenant(),tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),id,body(document)));}
    @POST @Path("effects/authorize") @Consumes("application/json") @PermitAll
    public Response authorizeEffect(String document){
        var certificate=peer();
        if(document==null||document.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>2*1024*1024)throw Failure.validation();
        return reply(new EffectGrants(store,codec,operations).issue(tenant(),
            tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),executorKey(certificate),document));
    }
    private String executorKey(java.security.cert.X509Certificate certificate){
        try{return java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(certificate.getPublicKey().getEncoded()));}
        catch(java.security.GeneralSecurityException invalid){throw ManagementAccess.denied();}
    }
    @POST @Path("effects/sending") @Consumes("application/json") @PermitAll
    public Response sendingEffect(String document){
        var certificate=peer();return reply(new EffectGrants(store,codec,operations).sending(tenant(),
            tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),body(document)));
    }
    @POST @Path("effects/report") @Consumes("application/json") @PermitAll
    public Response report(@HeaderParam("Toolgate-Fencing-Token")String fencingToken,String document){var certificate=peer();java.util.function.Function<Store.Session,String> device=tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId();
        return reply(v2(document,"fencingToken")?operations.reportInvocation(tenant(),device,document,fencingToken==null?"":fencingToken):operations.report(tenant(),device,body(document)));}
    @GET @Path("invocations/{id}/device-outcome") @PermitAll
    public Response deviceOutcome(@PathParam("id")String id){var certificate=peer();return reply(operations.deviceOutcome(tenant(),tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),id));}
    /** Run-response frames from the executor that admitted the invocation; the device certificate and fencing token bind them. */
    /** DETAILED Insights spans from the executor the invocation was placed on, with its device certificate. */
    @POST @Path("invocations/{id}/insights/spans") @Consumes("application/json") @PermitAll
    public Response invocationSpans(@PathParam("id")String id,String document){var certificate=peer();var batch=codec.model(body(document),io.ololabs.toolgate.contracts.v2.InsightsSpanBatch.class);
        return Response.ok(codec.json(insights.ingestSpans(tenant(),tx->{String device=endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId();
            return new InsightsService.SpanSender(tx.packages().toolHost(device)!=null?io.ololabs.toolgate.contracts.v2.InsightsSpanSource.TOOL_HOST:io.ololabs.toolgate.contracts.v2.InsightsSpanSource.CLIENT,device);},
            Ids.valid(id),batch,System.currentTimeMillis()))).header("Cache-Control","no-store").build();}
    @POST @Path("invocations/{id}/events") @Consumes("application/json") @PermitAll
    public Response events(@PathParam("id")String id,String document){var certificate=peer();return reply(new RunEvents(store,codec,operations).ingest(tenant(),tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),id,body(document)));}
    /** Authorized cursor replay of an invocation's retained run-response events. */
    @GET @Path("invocations/{id}/events") @io.quarkus.security.Authenticated
    public Response eventPage(@PathParam("id")String id,@QueryParam("after")@DefaultValue("0")long after,@QueryParam("limit")@DefaultValue("200")int limit){return reply(new RunEvents(store,codec,operations).page(actors.human(),id,after,limit));}
    @POST @Path("secrets/deliver") @Consumes("application/json") @PermitAll
    public Response secret(@HeaderParam("Toolgate-Fencing-Token")String fencingToken,String document){var certificate=peer();return reply(vault.service().deliver(tenant(),tx->endpoints.authenticate(tx,certificate,System.currentTimeMillis()).deviceId(),body(document),fencingToken,operations));}
}
