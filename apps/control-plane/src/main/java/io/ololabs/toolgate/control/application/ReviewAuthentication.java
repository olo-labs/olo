// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import java.util.List;
import java.util.Set;

/** Trusted ingress facts from the verified IdP JWT, never a decision-body model or a worker assertion. */
public record ReviewAuthentication(String issuer,Set<String> audiences,String sessionDigest,long sessionEpoch,
        long expiresAt,Long authenticatedAt,String acr,List<String> amr,String nonce) {
    public ReviewAuthentication {audiences=Set.copyOf(audiences);amr=List.copyOf(amr);}
}
