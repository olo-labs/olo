// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.ololabs.toolgate.control.adapter.ContractCodec;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import io.ololabs.toolgate.contracts.*;
import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class ExecutionSecurityConfigurationTest {
    private static final ContractCodec CODEC = new ContractCodec();
    private ObjectNode fixture(String name) throws Exception {
        var corpus = (ObjectNode) CODEC.value(Files.readString(Path.of(System.getProperty("toolgate.fixtures"))));
        return ((ObjectNode)corpus.get(name)).deepCopy();
    }
    private ObjectNode rules() {
        return (ObjectNode)CODEC.value("""
            {"requirements":[{"pointer":"/currency","type":"STRING","allowedValues":["INR"]},
                             {"pointer":"/amountMinorUnits","type":"INTEGER","minimum":0}],
             "predicate":{"operator":"ALL","children":[
                {"operator":"EQ","pointer":"/currency","type":"STRING","value":"INR"},
                {"operator":"GT","pointer":"/amountMinorUnits","type":"INTEGER","value":1000000}]}}
            """);
    }
    private void policy(ObjectNode rules) throws Exception {
        var policy = fixture("ControlPolicy"); policy.set("parameterRules",rules);
        CODEC.entry(Kind.POLICY,policy.toString());
    }
    @Test void rawJsonAcceptsTypedBoundedPredicatesWithoutGrantingAuthority() throws Exception {
        policy(rules());
        var rules=rules(); rules.putObject("predicate").put("operator","EXISTS").put("pointer","/nested/~0key~1value");
        policy(rules);
    }
    @Test void malformedTypesOperatorsPointersAndCombinationsAreRejected() throws Exception {
        for (String predicate : List.of(
                "{\"operator\":\"EQ\",\"pointer\":\"/amount\",\"type\":\"INTEGER\",\"value\":\"100\"}",
                "{\"operator\":\"GT\",\"pointer\":\"/amount\",\"type\":\"INTEGER\",\"value\":1.0}",
                "{\"operator\":\"GT\",\"pointer\":\"/amount\",\"type\":\"INTEGER\",\"value\":9007199254740992}",
                "{\"operator\":\"EQ\",\"pointer\":\"/bad~2\",\"type\":\"BOOLEAN\",\"value\":true}",
                "{\"operator\":\"EXISTS\",\"pointer\":\"/amount\",\"value\":true}",
                "{\"operator\":\"NOT\",\"children\":[]}",
                "{\"operator\":\"IN\",\"pointer\":\"/amount\",\"type\":\"INTEGER\",\"values\":[1,1]}",
                "{\"operator\":\"EVAL\",\"script\":\"true\"}")) {
            var rules=rules();rules.set("predicate",(ObjectNode)CODEC.value(predicate));
            assertThrows(Failure.class,()->policy(rules));
        }
        var duplicate=rules();duplicate.withArray("requirements").add(duplicate.withArray("requirements").get(0).deepCopy());
        assertThrows(Failure.class,()->policy(duplicate));
    }
    @Test void expressionBudgetsAreEnforcedBeforeSaving() throws Exception {
        var deep=rules();var node=deep.putObject("predicate");
        for(int n=0;n<8;n++)node=node.put("operator","NOT").putArray("children").addObject();
        node.put("operator","EXISTS").put("pointer","/amount");
        assertThrows(Failure.class,()->policy(deep));
        var wide=rules();var children=wide.putObject("predicate").put("operator","ALL").putArray("children");
        for(int n=0;n<32;n++) {
            var leaves=children.addObject().put("operator","ANY").putArray("children");
            for(int j=0;j<4;j++)leaves.addObject().put("operator","EXISTS").put("pointer","/amount");
        }
        assertThrows(Failure.class,()->policy(wide));
        var large=rules();large.putObject("predicate").put("operator","EQ").put("pointer","/name")
            .put("type","STRING").put("value","x".repeat(65536));
        assertThrows(Failure.class,()->policy(large));
    }
    @Test void authProfilesContainOnlyReviewedReferencesAndCanonicalTlsDestinations() throws Exception {
        var binding=fixture("ControlExecutionBinding");var profile=fixture("ControlToolAuthentication");
        binding.putArray("authenticationProfiles").add(profile);
        CODEC.entry(Kind.BINDING,binding.toString());
        for(String header:List.of("authorization","host","connection","Toolgate-Effect-Permit","toolgate-request-state","te")) {
            profile.put("header",header);assertThrows(Failure.class,()->CODEC.entry(Kind.BINDING,binding.toString()));
        }
        profile.put("header","x-api-key").put("value","must-never-be-imported");
        assertThrows(Failure.class,()->CODEC.entry(Kind.BINDING,binding.toString()));profile.remove("value");
        for(String origin:List.of("http://billing.example.invalid","https://user:pass@billing.example.invalid","https://billing.example.invalid/path","https://billing.example.invalid?override=true")) {
            profile.put("targetOrigin",origin);assertThrows(Failure.class,()->CODEC.entry(Kind.BINDING,binding.toString()));
        }
        profile.put("targetOrigin","https://billing.example.invalid").put("method","CUSTOM");
        assertThrows(Failure.class,()->CODEC.entry(Kind.BINDING,binding.toString()));
    }

    @Test void advancedReviewsRequireAskAndBoundedDistinctAuthenticationRequirements() throws Exception {
        var policy=fixture("ControlPolicy").put("decision","ASK");
        var requirements=policy.putObject("approvalRequirements").put("quorum",2);
        var profile=requirements.putObject("stepUp").put("id","payment-mfa").put("issuer","https://identity.example.test")
            .put("audience","toolgate-control").put("maxAgeSeconds",300).put("challengeTtlSeconds",120);
        profile.putArray("acrValues").add("urn:example:mfa");
        profile.putArray("amrValues").add("mfa");
        CODEC.entry(Kind.POLICY,policy.toString());
        for(var value:List.of(0,9)){
            requirements.put("quorum",value);
            assertThrows(Failure.class,()->CODEC.entry(Kind.POLICY,policy.toString()));
        }
        requirements.put("quorum",2);
        for(var field:List.of("maxAgeSeconds","challengeTtlSeconds")){
            int original=profile.path(field).asInt();
            for(var value:List.of(0,field.equals("maxAgeSeconds")?901:301)){
                profile.put(field,value);
                assertThrows(Failure.class,()->CODEC.entry(Kind.POLICY,policy.toString()));
            }
            profile.put(field,original);
        }
        profile.withArray("amrValues").add("mfa");
        assertThrows(Failure.class,()->CODEC.entry(Kind.POLICY,policy.toString()));
        profile.putArray("amrValues").add("mfa");
        policy.put("decision","ALLOW");
        assertThrows(Failure.class,()->CODEC.entry(Kind.POLICY,policy.toString()));
    }
}
