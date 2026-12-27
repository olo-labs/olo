// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Required original argument type; missing, null or invalid values deny before policy matching.
 *
 * @param pointer canonical pointer value
 * @param type canonical type value
 * @param minimum canonical minimum value
 * @param allowedValues canonical allowedValues value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlParameterRequirement(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "pointer", required = true) String pointer,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "type", required = true) ControlParameterType type,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "minimum", required = false) Long minimum,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "allowedValues", required = false) java.util.List<com.fasterxml.jackson.databind.JsonNode> allowedValues
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param pointer canonical pointer value
     * @param type canonical type value
     * @param minimum canonical minimum value
     * @param allowedValues canonical allowedValues value
     */
    public ControlParameterRequirement {
        java.util.Objects.requireNonNull(pointer, "pointer");
        java.util.Objects.requireNonNull(type, "type");
        allowedValues = allowedValues == null ? null : java.util.List.copyOf(allowedValues);
    }
}
