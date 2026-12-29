// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.ololabs.toolgate.control.adapter.*;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import io.ololabs.toolgate.contracts.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** Reviewed JSON activation and refusal through the actual durable stores and runtime admission. */
final class ExecutionSecurityJsonConfigurationTest {
    @TempDir java.nio.file.Path temp;
    private EnterpriseConfigurationTest f;
    @BeforeAll static void key() throws Exception { EnterpriseOperationTest.signingKey(); }

    private void setup(boolean postgres) throws Exception {
        f=new EnterpriseConfigurationTest();f.temp=temp;f.setup();
        if(postgres) {
            String base=System.getenv("CONTROL_TEST_URL"),password=System.getenv("CONTROL_TEST_PASSWORD");
            Assumptions.assumeTrue(base!=null&&password!=null,"Isolated PostgreSQL required");
            var seed=f.fixture.store.transaction(f.requester.tenant(),false,tx->tx.load());
            String database="security_json_"+UUID.randomUUID().toString().replace("-","");
            try(var c=java.sql.DriverManager.getConnection(base,"control_migrator",password);var s=c.createStatement()){s.execute("CREATE DATABASE "+database);}
            String url=base.replace("/control?","/"+database+"?");
            org.flywaydb.core.Flyway.configure().dataSource(url,"control_migrator",password).load().migrate();
            var source=new org.postgresql.ds.PGSimpleDataSource();source.setURL(url);source.setUser("control_app");source.setPassword(password);
            f.fixture.store=new PostgresStore(io.ololabs.toolgate.control.fixtures.Tenants.database(source),f.fixture.graph.codec);
            f.fixture.store.transaction(f.requester.tenant(),true,tx->{tx.save(tx.load(),seed);return null;});
            f.fixture.directory=new DirectoryService(f.fixture.store,f.fixture.graph.codec,512,1048576);
        }
        f.changes=new ConfigurationChanges(f.fixture.store,f.fixture.graph.codec,Clock.systemUTC(),512,1048576);
        f.reviews(1);
    }
    private ContractCodec codec(){return f.fixture.graph.codec;}
    private long revision(){return f.fixture.store.transaction(f.requester.tenant(),false,tx->tx.load().revision());}
    private EnterpriseConfigurationChange propose(ControlEntityKind kind,String id,String document,long expected,String key) {
        var command=new EnterpriseConfigurationCommand(EnterpriseConfigurationOperation.UPDATE,kind,id,document,expected);
        return codec().model(f.changes.create(f.requester,command,key,"security-json").body(),EnterpriseConfigurationChange.class);
    }
    private EnterpriseConfigurationChange review(EnterpriseConfigurationChange change) {
        change=f.transition(f.requester,change,"SUBMIT");
        var pending=change;
        assertThrows(Failure.class,()->f.transition(f.requester,pending,"APPROVE"));
        return f.transition(f.checker,change,"APPROVE");
    }
    private EnterpriseConfigurationChange apply(EnterpriseConfigurationChange change) {
        return f.transition(f.requester,review(change),"APPLY");
    }
    private ObjectNode binding() {
        return (ObjectNode)codec().value(f.fixture.directory.get(f.requester,Kind.BINDING,"binding-a").body());
    }
    private ObjectNode profile() {
        return (ObjectNode)codec().value("""
            {"id":"billing-key","toolId":"tool","routeId":"send","targetOrigin":"https://billing.example.invalid",
             "method":"API_KEY","credentialOwner":"TENANT_SERVICE","secretName":"billing-key","header":"x-api-key","scopes":[]}
            """);
    }
    private ObjectNode runtimeCall(EnterpriseOperationTest rig,String id,long credentialEpoch) {
        var call=(ObjectNode)codec().value(codec().json(rig.request(id,"data/report.txt")));
        ((ObjectNode)call.path("context")).put("credentialEpoch",credentialEpoch);
        return call;
    }
    private void scenario(boolean postgres) throws Exception {
        setup(postgres);
        var before=revision();
        var body=binding();body.putArray("authenticationProfiles").add(profile());
        assertThrows(Failure.class,()->propose(ControlEntityKind.BINDING,"binding-a",body.toString(),1,"missing-secret"));
        assertEquals(before,revision());
        f.fixture.store.transaction(f.requester.tenant(),true,tx->{
            tx.enterprise().saveSecret(new EnterpriseStore.Secret("billing-key","tools-a","devices-a",1,1,"opaque-ciphertext-fixture"));return null;
        });
        var first=propose(ControlEntityKind.BINDING,"binding-a",body.toString(),1,"review-auth");
        var competing=propose(ControlEntityKind.BINDING,"binding-a",body.toString(),1,"competing-auth");
        assertEquals(before,revision()); // Preview never activates a credential binding.
        var approved=List.of(review(first),review(competing));
        var pool=Executors.newFixedThreadPool(2);
        try {
            var jobs=new ArrayList<Callable<Boolean>>();
            for(var change:approved)jobs.add(()->{
                try {return f.transition(f.requester,change,"APPLY").state()==EnterpriseConfigurationState.APPLIED;}
                catch(Failure conflict){assertEquals(409,conflict.status());return false;}
            });
            int winners=0;for(var result:pool.invokeAll(jobs))if(result.get())winners++;
            assertEquals(1,winners);
        } finally {pool.shutdownNow();}
        assertEquals(before+1,revision());
        var persisted=codec().model(f.fixture.directory.get(f.requester,Kind.BINDING,"binding-a").body(),ControlExecutionBinding.class);
        assertEquals("billing-key",persisted.authenticationProfiles().getFirst().secretName());
        var exported=f.fixture.directory.export(f.requester,false);
        assertTrue(exported.body().contains("authenticationProfiles"));
        assertFalse(exported.body().contains("opaque-ciphertext-fixture"));
        var invalid=(ObjectNode)codec().value(exported.body());
        ((ObjectNode)invalid.withArray("bindings").get(0)).putArray("authenticationProfiles").add(profile().put("method","CUSTOM"));
        var importBody=codec().json(Map.of("snapshot",invalid,"mode","MERGE","dryRun",false));
        assertThrows(Failure.class,()->f.fixture.directory.importConfig(f.requester,importBody,false,revision(),"invalid-auth-import","security-json"));
        assertEquals(before+1,revision());
        // A credential reference in another tenant cannot be resolved by name in this tenant.
        var foreign=body.deepCopy();((ObjectNode)foreign.withArray("authenticationProfiles").get(0)).put("secretName","foreign-only");foreign.put("revision",persisted.revision());
        var other=io.ololabs.toolgate.control.fixtures.Tenants.id("other");
        f.fixture.store.transaction(other,true,tx->{tx.enterprise().saveSecret(new EnterpriseStore.Secret("foreign-only","tools-a","devices-a",1,1,"foreign-ciphertext"));return null;});
        assertThrows(Failure.class,()->propose(ControlEntityKind.BINDING,"binding-a",foreign.toString(),persisted.revision(),"foreign-reference"));
        assertEquals(before+1,revision());
        // Current admission cannot silently ignore a credential profile before broker support is qualified.
        var graph=f.fixture.graph;
        var decision=f.fixture.store.transaction(f.requester.tenant(),false,tx->{
            var request=graph.input(graph.context(io.ololabs.toolgate.contracts.v2.RequestMode.DELEGATED,"binding-a"),List.of(new ResourceDescriptor(ResourceKind.FILE,"data/report.txt")));
            var current=new EnterpriseEvaluation(request.context(),request.toolId(),request.action(),request.argumentsDigest(),request.resources(),request.toolDigest(),request.packageDigest(),request.nowUnixMs(),tx.load().revision(),true,null,null);
            return new EnterpriseEvaluator(codec()).evaluate(f.requester.tenant(),tx.load(),current);
        });
        assertEquals(Decision.BLOCK,decision.decision());assertEquals(EnterpriseDecisionReason.ENFORCEMENT_UNAVAILABLE,decision.reason());
        f.fixture.store.transaction(f.requester.tenant(),false,tx->{assertNull(tx.enterprise().invocation("request"));return null;});
        // The same snapshot and references can be validated without applying or exposing custody.
        var dry=codec().json(Map.of("snapshot",codec().value(exported.body()),"mode","MERGE","dryRun",true));
        var result=f.fixture.directory.importConfig(f.requester,dry,false,revision(),"dry-export","security-json");
        assertEquals(200,result.status());assertEquals(before+1,revision());
        // Configure the parameter guardrail through the same reviewed JSON path.
        var cleared=binding();cleared.remove("authenticationProfiles");
        apply(propose(ControlEntityKind.BINDING,"binding-a",cleared.toString(),persisted.revision(),"clear-auth"));
        graph.policy("parameter-review",Decision.ASK);
        var policy=(ObjectNode)codec().value(graph.entries.get(Kind.POLICY.id("parameter-review")).document());
        policy.set("approvalRequirements",(ObjectNode)codec().value("""
            {"quorum":2,"stepUp":{"id":"payment-mfa","issuer":"https://review-identity.example.test",
             "audience":"toolgate-control","acrValues":["urn:example:mfa"],"amrValues":["mfa"],
             "maxAgeSeconds":300,"challengeTtlSeconds":120}}
            """));
        policy.set("parameterRules",(ObjectNode)codec().value("""
            {"requirements":[{"pointer":"/amountMinorUnits","type":"INTEGER","minimum":0}],
             "predicate":{"operator":"GT","pointer":"/amountMinorUnits","type":"INTEGER","value":1000000}}
            """));
        var command=new EnterpriseConfigurationCommand(EnterpriseConfigurationOperation.CREATE,ControlEntityKind.POLICY,"parameter-review",policy.toString(),0L);
        var proposal=codec().model(f.changes.create(f.requester,command,"parameter-policy","security-json").body(),EnterpriseConfigurationChange.class);
        apply(proposal);
        assertNotNull(codec().model(f.fixture.directory.get(f.requester,Kind.POLICY,"parameter-review").body(),ControlPolicy.class).parameterRules());
        long runtimeTime=System.currentTimeMillis();
        var workload=(ObjectNode)codec().value(f.fixture.directory.get(f.requester,Kind.WORKLOAD_BINDING,"workload").body());
        long credentialEpoch=workload.path("credentialEpoch").longValue()+1;
        workload.put("expiresAtUnixMs",runtimeTime+600000).put("credentialEpoch",credentialEpoch);
        apply(propose(ControlEntityKind.WORKLOAD_BINDING,"workload",workload.toString(),workload.path("revision").longValue(),"refresh-runtime-credential"));
        EnterpriseConformanceTest.endpoint(f.fixture.store,codec(),"device",runtimeTime);
        var rig=new EnterpriseOperationTest();rig.graph=graph;rig.store=f.fixture.store;
        rig.gateway=new DirectoryService.Actor(f.requester.tenant(),"e".repeat(64),false);
        rig.operations=new EnterpriseOperations(rig.store,codec(),new RsaEffectSigner(EnterpriseOperationTest.key,"permit-key",codec()),
            Clock.systemUTC(),"control","toolgate-client",60000,100);
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.submit(rig.gateway,
            runtimeCall(rig,"missing-required-parameter-call",credentialEpoch).toString())).status());
        f.fixture.store.transaction(f.requester.tenant(),false,tx->{assertNull(tx.enterprise().invocation("missing-required-parameter-call"));return null;});
        // The reviewed JSON rule is enforced on actual original arguments after activation.
        for(long amount:List.of(1000000L,1000001L)) {
            var call=runtimeCall(rig,"configured-amount-"+amount,credentialEpoch);
            ((ObjectNode)call.path("request").path("arguments")).put("amountMinorUnits",amount);
            var admitted=codec().model(rig.operations.submit(rig.gateway,call.toString()).body(),EnterpriseInvocation.class);
            assertEquals(amount==1000000L?EnterpriseInvocationState.QUEUED:EnterpriseInvocationState.PENDING_APPROVAL,admitted.state());
            if(amount>1000000L){
                var approval=rig.approval(admitted);
                assertEquals(List.of("parameter-review"),approval.obligationIds());
                var frozen=approval.requirements().getFirst();
                assertEquals(2L,frozen.quorum());
                assertEquals("payment-mfa",frozen.stepUp().id());
                assertEquals(List.of("mfa"),frozen.stepUp().amrValues());
                ((ObjectNode)call.path("request").path("arguments")).put("amountMinorUnits",1000002L);
                assertEquals(409,assertThrows(Failure.class,()->rig.operations.submit(rig.gateway,call.toString())).status());
            }
        }
        // Revocation also uses reviewed activation and persists the disabled policy.
        var saved=(ObjectNode)codec().value(f.fixture.directory.get(f.requester,Kind.POLICY,"parameter-review").body());
        saved.put("enabled",false);
        apply(propose(ControlEntityKind.POLICY,"parameter-review",saved.toString(),saved.path("revision").longValue(),"disable-parameter-policy"));
        assertFalse(codec().model(f.fixture.directory.get(f.requester,Kind.POLICY,"parameter-review").body(),ControlPolicy.class).enabled());
        // A later custody problem must not block independent identity revocation.
        var restored=binding();restored.putArray("authenticationProfiles").add(profile());
        apply(propose(ControlEntityKind.BINDING,"binding-a",restored.toString(),restored.path("revision").longValue(),"restore-auth-profile"));
        f.fixture.store.transaction(f.requester.tenant(),true,tx->{
            tx.enterprise().saveSecret(new EnterpriseStore.Secret("billing-key","default-tools","default-devices",2,1,"opaque-rotated-ciphertext"));return null;
        });
        var user=(ObjectNode)codec().value(f.fixture.directory.get(f.requester,Kind.USER,"bob").body());user.put("enabled",false);
        apply(propose(ControlEntityKind.USER,"bob",user.toString(),user.path("revision").longValue(),"revoke-user-during-custody-incident"));
        assertFalse(codec().model(f.fixture.directory.get(f.requester,Kind.USER,"bob").body(),ControlUser.class).enabled());
    }
    @Test void reviewedJsonActivationAndDenialOnSqlite() throws Exception {scenario(false);}
    @Test void reviewedJsonActivationAndDenialOnPostgresRuntimeRole() throws Exception {scenario(true);}
}
