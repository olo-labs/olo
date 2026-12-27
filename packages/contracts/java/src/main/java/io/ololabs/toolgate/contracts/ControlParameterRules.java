// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** JSON-configured policy predicates. At most 128 nodes, depth 8 and 64 KiB; unsupported runtime enforcement denies rather than ignoring this configuration.
 *
 * @param requirements canonical requirements value
 * @param predicate canonical predicate value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlParameterRules(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "requirements", required = true) java.util.List<ControlParameterRequirement> requirements,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "predicate", required = true) ControlParameterPredicate predicate
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param requirements canonical requirements value
     * @param predicate canonical predicate value
     */
    public ControlParameterRules {
        java.util.Objects.requireNonNull(requirements, "requirements");
        requirements = requirements == null ? null : java.util.List.copyOf(requirements);
        java.util.Objects.requireNonNull(predicate, "predicate");
    }
}
