// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Positive bounded distinct-reviewer quorum. Optional step-up applies to each approval vote, including privileged reviewers.
 *
 * @param quorum canonical quorum value
 * @param stepUp canonical stepUp value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlApprovalRequirements(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "quorum", required = true) Long quorum,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "stepUp", required = false) ControlStepUpProfile stepUp
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param quorum canonical quorum value
     * @param stepUp canonical stepUp value
     */
    public ControlApprovalRequirements {
        java.util.Objects.requireNonNull(quorum, "quorum");
    }
}
