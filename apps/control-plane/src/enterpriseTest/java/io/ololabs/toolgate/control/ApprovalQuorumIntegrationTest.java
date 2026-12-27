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
    private static final String ISSUER="https://review-identity.example.test";
    @TempDir Path temp;
    private EffectConsentLifecycleTest f;private EnterpriseOperationTest rig;private boolean stepUp;
    @BeforeAll static void keys() throws Exception {EnterpriseOperationTest.signingKey();}
    private void setup(boolean postgres,boolean protectedReview) throws Exception {
        f=new EffectConsentLifecycleTest();f.temp=temp;stepUp=protectedReview;
        if(postgres){
            String base=System.getenv("CONTROL_TEST_URL"),password=System.getenv("CONTROL_TEST_PASSWORD");assertNotNull(base,"PostgreSQL qualification requires CONTROL_TEST_URL");
            String name="quorum_"+UUID.randomUUID().toString().replace("-","");
            try(var c=java.sql.DriverManager.getConnection(base,"control_migrator",password);var s=c.createStatement()){s.execute("CREATE DATABASE "+name);}
            String url=base.replace("/control?","/"+name+"?");
            org.flywaydb.core.Flyway.configure().dataSource(url,"control_migrator",password).load().migrate();
            var source=new org.postgresql.ds.PGSimpleDataSource();source.setURL(url);source.setUser("control_app");source.setPassword(password);f.fixtureDatabase=source;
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
    private EnterpriseApproval approval(String id){return rig.approval(f.invocation(id));}
    private EnterpriseApprovalChallenge challenge(String id,String user,boolean exact){
        String target;long revision;
        if(exact){target=id;revision=f.view(id).revision();}else{var a=approval(id);target=a.id();revision=a.revision();}
        return rig.graph.codec.model(rig.operations.reviewChallenge(actor(user),evidence(user,null),target,
            rig.graph.codec.json(new EnterpriseApprovalChallengeRequest(revision,"ask")),exact).body(),EnterpriseApprovalChallenge.class);
    }
    private EnterpriseApproval operationVote(String id,String user){
        var a=approval(id);var challenge=stepUp?challenge(id,user,false):null;
        return rig.graph.codec.model(rig.operations.decideAuthenticated(actor(user),challenge==null?null:evidence(user,challenge),a.id(),
            rig.graph.codec.json(new EnterpriseApprovalDecisionRequest(a.revision(),"ask",EnterpriseReviewDecision.APPROVE,challenge==null?null:challenge.id())),
            "op-"+id+"-"+user+"-"+a.revision()).body(),EnterpriseApproval.class);
    }
    private EffectConsentView consentVote(String id,String user){
        var view=f.view(id);var challenge=stepUp?challenge(id,user,true):null;
        return rig.graph.codec.model(rig.operations.decideEffectConsentAuthenticated(actor(user),challenge==null?null:evidence(user,challenge),id,
            rig.graph.codec.json(new EffectConsentApprovalRequest(view.previewDigest(),view.revision(),"ask",challenge==null?null:challenge.id())),false).body(),EffectConsentView.class);
    }
    private void restart(){
        rig.store=new PostgresStore(io.ololabs.toolgate.control.fixtures.Tenants.database(rig.keyPolicySource),rig.graph.codec);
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
}
