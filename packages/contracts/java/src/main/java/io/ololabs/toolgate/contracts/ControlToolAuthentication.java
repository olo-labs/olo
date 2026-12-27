// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
package io.ololabs.toolgate.contracts;

/** Reviewed credential reference for one tool/route on this execution binding. A stored profile is not execution authority or proof of broker support.
 *
 * @param id canonical id value
 * @param toolId canonical toolId value
 * @param routeId canonical routeId value
 * @param targetOrigin canonical targetOrigin value
 * @param method canonical method value
 * @param credentialOwner canonical credentialOwner value
 * @param secretName canonical secretName value
 * @param header canonical header value
 * @param clientId canonical clientId value
 * @param tokenEndpoint canonical tokenEndpoint value
 * @param audience canonical audience value
 * @param scopes canonical scopes value
 */
@com.fasterxml.jackson.annotation.JsonInclude(com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public record ControlToolAuthentication(
    @com.fasterxml.jackson.annotation.JsonProperty(value = "id", required = true) String id,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "toolId", required = true) String toolId,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "routeId", required = true) String routeId,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "targetOrigin", required = true) String targetOrigin,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "method", required = true) ControlToolAuthMethod method,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "credentialOwner", required = true) String credentialOwner,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "secretName", required = true) String secretName,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "header", required = false) String header,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "clientId", required = false) String clientId,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "tokenEndpoint", required = false) String tokenEndpoint,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "audience", required = false) String audience,
    @com.fasterxml.jackson.annotation.JsonProperty(value = "scopes", required = true) java.util.List<String> scopes
) {
    /** Reject absent required references and copy collections to retain value semantics.
     *
     * @param id canonical id value
     * @param toolId canonical toolId value
     * @param routeId canonical routeId value
     * @param targetOrigin canonical targetOrigin value
     * @param method canonical method value
     * @param credentialOwner canonical credentialOwner value
     * @param secretName canonical secretName value
     * @param header canonical header value
     * @param clientId canonical clientId value
     * @param tokenEndpoint canonical tokenEndpoint value
     * @param audience canonical audience value
     * @param scopes canonical scopes value
     */
    public ControlToolAuthentication {
        java.util.Objects.requireNonNull(id, "id");
        java.util.Objects.requireNonNull(toolId, "toolId");
        java.util.Objects.requireNonNull(routeId, "routeId");
        java.util.Objects.requireNonNull(targetOrigin, "targetOrigin");
        java.util.Objects.requireNonNull(method, "method");
        java.util.Objects.requireNonNull(credentialOwner, "credentialOwner");
        java.util.Objects.requireNonNull(secretName, "secretName");
        java.util.Objects.requireNonNull(scopes, "scopes");
        scopes = scopes == null ? null : java.util.List.copyOf(scopes);
    }
}
