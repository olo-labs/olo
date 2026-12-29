// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import java.security.SecureRandom;
import java.util.*;

/** Reviewed requirements and private verified-IdP evidence; neither supplies a missing grant or exact consent. */
final class ApprovalSecurity {
    private static final SecureRandom RANDOM=new SecureRandom();
    private ApprovalSecurity() {}
    static List<EnterpriseApprovalRequirement> requirements(Store.Session tx,Codec codec,List<String> obligations) {
        var result=new ArrayList<EnterpriseApprovalRequirement>();
        for(var id:obligations) {
            var entry=tx.load().entries().get(Kind.POLICY.id(id));
            if(entry==null||!entry.enabled())throw ManagementAccess.denied();
            var policy=codec.model(entry.document(),ControlPolicy.class);
            if(policy.decision()!=Decision.ASK)throw ManagementAccess.denied();
            var configured=policy.approvalRequirements();
            result.add(new EnterpriseApprovalRequirement(id,EnterpriseApprovalRequirementSource.POLICY,
                configured==null?1L:configured.quorum(),configured==null?null:configured.stepUp()));
        }
        return List.copyOf(result);
    }
    static List<EnterpriseApprovalRequirement> exactRequirements(List<EnterpriseApprovalRequirement> policy) {
        return policy.isEmpty()?List.of(new EnterpriseApprovalRequirement("exact-consent",EnterpriseApprovalRequirementSource.MANDATORY,1L,null)):policy;
    }
    static EnterpriseApprovalRequirement requirement(List<EnterpriseApprovalRequirement> requirements,String id) {
        return requirements.stream().filter(r->r.obligationId().equals(id)).findFirst().orElseThrow(ManagementAccess::denied);
    }
    static void currentRequirements(Store.Session tx,Codec codec,EnterpriseApproval approval,List<String> obligations) {
        if(!approval.obligationIds().equals(obligations)||!approval.requirements().equals(requirements(tx,codec,obligations)))throw ManagementAccess.denied();
    }
    static boolean quorum(List<EnterpriseApprovalRequirement> requirements,List<EnterpriseApprovalReview> reviews) {
        if(requirements.isEmpty())throw Failure.unavailable();
        return requirements.stream().allMatch(required->reviews.stream().filter(review->review.obligationId().equals(required.obligationId())
            &&review.decision()==EnterpriseReviewDecision.APPROVE).map(EnterpriseApprovalReview::reviewerUserId).distinct().count()>=required.quorum());
    }
    static String profileDigest(Codec codec,EnterpriseApprovalRequirement requirement) {
        if(requirement.stepUp()==null)throw Failure.validation();
        return DirectoryService.digest(codec.json(requirement.stepUp()));
    }
    private static void identity(Store.Session tx,Codec codec,String user,String principal,String issuer,long epoch) {
        boolean current=tx.load().entries().values().stream().filter(e->e.enabled()&&e.id().kind()==Kind.IDENTITY_BINDING)
            .map(e->codec.model(e.document(),ControlIdentityBinding.class)).anyMatch(binding->binding.userId().equals(user)
                &&binding.issuer().equals(issuer)&&DirectoryService.digest(binding.issuer()+"\n"+binding.subject()).equals(principal)
                &&binding.sessionEpoch()==epoch);
        if(!current)throw ManagementAccess.denied();
    }
    private static void authenticated(Store.Session tx,Codec codec,DirectoryService.Actor actor,ReviewAuthentication auth,
            ControlStepUpProfile profile,long now) {
        if(auth==null||auth.sessionDigest()==null||!auth.sessionDigest().matches("[a-f0-9]{64}")||auth.sessionEpoch()<1
                ||auth.expiresAt()<=now||!profile.issuer().equals(auth.issuer())||!auth.audiences().contains(profile.audience()))throw ManagementAccess.denied();
        identity(tx,codec,actor.userId(),actor.id(),auth.issuer(),auth.sessionEpoch());
    }
    static EnterpriseApprovalChallenge issue(Store.Session tx,Codec codec,DirectoryService.Actor actor,ReviewAuthentication auth,
            String operation,String kind,String target,String digest,long revision,long epoch,long deadline,
            EnterpriseApprovalRequirement requirement,long now) {
        var profile=requirement.stepUp();if(profile==null)throw Failure.validation();
        authenticated(tx,codec,actor,auth,profile,now);
        if(!KillEnforcement.currentEpoch(tx,epoch)||deadline<=now||tx.enterprise().pendingReviewChallenges(operation,actor.userId(),now)>=16)throw ManagementAccess.denied();
        long expiry=Math.min(Math.min(deadline,auth.expiresAt()),Math.addExact(now,profile.challengeTtlSeconds()*1000));
        if(expiry<=now)throw ManagementAccess.denied();
        byte[] bytes=new byte[32];RANDOM.nextBytes(bytes);
        String nonce=Base64.getUrlEncoder().withoutPadding().encodeToString(bytes),id="review-"+UUID.randomUUID();
        tx.enterprise().saveReviewChallenge(new EnterpriseStore.ReviewChallenge(id,operation,kind,target,digest,revision,
            requirement.obligationId(),profileDigest(codec,requirement),actor.userId(),actor.id(),auth.issuer(),profile.audience(),
            auth.sessionDigest(),auth.sessionEpoch(),epoch,now,expiry,DirectoryService.digest(nonce),null));
        return new EnterpriseApprovalChallenge(id,nonce,profile,digest,now,expiry);
    }
    /** Only APPROVE consumes a challenge. Denial/revocation must remain available without a new MFA ceremony. */
    static Long approve(Store.Session tx,Codec codec,DirectoryService.Actor actor,ReviewAuthentication auth,
            String operation,String kind,String target,String digest,long revision,long epoch,
            EnterpriseApprovalRequirement requirement,String challengeId,long now,boolean replay) {
        var profile=requirement.stepUp();
        if(profile==null){if(challengeId!=null)throw Failure.validation();return null;}
        authenticated(tx,codec,actor,auth,profile,now);
        if(challengeId==null)throw ManagementAccess.denied();
        var challenge=tx.enterprise().reviewChallenge(challengeId);
        if(challenge==null||!challenge.operationId().equals(operation)||!challenge.kind().equals(kind)||!challenge.targetId().equals(target)
            ||!challenge.targetDigest().equals(digest)||challenge.targetRevision()!=revision||!challenge.obligationId().equals(requirement.obligationId())
            ||!challenge.profileDigest().equals(profileDigest(codec,requirement))||!challenge.reviewer().equals(actor.userId())
            ||!challenge.principalDigest().equals(actor.id())||!challenge.issuer().equals(auth.issuer())||!challenge.audience().equals(profile.audience())
            ||!challenge.sessionDigest().equals(auth.sessionDigest())||challenge.sessionEpoch()!=auth.sessionEpoch()
            ||challenge.authorizationEpoch()!=epoch||!KillEnforcement.currentEpoch(tx,epoch)||challenge.issuedAt()>now||challenge.expiresAt()<=now
            ||auth.nonce()==null||!DirectoryService.digest(auth.nonce()).equals(challenge.nonceDigest())
            ||auth.authenticatedAt()==null||auth.authenticatedAt()<challenge.issuedAt()/1000*1000||auth.authenticatedAt()>now
            ||now-auth.authenticatedAt()>profile.maxAgeSeconds()*1000||auth.acr()==null||!profile.acrValues().contains(auth.acr())
            ||!auth.amr().containsAll(profile.amrValues()))throw ManagementAccess.denied();
        long expiry=Math.min(challenge.expiresAt(),Math.min(auth.expiresAt(),Math.addExact(auth.authenticatedAt(),profile.maxAgeSeconds()*1000)));
        if(expiry<=now)throw ManagementAccess.denied();
        if(replay) {
            if(challenge.consumedAt()==null)throw ManagementAccess.denied();
            var old=tx.enterprise().reviewProof(kind,target,requirement.obligationId(),actor.userId());
            if(old==null||!old.challengeId().equals(challenge.id()))throw ManagementAccess.denied();
            return requireCurrent(tx,codec,operation,kind,target,digest,requirement,actor.userId(),challenge.consumedAt(),now);
        }
        if(challenge.consumedAt()!=null)throw ManagementAccess.denied();
        tx.enterprise().consumeReviewChallenge(challenge.id(),now);
        tx.enterprise().saveReviewProof(new EnterpriseStore.ReviewProof(kind,target,operation,digest,requirement.obligationId(),
            actor.userId(),profileDigest(codec,requirement),challenge.id(),now,expiry));
        return expiry;
    }
    static Long requireCurrent(Store.Session tx,Codec codec,String operation,String kind,String target,String digest,
            EnterpriseApprovalRequirement requirement,String reviewer,long reviewedAt,long now) {
        if(requirement.stepUp()==null)return null;
        var proof=tx.enterprise().reviewProof(kind,target,requirement.obligationId(),reviewer);
        if(proof==null||!proof.operationId().equals(operation)||!proof.targetDigest().equals(digest)
                ||!proof.profileDigest().equals(profileDigest(codec,requirement))||proof.recordedAt()!=reviewedAt||proof.recordedAt()>now||proof.expiresAt()<=now)throw ManagementAccess.denied();
        var challenge=tx.enterprise().reviewChallenge(proof.challengeId());
        if(challenge==null||challenge.consumedAt()==null||challenge.consumedAt()!=proof.recordedAt()||!challenge.operationId().equals(operation)
                ||!challenge.reviewer().equals(reviewer)||!challenge.kind().equals(kind)||!challenge.targetId().equals(target)
                ||!challenge.targetDigest().equals(digest)||!challenge.obligationId().equals(requirement.obligationId())
                ||!challenge.profileDigest().equals(proof.profileDigest())||!challenge.issuer().equals(requirement.stepUp().issuer())
                ||!challenge.audience().equals(requirement.stepUp().audience())||proof.recordedAt()<challenge.issuedAt()||proof.expiresAt()>challenge.expiresAt()
                ||!KillEnforcement.currentEpoch(tx,challenge.authorizationEpoch()))throw ManagementAccess.denied();
        identity(tx,codec,reviewer,challenge.principalDigest(),challenge.issuer(),challenge.sessionEpoch());
        return proof.expiresAt();
    }
}
