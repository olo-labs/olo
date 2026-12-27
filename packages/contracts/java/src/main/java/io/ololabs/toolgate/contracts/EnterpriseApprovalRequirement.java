// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Immutable approval requirement selected by Control. A mandatory exact-consent requirement is separate from an operation ASK.
 *
 * @param obligationId canonical obligationId value
 * @param source canonical source value
 * @param quorum canonical quorum value
 * @param stepUp canonical stepUp value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record EnterpriseApprovalRequirement(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "obligationId", required = true) String obligationId,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "source", required = true) EnterpriseApprovalRequirementSource source,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "quorum", required = true) Long quorum,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "stepUp", required = false) ControlStepUpProfile stepUp
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param obligationId canonical obligationId value
     * @param source canonical source value
     * @param quorum canonical quorum value
     * @param stepUp canonical stepUp value
     */
    public EnterpriseApprovalRequirement {
        java.util.Objects.requireNonNull(obligationId, "obligationId");
        java.util.Objects.requireNonNull(source, "source");
        java.util.Objects.requireNonNull(quorum, "quorum");
    }
}
