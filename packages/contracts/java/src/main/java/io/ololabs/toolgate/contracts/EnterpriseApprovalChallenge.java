// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Single-use IdP nonce bound privately to tenant, reviewer, signed IdP session, target digest, obligation, profile and current authority. It grants no access.
 *
 * @param id canonical id value
 * @param nonce canonical nonce value
 * @param profile canonical profile value
 * @param targetDigest canonical targetDigest value
 * @param issuedAtUnixMs canonical issuedAtUnixMs value
 * @param expiresAtUnixMs canonical expiresAtUnixMs value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record EnterpriseApprovalChallenge(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "id", required = true) String id,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "nonce", required = true) String nonce,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "profile", required = true) ControlStepUpProfile profile,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "targetDigest", required = true) String targetDigest,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "issuedAtUnixMs", required = true) Long issuedAtUnixMs,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "expiresAtUnixMs", required = true) Long expiresAtUnixMs
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param id canonical id value
     * @param nonce canonical nonce value
     * @param profile canonical profile value
     * @param targetDigest canonical targetDigest value
     * @param issuedAtUnixMs canonical issuedAtUnixMs value
     * @param expiresAtUnixMs canonical expiresAtUnixMs value
     */
    public EnterpriseApprovalChallenge {
        java.util.Objects.requireNonNull(id, "id");
        java.util.Objects.requireNonNull(nonce, "nonce");
        java.util.Objects.requireNonNull(profile, "profile");
        java.util.Objects.requireNonNull(targetDigest, "targetDigest");
        java.util.Objects.requireNonNull(issuedAtUnixMs, "issuedAtUnixMs");
        java.util.Objects.requireNonNull(expiresAtUnixMs, "expiresAtUnixMs");
    }
}
