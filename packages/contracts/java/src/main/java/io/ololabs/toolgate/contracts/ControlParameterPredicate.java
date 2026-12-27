// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Bounded predicate AST. Control validates operator-specific fields, type, node/depth budgets and scalar literals; no executable expressions.
 *
 * @param operator canonical operator value
 * @param pointer canonical pointer value
 * @param type canonical type value
 * @param value canonical value value
 * @param values canonical values value
 * @param children canonical children value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlParameterPredicate(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "operator", required = true) ControlParameterOperator operator,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "pointer", required = false) String pointer,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "type", required = false) ControlParameterType type,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "value", required = false) com.fasterxml.jackson.databind.JsonNode value,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "values", required = false) java.util.List<com.fasterxml.jackson.databind.JsonNode> values,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "children", required = false) java.util.List<ControlParameterPredicate> children
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param operator canonical operator value
     * @param pointer canonical pointer value
     * @param type canonical type value
     * @param value canonical value value
     * @param values canonical values value
     * @param children canonical children value
     */
    public ControlParameterPredicate {
        java.util.Objects.requireNonNull(operator, "operator");
        values = values == null ? null : java.util.List.copyOf(values);
        children = children == null ? null : java.util.List.copyOf(children);
    }
}
