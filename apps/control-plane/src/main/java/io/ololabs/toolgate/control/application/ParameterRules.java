// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import com.fasterxml.jackson.databind.JsonNode;
import io.ololabs.toolgate.contracts.*;

/** Exact typed comparisons over original admitted arguments. No coercion, normalization or executable expressions. */
public final class ParameterRules {
    private ParameterRules() {}
    public static String digest(Codec codec, ControlPolicy policy) {
        return DirectoryService.digest(codec.json(policy.parameterRules()));
    }
    public static boolean match(Codec codec, ControlParameterRules rules, JsonNode arguments) {
        ExecutionSecurityConfiguration.parameterRules(rules,codec);
        if (arguments == null || !arguments.isObject()) throw Failure.validation();
        for (var requirement : rules.requirements()) {
            var value=arguments.at(requirement.pointer());
            ExecutionSecurityConfiguration.scalar(value,requirement.type());
            if (requirement.minimum()!=null && value.longValue()<requirement.minimum()) throw Failure.validation();
            if (requirement.allowedValues()!=null && requirement.allowedValues().stream()
                    .noneMatch(allowed->equal(value,allowed,requirement.type()))) throw Failure.validation();
        }
        return predicate(rules.predicate(),arguments);
    }
    private static boolean equal(JsonNode left,JsonNode right,ControlParameterType type) {
        return switch(type) {
            case INTEGER -> left.longValue()==right.longValue();
            case BOOLEAN -> left.booleanValue()==right.booleanValue();
            case STRING -> left.textValue().equals(right.textValue());
        };
    }
    private static boolean predicate(ControlParameterPredicate node,JsonNode arguments) {
        switch(node.operator()) {
            case ALL,ANY -> {
                boolean all=node.operator()==ControlParameterOperator.ALL;
                boolean result=all;
                // Always visit every operand: a true ANY or false ALL cannot hide invalid data.
                for(var child:node.children()) {
                    boolean matched=predicate(child,arguments);
                    result=all ? result & matched : result | matched;
                }
                return result;
            }
            case NOT -> { return !predicate(node.children().getFirst(),arguments); }
            default -> { }
        }
        var value=arguments.at(node.pointer());
        if(node.operator()==ControlParameterOperator.EXISTS)return !value.isMissingNode();
        ExecutionSecurityConfiguration.scalar(value,node.type());
        return switch(node.operator()) {
            case EQ -> equal(value,node.value(),node.type());
            case IN -> node.values().stream().anyMatch(allowed->equal(value,allowed,node.type()));
            case GT -> value.longValue()>node.value().longValue();
            case GTE -> value.longValue()>=node.value().longValue();
            case LT -> value.longValue()<node.value().longValue();
            case LTE -> value.longValue()<=node.value().longValue();
            default -> throw Failure.validation();
        };
    }
}
