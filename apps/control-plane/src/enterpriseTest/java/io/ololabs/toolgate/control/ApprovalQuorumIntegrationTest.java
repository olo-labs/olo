// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.ololabs.toolgate.control.adapter.PostgresStore;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.contracts.v2.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

/** Control API/SQL and signed send-gate fixture with an observed local effect; no broker/native-containment qualification. */
final class ApprovalQuorumIntegrationTest {
    static final String ISSUER="https://review-identity.example.test";
    @TempDir Path temp;
    EffectConsentLifecycleTest f;EnterpriseOperationTest rig;private boolean stepUp;
    @BeforeAll static void keys() throws Exception {EnterpriseOperationTest.signingKey();}
    private void setup(boolean postgres,boolean protectedReview) throws Exception {
        setup(postgres,protectedReview,false);
    }
    void setup(boolean postgres,boolean protectedReview,boolean singleTenant) throws Exception {
        f=new EffectConsentLifecycleTest();f.temp=temp;stepUp=protectedReview;
        if(postgres){
            String base=System.getenv("CONTROL_TEST_URL"),password=System.getenv("CONTROL_TEST_PASSWORD");assertNotNull(base,"PostgreSQL qualification requires CONTROL_TEST_URL");
            String name="quorum_"+UUID.randomUUID().toString().replace("-","");
            try(var c=java.sql.DriverManager.getConnection(base,"control_migrator",password);var s=c.createStatement()){s.execute("CREATE DATABASE "+name);}
            String url=base.replace("/control?","/"+name+"?");
            org.flywaydb.core.Flyway.configure().dataSource(url,"control_migrator",password).load().migrate();
            var source=new org.postgresql.ds.PGSimpleDataSource();source.setURL(url);source.setUser("control_app");source.setPassword(password);
            try(var probe=source.getConnection()){
                if(singleTenant)io.ololabs.toolgate.control.fixtures.Tenants.provision(probe,"enterprise");
                else io.ololabs.toolgate.control.fixtures.Tenants.provision(probe);
            }
            f.fixtureDatabase=source;
        }
        f.setup();rig=f.rig;f.ask();
        rig.graph.add(Kind.USER,new ControlUser("charlie","Charlie",true,1L,null,null,null));
        var team=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.TEAM.id("team-b")).document());
        team.withArray("userIds").add("charlie");rig.graph.add(Kind.TEAM,rig.graph.codec.model(team.toString(),ControlTeam.class));
        for(var user:List.of("admin","charlie")){
            var identity=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.IDENTITY_BINDING.id("identity-alice")).document());
            identity.put("id","review-"+user).put("userId",user).put("issuer",ISSUER).put("subject",user+"-subject");
            rig.graph.add(Kind.IDENTITY_BINDING,rig.graph.codec.model(identity.toString(),ControlIdentityBinding.class));
        }
        var policy=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.POLICY.id("ask")).document());
        var requirements=policy.putObject("approvalRequirements").put("quorum",2);
        if(stepUp){
            var profile=requirements.putObject("stepUp").put("id","payment-mfa").put("issuer",ISSUER).put("audience","toolgate-control")
                .put("maxAgeSeconds",300).put("challengeTtlSeconds",120);
            profile.putArray("acrValues").add("urn:example:mfa");profile.putArray("amrValues").add("mfa");
        }
        rig.graph.add(Kind.POLICY,rig.graph.codec.model(policy.toString(),ControlPolicy.class));rig.saveGraph();
    }
    private DirectoryService.Actor actor(String user){return new DirectoryService.Actor(rig.gateway.tenant(),DirectoryService.digest(ISSUER+"\n"+user+"-subject"),true,false,user);}
    private ReviewAuthentication evidence(String user,EnterpriseApprovalChallenge challenge){
        return new ReviewAuthentication(ISSUER,Set.of("toolgate-control"),DirectoryService.digest(ISSUER+"\n"+user+"-subject\n"+"sid-"+user),
            1L,rig.clock.millis()+300000,challenge==null?null:rig.clock.millis()/1000*1000,
            challenge==null?null:"urn:example:mfa",challenge==null?List.of():List.of("pwd","mfa"),challenge==null?null:challenge.nonce());
    }
    EnterpriseApproval approval(String id){return rig.approval(f.invocation(id));}
    private EnterpriseApprovalChallenge challenge(String id,String user,boolean exact){
        return challenge(id,user,exact,"ask");
    }
    private EnterpriseApprovalChallenge challenge(String id,String user,boolean exact,String obligation){
        String target;long revision;
        if(exact){target=id;revision=f.view(id).revision();}else{var a=approval(id);target=a.id();revision=a.revision();}
        return rig.graph.codec.model(rig.operations.reviewChallenge(actor(user),evidence(user,null),target,
            rig.graph.codec.json(new EnterpriseApprovalChallengeRequest(revision,obligation)),exact).body(),EnterpriseApprovalChallenge.class);
    }
    private EnterpriseApproval operationVote(String id,String user){
        return operationVote(id,user,"ask");
    }
    private EnterpriseApproval operationVote(String id,String user,String obligation){
        var a=approval(id);var challenge=stepUp?challenge(id,user,false,obligation):null;
        return rig.graph.codec.model(rig.operations.decideAuthenticated(actor(user),challenge==null?null:evidence(user,challenge),a.id(),
            rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),obligation,EnterpriseReviewDecision.APPROVE,challenge==null?null:challenge.id())),
            "op-"+id+"-"+user+"-"+obligation+"-"+a.revision()).body(),EnterpriseApproval.class);
    }
    private EffectConsentView consentVote(String id,String user){
        return consentVote(id,user,"ask");
    }
    private EffectConsentView consentVote(String id,String user,String obligation){
        var view=f.view(id);var challenge=stepUp?challenge(id,user,true,obligation):null;
        return rig.graph.codec.model(rig.operations.decideEffectConsentAuthenticated(actor(user),challenge==null?null:evidence(user,challenge),id,
            rig.graph.codec.json(new EffectConsentApprovalRequest(view.previewDigest(),view.revision(),obligation,challenge==null?null:challenge.id())),false).body(),EffectConsentView.class);
    }
    private void restart(){
        rig.store=new PostgresStore(rig.keyPolicySource,rig.graph.codec);
        rig.operations=new EnterpriseOperations(rig.store,rig.graph.codec,rig.signer,rig.clock,"control","toolgate-client",60000,100);
        f.fixture.grants=new EffectGrants(rig.store,rig.graph.codec,rig.operations);
    }
    private void complete(String id){operationVote(id,"admin");operationVote(id,"charlie");consentVote(id,"admin");consentVote(id,"charlie");}
    @ParameterizedTest @ValueSource(booleans={false,true})
    void distinctQuorumsKeepOperationAndExactConsentIndependentAcrossRestart(boolean postgres) throws Exception {
        setup(postgres,false);var pending=f.submit("quorum");Path target=temp.resolve("target.txt");Files.writeString(target,"");
        assertEquals(2L,approval(pending.id()).requirements().getFirst().quorum());
        assertEquals(EnterpriseApprovalState.PENDING,operationVote(pending.id(),"admin").state());
        assertEquals(409,assertThrows(Failure.class,()->operationVote(pending.id(),"admin")).status());
        assertEquals(1,approval(pending.id()).reviews().size());
        assertEquals(EnterpriseApprovalState.APPROVED,operationVote(pending.id(),"charlie").state());
        assertEquals(EffectConsentState.PENDING,f.view(pending.id()).state());assertThrows(Failure.class,()->rig.reserve(f.invocation(pending.id())));
        assertEquals(EffectConsentState.PENDING,consentVote(pending.id(),"admin").state());
        assertEquals(409,assertThrows(Failure.class,()->consentVote(pending.id(),"admin")).status());
        assertEquals(1,f.view(pending.id()).reviews().size());assertEquals("",Files.readString(target));
        assertEquals(EffectConsentState.APPROVED,consentVote(pending.id(),"charlie").state());
        restart();assertEquals(2,f.view(pending.id()).reviews().size());
        var running=rig.consume(rig.reserve(f.invocation(pending.id())));var grant=f.grant(running);
        assertEquals(200,f.fixture.send(grant,"handler").status());Files.writeString(target,"applied");
        assertThrows(Failure.class,()->{f.fixture.send(grant,"handler");Files.writeString(target,"duplicate");});
        assertEquals("applied",Files.readString(target));
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void stepUpRejectsUntrustedClaimsAndCannotReuseAnOperationProofForConsent(boolean postgres) throws Exception {
        setup(postgres,true);var pending=f.submit("mfa");Path target=temp.resolve("refused-target.txt");Files.writeString(target,"");
        var a=approval(pending.id());var c=challenge(pending.id(),"admin",false);
        String decision=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,c.id()));
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decide(actor("admin"),a.id(),decision,"no-evidence")).status());
        var valid=evidence("admin",c);
        for(var invalid:List.of(
            new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),1,valid.expiresAt(),valid.authenticatedAt(),valid.acr(),valid.amr(),"wrong"),
            new ReviewAuthentication(valid.issuer(),valid.audiences(),"b".repeat(64),1,valid.expiresAt(),valid.authenticatedAt(),valid.acr(),valid.amr(),c.nonce()),
            new ReviewAuthentication(valid.issuer(),Set.of("foreign"),valid.sessionDigest(),1,valid.expiresAt(),valid.authenticatedAt(),valid.acr(),valid.amr(),c.nonce()),
            new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),1,valid.expiresAt(),rig.clock.millis()-301000,valid.acr(),valid.amr(),c.nonce()),
            new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),1,valid.expiresAt(),valid.authenticatedAt(),"weak",List.of("pwd"),c.nonce())))
            assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),invalid,a.id(),decision,"invalid-"+UUID.randomUUID())).status());
        var forged=(ObjectNode)rig.graph.codec.value(decision);forged.put("mfa",true);
        assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),valid,a.id(),forged.toString(),"forged-json"));
        rig.store.transaction(rig.gateway.tenant(),false,tx->{assertNull(tx.enterprise().reviewChallenge(c.id()).consumedAt());return null;});
        assertThrows(Failure.class,()->rig.reserve(f.invocation(pending.id())));assertEquals(0,approval(pending.id()).reviews().size());
        rig.operations.decideAuthenticated(actor("admin"),valid,a.id(),decision,"valid-mfa");
        assertEquals(1,approval(pending.id()).reviews().size());operationVote(pending.id(),"charlie");
        var view=f.view(pending.id());String exact=rig.graph.codec.json(new EffectConsentApprovalRequest(view.previewDigest(),view.revision(),"ask",c.id()));
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideEffectConsentAuthenticated(actor("admin"),valid,pending.id(),exact,false)).status());
        assertEquals(EffectConsentState.PENDING,f.view(pending.id()).state());assertTrue(f.view(pending.id()).reviews().isEmpty());
        consentVote(pending.id(),"admin");consentVote(pending.id(),"charlie");restart();
        assertEquals(EnterpriseInvocationState.QUEUED,f.invocation(pending.id()).state());
        var running=rig.consume(rig.reserve(f.invocation(pending.id())));var grant=f.grant(running);
        var approved=f.view(pending.id());
        rig.operations.decideEffectConsent(actor("admin"),pending.id(),rig.graph.codec.json(new EffectConsentApprovalRequest(approved.previewDigest(),approved.revision(),"ask",null)),true);
        assertEquals(EnterpriseInvocationState.OUTCOME_UNKNOWN,rig.store.transaction(rig.gateway.tenant(),false,tx->tx.enterprise().invocation(pending.id())).state());
        assertThrows(Failure.class,()->{f.fixture.send(grant,"handler");Files.writeString(target,"forbidden");});
        assertEquals("",Files.readString(target));assertEquals(EnterpriseInvocationState.OUTCOME_UNKNOWN,f.submit(pending.id()).state());
        assertEquals(pending.id(),rig.store.transaction(rig.gateway.tenant(),false,tx->tx.enterprise().invocation(pending.id())).id());
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void authenticationExpiryBoundsDispatchWithoutAutomaticResend(boolean postgres) throws Exception {
        setup(postgres,true);
        var policy=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.POLICY.id("ask")).document());
        ((ObjectNode)policy.path("approvalRequirements").path("stepUp")).put("maxAgeSeconds",1);
        rig.graph.add(Kind.POLICY,rig.graph.codec.model(policy.toString(),ControlPolicy.class));rig.saveGraph();
        var i=f.submit("short-mfa");complete(i.id());
        assertTrue(f.invocation(i.id()).expiresAtUnixMs()<=rig.clock.millis()+1000);
        var running=rig.consume(rig.reserve(f.invocation(i.id())));var grant=f.grant(running);
        Path target=temp.resolve("expired-target.txt");Files.writeString(target,"");
        rig.advanceKeyClock(1001);f.fixture.grants=new EffectGrants(rig.store,rig.graph.codec,rig.operations);
        assertThrows(Failure.class,()->{f.fixture.send(grant,"handler");Files.writeString(target,"expired");});
        assertEquals("",Files.readString(target));
        assertNotEquals(EnterpriseInvocationState.QUEUED,rig.store.transaction(rig.gateway.tenant(),false,tx->tx.enterprise().invocation(i.id())).state());
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void concurrentVotesCommitOneRevisionAndPrivateProofsStayTenantBound(boolean postgres) throws Exception {
        setup(postgres,true);var i=f.submit("race");operationVote(i.id(),"admin");operationVote(i.id(),"charlie");
        var view=f.view(i.id());var first=challenge(i.id(),"admin",true);var second=challenge(i.id(),"charlie",true);
        var pool=Executors.newFixedThreadPool(2);var users=List.of("admin","charlie");var challenges=List.of(first,second);
        var winners=new ArrayList<String>();
        try{
            var jobs=new ArrayList<Callable<String>>();for(int n=0;n<2;n++){String user=users.get(n);var challenge=challenges.get(n);jobs.add(()->{
                try{rig.operations.decideEffectConsentAuthenticated(actor(user),evidence(user,challenge),i.id(),rig.graph.codec.json(new EffectConsentApprovalRequest(view.previewDigest(),view.revision(),"ask",challenge.id())),false);return user;}
                catch(Failure conflict){assertEquals(409,conflict.status());return null;}
            });}
            for(var result:pool.invokeAll(jobs))if(result.get()!=null)winners.add(result.get());
        }finally{pool.shutdownNow();}
        assertEquals(1,winners.size());assertEquals(1,f.view(i.id()).reviews().size());
        String loser=users.stream().filter(user->!winners.contains(user)).findFirst().orElseThrow();consentVote(i.id(),loser);
        assertEquals(EffectConsentState.APPROVED,f.view(i.id()).state());
        if(postgres) verifyTenantFences();
        var other=io.ololabs.toolgate.control.fixtures.Tenants.id("other");
        rig.store.transaction(other,false,tx->{assertNull(tx.enterprise().reviewChallenge(first.id()));assertNull(tx.enterprise().reviewProof("CONSENT",view.preview().consentId(),"ask","admin"));return null;});
        for(var sql:List.of("UPDATE control_review_proofs SET expires_at=expires_at+1 WHERE tenant_id=?",
                "DELETE FROM control_review_proofs WHERE tenant_id=?","UPDATE control_review_challenges SET nonce_digest='forged' WHERE tenant_id=?")){
            try(var connection=rig.keyPolicySource.getConnection()){
                connection.setAutoCommit(false);
                if(postgres)try(var context=connection.prepareStatement("SELECT set_config('app.tenant_id',?,true)")){context.setString(1,rig.gateway.tenant().value());context.execute();}
                try(var statement=connection.prepareStatement(sql)){statement.setString(1,rig.gateway.tenant().value());assertThrows(java.sql.SQLException.class,statement::executeUpdate);}connection.rollback();
            }
        }
        var running=rig.consume(rig.reserve(f.invocation(i.id())));var grant=f.grant(running);
        var user=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.USER.id("charlie")).document());user.put("enabled",false);
        rig.graph.add(Kind.USER,rig.graph.codec.model(user.toString(),ControlUser.class));rig.saveGraph();
        assertThrows(Failure.class,()->f.fixture.send(grant,"handler"));
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void protectedVotesCannotCrossObligationsEvenWithIdenticalProfiles(boolean postgres) throws Exception {
        setup(postgres,true);
        var policy=(ObjectNode)rig.graph.codec.value(rig.graph.entries.get(Kind.POLICY.id("ask")).document());
        policy.put("id","second").put("name","Second review");
        rig.graph.add(Kind.POLICY,rig.graph.codec.model(policy.toString(),ControlPolicy.class));
        rig.saveGraph();
        var pending=f.submit("two-obligations");
        var approval=approval(pending.id());
        assertEquals(List.of("ask","second"),approval.obligationIds());
        var first=challenge(pending.id(),"admin",false);
        var cross=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(approval.revision(),"second",
            EnterpriseReviewDecision.APPROVE,first.id()));
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),
            evidence("admin",first),approval.id(),cross,"wrong-obligation")).status());
        operationVote(pending.id(),"admin");
        assertEquals(EnterpriseApprovalState.PENDING,operationVote(pending.id(),"charlie").state());
        consentVote(pending.id(),"admin");
        assertEquals(EffectConsentState.PENDING,consentVote(pending.id(),"charlie").state());
        assertThrows(Failure.class,()->rig.reserve(f.invocation(pending.id())));
        assertEquals(EnterpriseApprovalState.PENDING,operationVote(pending.id(),"admin","second").state());
        assertEquals(EnterpriseApprovalState.APPROVED,operationVote(pending.id(),"charlie","second").state());
        assertThrows(Failure.class,()->rig.reserve(f.invocation(pending.id())));
        assertEquals(EffectConsentState.PENDING,consentVote(pending.id(),"admin","second").state());
        assertEquals(EffectConsentState.APPROVED,consentVote(pending.id(),"charlie","second").state());
        restart();
        assertEquals(4,f.view(pending.id()).reviews().size());
        assertEquals(EnterpriseInvocationState.QUEUED,f.invocation(pending.id()).state());
    }

    private void verifyTenantFences() throws Exception {
        var other=io.ololabs.toolgate.control.fixtures.Tenants.id("other");
        for(var tenant:List.of(other.value(),rig.gateway.tenant().value())){
            try(var connection=rig.keyPolicySource.getConnection()){
                connection.setAutoCommit(false);
                try(var context=connection.prepareStatement("SELECT set_config('app.tenant_id',?,true)")){
                    context.setString(1,tenant);
                    context.execute();
                }
                for(var table:List.of("control_review_challenges","control_review_proofs")){
                    try(var sql=connection.createStatement();var rows=sql.executeQuery("SELECT count(*) FROM "+table)){
                        assertTrue(rows.next());
                        assertEquals(tenant.equals(other.value())?0:table.endsWith("proofs")?4:5,rows.getInt(1));
                    }
                }
                connection.rollback();
            }
        }
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void staleAndForgedChallengesCannotLeavePartialProofs(boolean postgres) throws Exception {
        setup(postgres,true);
        var i=f.submit("stale");
        var a=approval(i.id());
        var stale=challenge(i.id(),"charlie",false);
        var decision=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,stale.id()));
        var other=f.submit("other-target");
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("charlie"),evidence("charlie",stale),
            approval(other.id()).id(),decision,"cross-target")).status());
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),evidence("admin",stale),
            a.id(),decision,"cross-reviewer")).status());
        operationVote(i.id(),"admin");
        assertEquals(409,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("charlie"),evidence("charlie",stale),
            a.id(),decision,"stale-revision")).status());
        var current=challenge(i.id(),"charlie",false);
        var tenant=rig.gateway.tenant();
        assertThrows(Failure.class,()->rig.store.transaction(tenant,true,tx->{
            var store=tx.enterprise();
            var row=store.reviewChallenge(current.id());
            store.consumeReviewChallenge(current.id(),rig.clock.millis());
            store.saveReviewProof(new EnterpriseStore.ReviewProof(row.kind(),row.targetId(),row.operationId(),row.targetDigest(),
                row.obligationId(),row.reviewer(),row.profileDigest(),row.id(),rig.clock.millis(),row.expiresAt()));
            throw Failure.conflict();
        }));
        restart();
        rig.store.transaction(tenant,false,tx->{
            assertNull(tx.enterprise().reviewChallenge(stale.id()).consumedAt());
            assertNull(tx.enterprise().reviewChallenge(current.id()).consumedAt());
            assertNull(tx.enterprise().reviewProof("OPERATION",a.id(),"ask","charlie"));
            return null;
        });
        for(var sql:List.of(
            "INSERT INTO control_review_proofs SELECT tenant_id,target_kind,target_id,operation_id,target_digest,obligation_id,reviewer,profile_digest,challenge_id,issued_at,expires_at FROM control_review_challenges WHERE challenge_id=?",
            "INSERT INTO control_review_challenges SELECT tenant_id,'forged',operation_id,target_kind,target_id,target_digest,target_revision,'other-obligation',profile_digest,reviewer,principal_digest,issuer,audience,session_digest,session_epoch,authorization_epoch,issued_at,expires_at,nonce_digest,NULL FROM control_review_challenges WHERE challenge_id=?",
            "UPDATE control_review_challenges SET consumed_at=issued_at WHERE challenge_id=?")){
            try(var connection=rig.keyPolicySource.getConnection()){
                connection.setAutoCommit(false);
                if(postgres)try(var context=connection.prepareStatement("SELECT set_config('app.tenant_id',?,true)")){
                    context.setString(1,tenant.value());context.execute();
                }
                try(var statement=connection.prepareStatement(sql)){
                    statement.setString(1,sql.startsWith("UPDATE")?rig.store.transaction(tenant,false,tx->
                        tx.enterprise().reviewProof("OPERATION",a.id(),"ask","admin").challengeId()):current.id());
                    assertThrows(java.sql.SQLException.class,statement::executeUpdate);
                }
                connection.rollback();
            }
        }
        assertEquals(1,approval(i.id()).reviews().size());
        assertThrows(Failure.class,()->rig.reserve(f.invocation(i.id())));
        assertEquals(EnterpriseApprovalState.APPROVED,operationVote(i.id(),"charlie").state());
        assertEquals(EffectConsentState.PENDING,f.view(i.id()).state());
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void separateReplicasAndRestartCannotSpendOneSlotTwice(boolean postgres) throws Exception {
        setup(postgres,true);
        var i=f.submit("one-slot");
        complete(i.id());
        var queued=f.invocation(i.id());
        var replica=new PostgresStore(rig.keyPolicySource,rig.graph.codec);
        var operations=new EnterpriseOperations(replica,rig.graph.codec,rig.signer,rig.clock,"control","toolgate-client",60000,100);
        var contenders=List.of(rig.operations,operations);
        var pool=Executors.newFixedThreadPool(2);
        try{
            var reservations=new ArrayList<Callable<EnterpriseReservation>>();
            for(var service:contenders)reservations.add(()->{
                try{
                    var request=rig.graph.codec.json(new EnterpriseReservationRequest(i.id(),queued.revision()));
                    return rig.graph.codec.model(service.reserve(rig.gateway,request).body(),EnterpriseReservation.class);
                }catch(Failure rejected){assertEquals(409,rejected.status());return null;}
            });
            var winners=new ArrayList<EnterpriseReservation>();
            for(var result:pool.invokeAll(reservations))if(result.get()!=null)winners.add(result.get());
            assertEquals(1,winners.size());
            restart();
            var running=rig.consume(winners.getFirst());
            assertThrows(Failure.class,()->operations.consume(rig.gateway.tenant(),"device",rig.consumption(winners.getFirst())));
            var original=f.request(running);
            var jobs=new ArrayList<Callable<EffectGrant>>();
            for(var service:contenders){
                var grants=new EffectGrants(service==operations?replica:rig.store,rig.graph.codec,service);
                var body=(ObjectNode)rig.graph.codec.value(rig.graph.codec.json(original));
                body.put("effectKey","charge-"+jobs.size());
                jobs.add(()->{
                    try{return rig.graph.codec.model(grants.issue(rig.gateway.tenant(),tx->"device","a".repeat(64),body.toString()).body(),EffectGrant.class);}
                    catch(Failure denied){assertEquals(ControlErrorDetailCode.EFFECT_CONSENT_EXHAUSTED,denied.detail());return null;}
                });
            }
            var issued=new ArrayList<EffectGrant>();
            for(var result:pool.invokeAll(jobs))if(result.get()!=null)issued.add(result.get());
            assertEquals(1,issued.size());
            restart();
            assertEquals(200,f.fixture.send(issued.getFirst(),"handler").status());
            assertThrows(Failure.class,()->f.fixture.send(issued.getFirst(),"handler"));
            assertThrows(Failure.class,()->f.grant(running));
        }finally{pool.shutdownNow();}
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void superAdminCannotSkipStepUpQuorumConsentOrRequesterGrant(boolean postgres) throws Exception {
        setup(postgres,true);
        rig.graph.add(Kind.ROLE,new ControlRole("super-role","Super Admin",true,1L,UserRole.SUPER_ADMIN,EnterpriseRoleType.MANAGEMENT,List.of()));
        rig.graph.add(Kind.TEAM,new ControlTeam("super-team","Owners",true,1L,List.of("admin"),List.of("super-role"),null));
        rig.saveGraph();
        var i=f.submit("super-review");
        var a=approval(i.id());
        var body=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,null));
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decide(actor("admin"),a.id(),body,"super-no-proof")).status());
        assertEquals(EnterpriseApprovalState.PENDING,operationVote(i.id(),"admin").state());
        assertEquals(409,assertThrows(Failure.class,()->challenge(i.id(),"admin",false)).status());
        operationVote(i.id(),"charlie");
        assertThrows(Failure.class,()->rig.reserve(f.invocation(i.id())));
        consentVote(i.id(),"admin");
        assertThrows(Failure.class,()->rig.reserve(f.invocation(i.id())));
        consentVote(i.id(),"charlie");
        var queued=f.invocation(i.id());
        rig.graph.remove(Kind.GRANT,"human");
        rig.saveGraph();
        assertThrows(Failure.class,()->rig.reserve(queued));
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void changesInvalidateApprovalAndConsentBeforeEffects(boolean postgres) throws Exception {
        setup(postgres,true);
        var i=f.submit("changed-authority");
        complete(i.id());
        var queued=f.invocation(i.id());
        var profile=f.fixture.profile.deepCopy();
        ((ObjectNode)profile.at("/destinations/0")).put("host","changed.example.test");
        var digest=Canonical.digest(profile);
        rig.store.transaction(rig.gateway.tenant(),true,tx->{
            tx.packages().saveDocument(digest,profile.toString());
            tx.packages().saveDeployment("acme.test",EffectGrantTest.JSON.createObjectNode()
                .put("packageDigest",f.fixture.packageDigest).put("serviceProfileDigest",digest).toString());
            return null;
        });
        assertEquals(EffectConsentState.INVALIDATED,f.view(i.id()).state());
        assertThrows(Failure.class,()->rig.reserve(queued));
        rig.store.transaction(rig.gateway.tenant(),true,tx->{
            tx.packages().saveDeployment("acme.test",EffectGrantTest.JSON.createObjectNode()
                .put("packageDigest",f.fixture.packageDigest).put("serviceProfileDigest",Canonical.digest(f.fixture.profile)).toString());
            return null;
        });
        var running=rig.consume(rig.reserve(queued));
        var grant=f.grant(running);
        assertTrue(new IdentityIntake(rig.store,rig.graph.codec).revokeSessions(rig.gateway.tenant(),ISSUER,"charlie-subject",
            rig.clock.millis(),"test-admin"));
        restart();
        assertThrows(Failure.class,()->f.fixture.send(grant,"handler"));
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void revocationRacingConsumptionKeepsTheOriginalInvocation(boolean postgres) throws Exception {
        setup(postgres,true);
        var i=f.submit("revoke-race");
        complete(i.id());
        var reserved=rig.reserve(f.invocation(i.id()));
        var view=f.view(i.id());
        var revoke=rig.graph.codec.json(new EffectConsentApprovalRequest(view.previewDigest(),view.revision(),"ask",null));
        var replica=new EnterpriseOperations(new PostgresStore(rig.keyPolicySource,rig.graph.codec),rig.graph.codec,rig.signer,
            rig.clock,"control","toolgate-client",60000,100);
        var pool=Executors.newFixedThreadPool(2);
        try{
            var consume=pool.submit(()->{
                try{return rig.consume(reserved);}
                catch(Failure denied){return null;}
            });
            var cancelled=pool.submit(()->replica.decideEffectConsent(actor("admin"),i.id(),revoke,true));
            assertEquals(200,cancelled.get().status());
            var running=consume.get();
            restart();
            var original=rig.store.transaction(rig.gateway.tenant(),false,tx->tx.enterprise().invocation(i.id()));
            assertEquals(running==null?EnterpriseInvocationState.CANCELLED:EnterpriseInvocationState.OUTCOME_UNKNOWN,original.state());
            assertEquals(i.id(),original.id());
            assertEquals(original.state(),f.submit(i.id()).state());
            assertThrows(Failure.class,()->rig.consume(reserved));
            if(running!=null)assertThrows(Failure.class,()->f.grant(running));
        }finally{pool.shutdownNow();}
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void expiredChallengesAndMissingProofsFailClosed(boolean postgres) throws Exception {
        setup(postgres,true);
        var i=f.submit("lost-proof");
        var a=approval(i.id());
        var issued=challenge(i.id(),"admin",false);
        var body=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,issued.id()));
        var valid=evidence("admin",issued);
        var expired=new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),valid.sessionEpoch(),
            rig.clock.millis(),valid.authenticatedAt(),valid.acr(),valid.amr(),valid.nonce());
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),expired,a.id(),body,"expired")).status());
        var wrong=new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),valid.sessionEpoch(),
            valid.expiresAt(),valid.authenticatedAt()+1000,valid.acr(),valid.amr(),valid.nonce());
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),wrong,a.id(),body,"future")).status());
        rig.store.transaction(rig.gateway.tenant(),true,tx->{
            tx.enterprise().consumeReviewChallenge(issued.id(),rig.clock.millis());
            return null;
        });
        restart();
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),valid,a.id(),body,"missing")).status());
        assertTrue(approval(i.id()).reviews().isEmpty());
        assertThrows(Failure.class,()->rig.reserve(f.invocation(i.id())));
        var shortToken=new ReviewAuthentication(valid.issuer(),valid.audiences(),valid.sessionDigest(),1,
            rig.clock.millis()+1000,null,null,List.of(),null);
        var next=rig.graph.codec.model(rig.operations.reviewChallenge(actor("admin"),shortToken,a.id(),
            rig.graph.codec.json(new EnterpriseApprovalChallengeRequest(a.revision(),"ask")),false).body(),EnterpriseApprovalChallenge.class);
        assertEquals(shortToken.expiresAt(),next.expiresAtUnixMs());
        rig.advanceKeyClock(1000);
        var stale=rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,next.id()));
        assertEquals(403,assertThrows(Failure.class,()->rig.operations.decideAuthenticated(actor("admin"),evidence("admin",next),a.id(),stale,"expired-challenge")).status());
        rig.store.transaction(rig.gateway.tenant(),false,tx->{
            assertNull(tx.enterprise().reviewChallenge(next.id()).consumedAt());
            assertNull(tx.enterprise().reviewProof("OPERATION",a.id(),"ask","admin"));
            return null;
        });
    }
}
