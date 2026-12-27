// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import io.ololabs.toolgate.control.adapter.ContractCodec;
import io.ololabs.toolgate.control.application.*;
import io.ololabs.toolgate.contracts.ControlParameterRules;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class ParameterRulesTest {
    private final ContractCodec codec=new ContractCodec();
    private boolean match(String requirements,String predicate,String arguments) {
        var rules=codec.model("{\"requirements\":"+requirements+",\"predicate\":"+predicate+"}",ControlParameterRules.class);
        return ParameterRules.match(codec,rules,(com.fasterxml.jackson.databind.JsonNode)codec.value(arguments));
    }
    private static final String MONEY="""
        [{"pointer":"/currency","type":"STRING","allowedValues":["INR"]},
         {"pointer":"/amount","type":"INTEGER","minimum":0}]
        """;
    private static final String THRESHOLD="""
        {"operator":"GT","pointer":"/amount","type":"INTEGER","value":1000000}
        """;
    @Test void thresholdsRequireExactIntegerMinorUnitsAndExplicitCurrency() {
        assertFalse(match(MONEY,THRESHOLD,"{\"amount\":999999,\"currency\":\"INR\"}"));
        assertFalse(match(MONEY,THRESHOLD,"{\"amount\":1000000,\"currency\":\"INR\"}"));
        assertTrue(match(MONEY,THRESHOLD,"{\"amount\":1000001,\"currency\":\"INR\"}"));
        for(var args:java.util.List.of("{}","{\"amount\":null,\"currency\":\"INR\"}",
                "{\"amount\":1,\"currency\":\"USD\"}","{\"amount\":\"1000001\",\"currency\":\"INR\"}",
                "{\"amount\":1000001.0,\"currency\":\"INR\"}","{\"amount\":-1,\"currency\":\"INR\"}",
                "{\"amount\":9007199254740992,\"currency\":\"INR\"}","{\"amount\":99999999999999999999,\"currency\":\"INR\"}"))
            assertThrows(Failure.class,()->match(MONEY,THRESHOLD,args));
    }
    @Test void nestedRecipientsEscapesArraysAndDestructiveConditions() {
        String rule="""
            {"operator":"ALL","children":[
              {"operator":"IN","pointer":"/recipients/0/id","type":"STRING","values":["approved-a","approved-b"]},
              {"operator":"EQ","pointer":"/environment","type":"STRING","value":"production"},
              {"operator":"EQ","pointer":"/delete","type":"BOOLEAN","value":true},
              {"operator":"EQ","pointer":"/nested/~0key~1value","type":"STRING","value":"exact"}]}
            """;
        String args="""
            {"recipients":[{"id":"approved-b"}],"environment":"production","delete":true,"nested":{"~key/value":"exact"}}
            """;
        assertTrue(match("[]",rule,args));
        assertFalse(match("[]",rule,args.replace("approved-b","unknown")));
        assertFalse(match("[]",rule,args.replace("production","Production")));
        assertThrows(Failure.class,()->match("[]",rule,args.replace("true","\"true\"")));
    }
    @Test void missingNullAndInvalidValuesCannotHideInsideAlternativesOrNegation() {
        String exists="{\"operator\":\"EXISTS\",\"pointer\":\"/field\"}";
        assertFalse(match("[]",exists,"{}"));
        assertTrue(match("[]",exists,"{\"field\":null}"));
        for(var operator:java.util.List.of("ANY","ALL")) {
            var predicate="{\"operator\":\""+operator+"\",\"children\":["+exists+","+THRESHOLD+"]}";
            assertThrows(Failure.class,()->match("[]",predicate,"{\"field\":true}"));
        }
        assertThrows(Failure.class,()->match("[]","{\"operator\":\"NOT\",\"children\":["+THRESHOLD+"]}","{\"amount\":null}"));
    }
    @Test void integerLimitsAndUnicodeStringsAreExact() {
        for(var value:java.util.List.of(-9007199254740991L,9007199254740991L))
            assertTrue(match("[]","{\"operator\":\"EQ\",\"pointer\":\"/n\",\"type\":\"INTEGER\",\"value\":"+value+"}","{\"n\":"+value+"}"));
        var predicate="{\"operator\":\"EQ\",\"pointer\":\"/s\",\"type\":\"STRING\",\"value\":\"é\"}";
        assertTrue(match("[]",predicate,"{\"s\":\"é\"}"));
        assertFalse(match("[]",predicate,"{\"s\":\"é\"}"));
    }
    @Test void everyIntegerOperatorKeepsItsEqualityBoundary() {
        for(var operator:java.util.List.of("GT","GTE","LT","LTE","EQ")) {
            String predicate="{\"operator\":\""+operator+"\",\"pointer\":\"/n\",\"type\":\"INTEGER\",\"value\":10}";
            assertEquals(java.util.Set.of("GTE","LTE","EQ").contains(operator),match("[]",predicate,"{\"n\":10}"));
            assertEquals(java.util.Set.of("LT","LTE").contains(operator),match("[]",predicate,"{\"n\":9}"));
            assertEquals(java.util.Set.of("GT","GTE").contains(operator),match("[]",predicate,"{\"n\":11}"));
            assertThrows(Failure.class,()->match("[]",predicate,"{\"n\":[10]}"));
        }
    }
}
