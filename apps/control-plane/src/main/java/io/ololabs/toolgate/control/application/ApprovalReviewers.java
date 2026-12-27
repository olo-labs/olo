// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import java.util.ArrayList;

/** Existing scoped review authority, shared by operation ASK and independently bound exact consent. */
final class ApprovalReviewers {
    private ApprovalReviewers() {}
    static void policy(Store.Session tx,Codec codec,String user,EnterpriseInvocation invocation,String obligation,long now) {
        var directory=tx.load();var access=new ManagementAccess(codec);
        var entry=directory.entries().get(Kind.POLICY.id(obligation));
        if(entry==null||!entry.enabled())throw ManagementAccess.denied();
        var policy=codec.model(entry.document(),ControlPolicy.class);
        if(policy.decision()!=Decision.ASK)throw ManagementAccess.denied();
        if(access.superAdministrator(directory,user))return;
        independent(tx,codec,user,invocation);
        var teams=GroupGraph.memberships(directory,codec,Kind.USER,user,true);
        if(!EnterpriseEvaluator.intersects(policy.approverTeams(),teams))throw ManagementAccess.denied();
        scopes(tx,codec,user,invocation,now);
    }
    static void exact(Store.Session tx,Codec codec,String user,EnterpriseInvocation invocation,long now) {
        if(user==null)throw ManagementAccess.denied();
        if(new ManagementAccess(codec).superAdministrator(tx.load(),user))return;
        independent(tx,codec,user,invocation);scopes(tx,codec,user,invocation,now);
    }
    static void require(Store.Session tx,Codec codec,String user,EnterpriseInvocation invocation,EnterpriseApprovalRequirement requirement,long now) {
        if(requirement.source()==EnterpriseApprovalRequirementSource.POLICY)policy(tx,codec,user,invocation,requirement.obligationId(),now);
        else {
            if(!requirement.obligationId().equals("exact-consent")||requirement.quorum()!=1||requirement.stepUp()!=null)throw Failure.unavailable();
            exact(tx,codec,user,invocation,now);
        }
    }
    private static void independent(Store.Session tx,Codec codec,String user,EnterpriseInvocation invocation) {
        if(user==null||user.equals(invocation.evaluation().context().userId()))throw ManagementAccess.denied();
        var context=invocation.evaluation().context();var agents=new ArrayList<String>();
        if(context.agentId()!=null)agents.add(context.agentId());context.chain().forEach(hop->agents.add(hop.agentId()));
        for(var id:agents) {
            var entry=tx.load().entries().get(Kind.AGENT.id(id));
            if(entry==null||user.equals(codec.model(entry.document(),ControlAgent.class).ownerUserId()))throw ManagementAccess.denied();
        }
    }
    private static void scopes(Store.Session tx,Codec codec,String user,EnterpriseInvocation invocation,long now) {
        var entry=tx.load().entries().get(Kind.BINDING.id(invocation.evaluation().context().bindingId()));
        if(entry==null)throw ManagementAccess.denied();
        var binding=codec.model(entry.document(),ControlExecutionBinding.class);var access=new ManagementAccess(codec);
        access.require(tx.load(),user,"operation.approve",Kind.TOOL_GROUP,binding.toolGroupId(),now);
        access.require(tx.load(),user,"operation.approve",Kind.DEVICE_GROUP,binding.deviceGroupId(),now);
    }
}
