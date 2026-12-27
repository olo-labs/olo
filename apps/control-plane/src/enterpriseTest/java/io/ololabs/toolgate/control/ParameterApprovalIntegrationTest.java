// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.ololabs.toolgate.control.adapter.*;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import io.ololabs.toolgate.contracts.*;
import java.nio.file.Path;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

/** Control admission/permit checks with a local effect witness; not a qualification of broker egress or native containment. */
final class ParameterApprovalIntegrationTest {
    @TempDir Path temp;
    private EnterpriseOperationTest f;
    @BeforeAll static void key() throws Exception {EnterpriseOperationTest.signingKey();}
    private void setup(boolean postgres) throws Exception {
        f=new EnterpriseOperationTest();f.temp=temp;f.setup();
        if(postgres) {
            String base=System.getenv("CONTROL_TEST_URL"),password=System.getenv("CONTROL_TEST_PASSWORD");
            assertNotNull(base,"PostgreSQL qualification requires CONTROL_TEST_URL");
            String database="parameters_"+java.util.UUID.randomUUID().toString().replace("-","");
            try(var c=java.sql.DriverManager.getConnection(base,"control_migrator",password);var s=c.createStatement()) {s.execute("CREATE DATABASE "+database);}
            String url=base.replace("/control?","/"+database+"?");
            org.flywaydb.core.Flyway.configure().dataSource(url,"control_migrator",password).load().migrate();
            var source=new org.postgresql.ds.PGSimpleDataSource();source.setURL(url);source.setUser("control_app");source.setPassword(password);
            f.keyPolicySource=source;f.store=new PostgresStore(io.ololabs.toolgate.control.fixtures.Tenants.database(source),f.graph.codec);
            f.store.transaction(f.gateway.tenant(),true,tx->{tx.save(tx.load(),f.graph.directory());return null;});
            EnterpriseConformanceTest.online(f.store,f.graph.codec,"device");
            restart();
        }
    }
    private void restart() {
        f.store=new PostgresStore(io.ololabs.toolgate.control.fixtures.Tenants.database(f.keyPolicySource),f.graph.codec);
        f.operations=new EnterpriseOperations(f.store,f.graph.codec,f.signer,f.clock,"control","toolgate-client",60000,100);
    }
    private void policy(String id,Decision decision,long threshold) {
        f.graph.policy(id,decision);
        var node=(ObjectNode)f.graph.codec.value(f.graph.entries.get(Kind.POLICY.id(id)).document());
        node.set("parameterRules",(ObjectNode)f.graph.codec.value("""
            {"requirements":[{"pointer":"/amount","type":"INTEGER","minimum":0},
              {"pointer":"/currency","type":"STRING","allowedValues":["INR"]}],
             "predicate":{"operator":"GT","pointer":"/amount","type":"INTEGER","value":%d}}
            """.formatted(threshold)));
        f.graph.add(Kind.POLICY,f.graph.codec.model(node.toString(),ControlPolicy.class));
    }
    private EnterpriseInvocationRequest request(String id,long amount) {
        var original=f.request(id,"data/report.txt");
        var node=(ObjectNode)f.graph.codec.value(f.graph.codec.json(original));
        var args=(ObjectNode)node.path("request").path("arguments");args.put("amount",amount);args.put("currency","INR");
        return f.graph.codec.model(node.toString(),EnterpriseInvocationRequest.class);
    }
    private EnterpriseInvocation submit(String id,long amount) {
        return f.graph.codec.model(f.operations.submit(f.gateway,f.graph.codec.json(request(id,amount))).body(),EnterpriseInvocation.class);
    }
    private void facts(String id,int count) {
        f.store.transaction(f.gateway.tenant(),false,tx->{assertEquals(count,tx.enterprise().parameterFacts(id).size());return null;});
    }
    private EnterpriseApproval approve(EnterpriseApproval approval,String obligation) {
        return f.graph.codec.model(f.operations.decide(f.reviewer,approval.id(),f.graph.codec.json(
            new EnterpriseApprovalDecisionRequest(approval.revision(),obligation,EnterpriseReviewDecision.APPROVE,null)),
            "review-"+approval.invocationId()+"-"+obligation).body(),EnterpriseApproval.class);
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void signedConsumptionGuardsAnObservedLocalTargetAndChangedMappingHasNoEffect(boolean postgres) throws Exception {
        setup(postgres);policy("review",Decision.ASK,1000000);f.saveGraph();
        Path target=temp.resolve("target.txt");java.nio.file.Files.writeString(target,"");
        var pending=submit("target-accepted",1000001);
        assertThrows(Failure.class,()->f.reserve(pending));assertEquals("",java.nio.file.Files.readString(target));
        approve(f.approval(pending),"review");var reservation=f.reserve(submit("target-accepted",1000001));
        var changed=(ObjectNode)f.graph.codec.value(f.consumption(reservation));changed.put("argumentsDigest","c".repeat(64));
        assertThrows(Failure.class,()->{
            f.operations.consume(f.gateway.tenant(),"device",changed.toString());java.nio.file.Files.writeString(target,"forged");
        });
        assertEquals("",java.nio.file.Files.readString(target));
        f.consume(reservation);java.nio.file.Files.writeString(target,"accepted");
        var stale=submit("target-mapping",1000001);approve(f.approval(stale),"review");
        var old=f.reserve(submit("target-mapping",1000001));
        var extractor=(ObjectNode)f.graph.codec.value(f.graph.entries.get(Kind.EXTRACTOR.id("extractor")).document());
        extractor.put("version","2.0.0");f.graph.add(Kind.EXTRACTOR,f.graph.codec.model(extractor.toString(),ControlResourceExtractor.class));f.saveGraph();
        assertThrows(Failure.class,()->{f.consume(old);java.nio.file.Files.writeString(target,"stale");});
        assertEquals("accepted",java.nio.file.Files.readString(target));
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void blockPrevailsInEitherOrderAndCallerCannotSupplyAuthority(boolean postgres) throws Exception {
        setup(postgres);
        for(var ids:java.util.List.of(java.util.List.of("a-block","z-allow"),java.util.List.of("z-block","a-allow"))) {
            policy(ids.get(0),Decision.BLOCK,1000000);policy(ids.get(1),Decision.ALLOW,1000000);f.saveGraph();
            assertThrows(Failure.class,()->submit("blocked",1000001));
            f.graph.entries.entrySet().removeIf(entry->entry.getKey().kind()==Kind.POLICY);
        }
        policy("review",Decision.ASK,1000000);f.saveGraph();
        var original=(ObjectNode)f.graph.codec.value(f.graph.codec.json(request("injection",1000001)));
        original.putObject("parameterFacts").put("review",false);
        assertThrows(Failure.class,()->f.operations.submit(f.gateway,original.toString()));
        original.remove("parameterFacts");
        ((ObjectNode)original.path("request").path("arguments")).put("tenant","other").put("approval",true)
            .put("actor","admin").put("operation","discovery").put("discovery",true);
        var invocation=f.graph.codec.model(f.operations.submit(f.gateway,original.toString()).body(),EnterpriseInvocation.class);
        assertEquals(EnterpriseInvocationState.PENDING_APPROVAL,invocation.state());
        assertEquals("alice",invocation.evaluation().context().userId());assertEquals(f.gateway.tenant().value(),invocation.evaluation().context().tenantId());
        var user=(ObjectNode)f.graph.codec.value(f.graph.entries.get(Kind.USER.id("admin")).document());user.put("enabled",false);
        f.graph.add(Kind.USER,f.graph.codec.model(user.toString(),ControlUser.class));f.saveGraph();
        assertThrows(Failure.class,()->approve(f.approval(invocation),"review"));
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void conditionalApprovalStaysBoundAcrossRestartReservationAndConsumption(boolean postgres) throws Exception {
        setup(postgres);policy("amount-a",Decision.ASK,1000000);policy("amount-b",Decision.ASK,1000000);f.saveGraph();
        var below=submit("below",999999);assertEquals(EnterpriseInvocationState.QUEUED,below.state());
        f.store.transaction(f.gateway.tenant(),false,tx->{
            var evaluator=new EnterpriseEvaluator(f.graph.codec);
            assertEquals(EnterpriseDecisionReason.EVIDENCE_MISSING,evaluator.evaluate(f.gateway.tenant(),tx.load(),below.evaluation()).reason());
            assertEquals(Decision.ALLOW,evaluator.evaluateDiscovery(f.gateway.tenant(),tx.load(),below.evaluation(),budget->null).decision());
            return null;
        });
        assertEquals(EnterpriseInvocationState.QUEUED,submit("equal",1000000).state());
        var pending=submit("above",1000001);assertEquals(EnterpriseInvocationState.PENDING_APPROVAL,pending.state());
        facts("above",2);facts("below",2);
        var approval=f.approval(pending);assertEquals(java.util.List.of("amount-a","amount-b"),approval.obligationIds());
        assertThrows(Failure.class,()->f.reserve(pending));
        assertThrows(Failure.class,()->submit("above",1000002));
        approval=approve(approval,"amount-a");assertEquals(EnterpriseApprovalState.PENDING,approval.state());
        assertThrows(Failure.class,()->f.reserve(pending));
        approval=approve(approval,"amount-b");assertEquals(EnterpriseApprovalState.APPROVED,approval.state());
        restart();facts("above",2);
        var approved=submit("above",1000001);var reservation=f.reserve(approved);
        var changed=(ObjectNode)f.graph.codec.value(f.consumption(reservation));changed.put("argumentsDigest","b".repeat(64));
        assertThrows(Failure.class,()->f.operations.consume(f.gateway.tenant(),"device",changed.toString()));
        var executing=f.consume(reservation);assertEquals(EnterpriseInvocationState.EXECUTING,executing.state());
        assertThrows(Failure.class,()->f.consume(reservation));
        var report=new EnterpriseEffectReport(executing.id(),executing.revision(),EnterpriseInvocationState.OUTCOME_UNKNOWN,java.util.List.of(),null);
        f.operations.report(f.gateway.tenant(),"device",f.graph.codec.json(report));
        var unknown=submit("above",1000001);assertEquals(EnterpriseInvocationState.OUTCOME_UNKNOWN,unknown.state());
        assertThrows(Failure.class,()->f.reserve(unknown));facts("above",2);
        // A changed rule cannot upgrade the original recorded result or consent.
        var stale=submit("stale-rule",1000001);var staleApproval=f.approval(stale);
        staleApproval=approve(staleApproval,"amount-a");approve(staleApproval,"amount-b");
        var old=f.reserve(submit("stale-rule",1000001));
        policy("amount-a",Decision.ASK,2000000);f.saveGraph();
        assertThrows(Failure.class,()->f.consume(old));
        assertThrows(Failure.class,()->submit("stale-rule",1000001));
        facts("stale-rule",2);
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void grantAmountCeilingsRemainDenialsRatherThanConditionalApproval(boolean postgres) throws Exception {
        setup(postgres);policy("review",Decision.ASK,500000);
        var extractor=(ObjectNode)f.graph.codec.value(f.graph.entries.get(Kind.EXTRACTOR.id("extractor")).document());
        extractor.put("amountPointer","/amount");f.graph.add(Kind.EXTRACTOR,f.graph.codec.model(extractor.toString(),ControlResourceExtractor.class));
        var grant=(ObjectNode)f.graph.codec.value(f.graph.entries.get(Kind.GRANT.id("human")).document());
        ((ObjectNode)grant.path("scope").path("conditions")).put("maxAmountMinorUnits",1000000);
        f.graph.add(Kind.GRANT,f.graph.codec.model(grant.toString(),ControlAccessGrant.class));f.saveGraph();
        assertEquals(EnterpriseInvocationState.PENDING_APPROVAL,submit("within-grant",1000000).state());
        assertThrows(Failure.class,()->submit("above-grant",1000001));
        f.store.transaction(f.gateway.tenant(),false,tx->{assertNull(tx.enterprise().invocation("above-grant"));assertTrue(tx.enterprise().parameterFacts("above-grant").isEmpty());return null;});
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void malformedArgumentsGrantLossAndImmutableFactsFailClosed(boolean postgres) throws Exception {
        setup(postgres);policy("threshold",Decision.ASK,1000000);f.saveGraph();
        for(String value:java.util.List.of("null","\"1000001\"","1000001.0","9007199254740992")) {
            var body=(ObjectNode)f.graph.codec.value(f.graph.codec.json(request("malformed",1000001)));
            ((ObjectNode)body.path("request").path("arguments")).set("amount",(com.fasterxml.jackson.databind.JsonNode)f.graph.codec.value(value));
            assertThrows(Failure.class,()->f.operations.submit(f.gateway,body.toString()));
        }
        var wrong=(ObjectNode)f.graph.codec.value(f.graph.codec.json(request("wrong-currency",1000001)));
        ((ObjectNode)wrong.path("request").path("arguments")).put("currency","USD");
        assertThrows(Failure.class,()->f.operations.submit(f.gateway,wrong.toString()));
        String duplicate=f.graph.codec.json(request("duplicate-key",1000001)).replace("\"amount\":1000001","\"amount\":0,\"amount\":1000001");
        assertThrows(Failure.class,()->f.operations.submit(f.gateway,duplicate));
        f.store.transaction(f.gateway.tenant(),false,tx->{assertNull(tx.enterprise().invocation("malformed"));assertNull(tx.enterprise().invocation("wrong-currency"));return null;});
        var pending=submit("facts",1000001);approve(f.approval(pending),"threshold");
        var approved=submit("facts",1000001);
        var fact=f.store.transaction(f.gateway.tenant(),false,tx->tx.enterprise().parameterFacts("facts").getFirst());
        assertThrows(Failure.class,()->f.store.transaction(f.gateway.tenant(),true,tx->{
            tx.enterprise().saveParameterFact(new EnterpriseStore.ParameterFact("facts","forged","b".repeat(64),fact.rulesDigest(),true,fact.recordedAt()));return null;
        }));
        var other=io.ololabs.toolgate.control.fixtures.Tenants.id("other");
        f.store.transaction(other,false,tx->{assertTrue(tx.enterprise().parameterFacts("facts").isEmpty());return null;});
        assertThrows(Failure.class,()->f.store.transaction(other,true,tx->{tx.enterprise().saveParameterFact(fact);return null;}));
        assertThrows(Failure.class,()->f.store.transaction(f.gateway.tenant(),true,tx->{tx.enterprise().saveParameterFact(fact);return null;}));
        if(postgres)try(var connection=f.keyPolicySource.getConnection()) {
            connection.setAutoCommit(false);
            for(var tenant:java.util.List.of(f.gateway.tenant(),other)) {
                try(var context=connection.prepareStatement("SELECT set_config('app.tenant_id',?,true)")) {
                    context.setString(1,tenant.value());context.execute();
                }
                // Deliberately omit an application tenant predicate: forced RLS must protect the table itself.
                try(var statement=connection.createStatement();var rows=statement.executeQuery("SELECT count(*) FROM control_parameter_facts")) {
                    assertTrue(rows.next());assertEquals(tenant.equals(f.gateway.tenant())?1:0,rows.getInt(1));
                }
            }
            connection.rollback();
        }
        assertThrows(Failure.class,()->f.store.transaction(f.gateway.tenant(),true,tx->{
            tx.enterprise().saveParameterFact(new EnterpriseStore.ParameterFact("facts","rollback",fact.argumentsDigest(),fact.rulesDigest(),false,fact.recordedAt()));
            throw Failure.conflict();
        }));
        for(var sql:java.util.List.of("UPDATE control_parameter_facts SET matched=false WHERE tenant_id=? AND operation_id=?",
                "DELETE FROM control_parameter_facts WHERE tenant_id=? AND operation_id=?")) {
            try(var connection=f.keyPolicySource.getConnection()) {
                connection.setAutoCommit(false);
                if(postgres)try(var context=connection.prepareStatement("SELECT set_config('app.tenant_id',?,true)")) {context.setString(1,f.gateway.tenant().value());context.execute();}
                try(var statement=connection.prepareStatement(sql)) {
                    statement.setString(1,f.gateway.tenant().value());statement.setString(2,"facts");
                    assertThrows(java.sql.SQLException.class,statement::executeUpdate);
                }
                connection.rollback();
            }
        }
        facts("facts",1);
        f.graph.entries.entrySet().removeIf(entry->entry.getKey().kind()==Kind.GRANT);f.saveGraph();
        assertEquals(403,assertThrows(Failure.class,()->f.reserve(approved)).status());
        assertThrows(Failure.class,()->submit("no-grant",1000001));
    }
}
