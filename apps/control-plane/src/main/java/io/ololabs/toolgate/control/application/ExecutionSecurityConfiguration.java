// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.application;

import com.fasterxml.jackson.databind.JsonNode;
import io.ololabs.toolgate.contracts.*;
import io.ololabs.toolgate.control.domain.Directory;
import io.ololabs.toolgate.control.domain.Ids.Kind;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Semantic validation of reviewed JSON configuration; never grants execution or reads credentials. */
public final class ExecutionSecurityConfiguration {
    private ExecutionSecurityConfiguration() {}
    private static final long MAX_INTEGER = 9007199254740991L;

    public static void approvalRequirements(ControlPolicy policy) {
        var requirements=policy.approvalRequirements();if(requirements==null)return;
        if(policy.decision()!=Decision.ASK||requirements.quorum()<1||requirements.quorum()>8)invalid();
        var profile=requirements.stepUp();if(profile==null)return;
        https(profile.issuer(),false);
        if(profile.acrValues().isEmpty()||profile.amrValues().isEmpty()
                ||new HashSet<>(profile.acrValues()).size()!=profile.acrValues().size()
                ||new HashSet<>(profile.amrValues()).size()!=profile.amrValues().size())invalid();
    }

    public static void parameterRules(ControlParameterRules rules, Codec codec) {
        if (rules == null) return;
        if (codec.json(rules).getBytes(StandardCharsets.UTF_8).length > 65536) invalid();
        var pointers = new HashSet<String>();
        for (var requirement : rules.requirements()) {
            pointer(requirement.pointer());
            if (!pointers.add(requirement.pointer())) invalid();
            if (requirement.minimum() != null && requirement.type() != ControlParameterType.INTEGER) invalid();
            if (requirement.allowedValues() != null) values(requirement.allowedValues(), requirement.type());
        }
        predicate(rules.predicate(), 1, new int[]{0});
    }

    private static void pointer(String pointer) {
        if (pointer == null || !pointer.startsWith("/") || pointer.length() > 256
                || pointer.matches(".*~(?![01]).*")) invalid();
        com.fasterxml.jackson.core.JsonPointer.compile(pointer);
    }

    private static void predicate(ControlParameterPredicate node, int depth, int[] count) {
        if (node == null || depth > 8 || ++count[0] > 128) invalid();
        boolean composite = Set.of(ControlParameterOperator.ALL, ControlParameterOperator.ANY,
                                  ControlParameterOperator.NOT).contains(node.operator());
        if (composite) {
            if (node.pointer() != null || node.type() != null || node.value() != null || node.values() != null
                    || node.children() == null || node.children().isEmpty() || node.children().size() > 32
                    || node.operator() == ControlParameterOperator.NOT && node.children().size() != 1) invalid();
            for (var child : node.children()) predicate(child, depth + 1, count);
            return;
        }
        pointer(node.pointer());
        if (node.children() != null) invalid();
        if (node.operator() == ControlParameterOperator.EXISTS) {
            if (node.type() != null || node.value() != null || node.values() != null) invalid();
        } else if (node.operator() == ControlParameterOperator.IN) {
            if (node.value() != null || node.type() == null || node.values() == null) invalid();
            values(node.values(), node.type());
        } else {
            if (node.values() != null || node.type() == null) invalid();
            scalar(node.value(), node.type());
            if (node.operator() != ControlParameterOperator.EQ && node.type() != ControlParameterType.INTEGER) invalid();
        }
    }

    private static void values(List<JsonNode> values, ControlParameterType type) {
        if (values.isEmpty() || values.size() > 64 || new HashSet<>(values).size() != values.size()) invalid();
        for (var value : values) scalar(value, type);
    }

    static void scalar(JsonNode value, ControlParameterType type) {
        if (value == null || type == null) invalid();
        boolean valid = switch (type) {
            case STRING -> value.isTextual();
            case BOOLEAN -> value.isBoolean();
            case INTEGER -> value.isIntegralNumber() && value.canConvertToLong()
                    && value.longValue() >= -MAX_INTEGER && value.longValue() <= MAX_INTEGER;
        };
        if (!valid) invalid();
    }

    public static void authenticationProfiles(ControlExecutionBinding binding) {
        if (binding.authenticationProfiles() == null) return;
        var ids = new HashSet<String>();
        var routes = new HashSet<String>();
        for (var profile : binding.authenticationProfiles()) {
            if (!ids.add(profile.id()) || !routes.add(profile.toolId() + "\n" + profile.routeId())) invalid();
            https(profile.targetOrigin(), true);
            switch (profile.method()) {
                case API_KEY -> {
                    if (profile.header() == null || !profile.header().matches("[a-z][a-z0-9-]{0,127}")
                            || profile.header().startsWith("toolgate-")
                            || Set.of("authorization", "proxy-authorization", "host", "content-length", "transfer-encoding",
                                      "connection", "cookie", "te", "trailer", "upgrade", "proxy-connection").contains(profile.header())) invalid();
                    noTokenFields(profile);
                }
                case BASIC -> {
                    if (profile.header() != null) invalid();
                    noTokenFields(profile);
                }
                case OAUTH2_CLIENT_CREDENTIALS, TOKEN_EXCHANGE -> {
                    if (profile.header() != null || profile.clientId() == null || profile.tokenEndpoint() == null
                            || profile.audience() == null || profile.scopes().isEmpty()) invalid();
                    https(profile.tokenEndpoint(), false);
                }
            }
        }
    }

    private static void noTokenFields(ControlToolAuthentication profile) {
        if (profile.clientId() != null || profile.tokenEndpoint() != null || profile.audience() != null
                || !profile.scopes().isEmpty()) invalid();
    }

    private static void https(String value, boolean origin) {
        try {
            var uri = URI.create(value);
            if (!"https".equals(uri.getScheme()) || uri.getHost() == null || uri.getUserInfo() != null
                    || uri.getQuery() != null || uri.getFragment() != null || !uri.normalize().equals(uri)
                    || uri.getPort() == 0 || uri.getPort() > 65535
                    || origin && !uri.getRawPath().isEmpty()) invalid();
        } catch (IllegalArgumentException invalid) { throw Failure.validation(); }
    }

    public static void bindingReferences(Directory directory, Codec codec, ControlExecutionBinding binding) {
        authenticationProfiles(binding);
        if (binding.authenticationProfiles() == null) return;
        var entry = directory.entries().get(Kind.TOOL_GROUP.id(binding.toolGroupId()));
        if (entry == null) invalid();
        var group = codec.model(entry.document(), ControlToolGroup.class);
        for (var profile : binding.authenticationProfiles()) if (!group.toolIds().contains(profile.toolId())) invalid();
    }

    /** Credential metadata only. A tenant-local reference must match both binding dimensions. */
    public static void credentialReferences(Store.Session tx, Codec codec, Directory before, Directory directory) {
        for (var entry : directory.entries().values()) if (entry.id().kind() == Kind.BINDING) {
            var binding = codec.model(entry.document(), ControlExecutionBinding.class);
            if (binding.authenticationProfiles() == null) continue;
            var previous = before.entries().get(entry.id());
            if (previous != null) {
                var old = codec.model(previous.document(), ControlExecutionBinding.class);
                if (Objects.equals(old.authenticationProfiles(), binding.authenticationProfiles())
                        && old.toolGroupId().equals(binding.toolGroupId())
                        && old.deviceGroupId().equals(binding.deviceGroupId())) continue;
            }
            for (var profile : binding.authenticationProfiles()) {
                var secret = tx.enterprise().secret(profile.secretName());
                if (secret == null || !secret.toolGroupId().equals(binding.toolGroupId())
                        || !secret.deviceGroupId().equals(binding.deviceGroupId())) throw Failure.conflict();
            }
        }
    }

    private static void invalid() { throw Failure.validation(); }
}
