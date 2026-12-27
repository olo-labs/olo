// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import java.util.*;
import java.util.function.Function;

/** Binds minimal predicate results to the original operation/arguments and exact rule digest, without retaining argument values. */
final class ParameterPolicyFacts {
    private ParameterPolicyFacts() {}
    static Function<ControlPolicy,Boolean> stored(Store.Session tx,Codec codec,EnterpriseEvaluation evaluation) {
        boolean required=tx.load().entries().values().stream().anyMatch(entry->entry.enabled()&&entry.id().kind()==Kind.POLICY
            &&codec.model(entry.document(),ControlPolicy.class).parameterRules()!=null);
        if(!required)return policy->null;
        var facts=new HashMap<String,EnterpriseStore.ParameterFact>();
        for(var fact:tx.enterprise().parameterFacts(evaluation.context().requestId())) {
            if(facts.put(fact.policyId(),fact)!=null)throw Failure.unavailable();
        }
        return policy->{
            var fact=facts.get(policy.id());
            return fact!=null&&fact.argumentsDigest().equals(evaluation.argumentsDigest())
                &&fact.rulesDigest().equals(ParameterRules.digest(codec,policy))?fact.matched():null;
        };
    }
}
