// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Pinned trusted IdP requirements. Signed sid, nonce, auth_time, acr and amr evidence is required; JSON flags cannot establish authentication.
 *
 * @param id canonical id value
 * @param issuer canonical issuer value
 * @param audience canonical audience value
 * @param acrValues canonical acrValues value
 * @param amrValues canonical amrValues value
 * @param maxAgeSeconds canonical maxAgeSeconds value
 * @param challengeTtlSeconds canonical challengeTtlSeconds value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlStepUpProfile(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "id", required = true) String id,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "issuer", required = true) String issuer,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "audience", required = true) String audience,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "acrValues", required = true) java.util.List<String> acrValues,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "amrValues", required = true) java.util.List<String> amrValues,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "maxAgeSeconds", required = true) Long maxAgeSeconds,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "challengeTtlSeconds", required = true) Long challengeTtlSeconds
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param id canonical id value
     * @param issuer canonical issuer value
     * @param audience canonical audience value
     * @param acrValues canonical acrValues value
     * @param amrValues canonical amrValues value
     * @param maxAgeSeconds canonical maxAgeSeconds value
     * @param challengeTtlSeconds canonical challengeTtlSeconds value
     */
    public ControlStepUpProfile {
        java.util.Objects.requireNonNull(id, "id");
        java.util.Objects.requireNonNull(issuer, "issuer");
        java.util.Objects.requireNonNull(audience, "audience");
        java.util.Objects.requireNonNull(acrValues, "acrValues");
        acrValues = acrValues == null ? null : java.util.List.copyOf(acrValues);
        java.util.Objects.requireNonNull(amrValues, "amrValues");
        amrValues = amrValues == null ? null : java.util.List.copyOf(amrValues);
        java.util.Objects.requireNonNull(maxAgeSeconds, "maxAgeSeconds");
        java.util.Objects.requireNonNull(challengeTtlSeconds, "challengeTtlSeconds");
    }
}
