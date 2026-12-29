// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import io.opentelemetry.api.trace.Span;
import io.opentelemetry.api.trace.propagation.W3CTraceContextPropagator;
import io.opentelemetry.context.Context;
import io.opentelemetry.context.propagation.TextMapGetter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Preserve trace correlation while requiring the upstream tracestate parser fix. */
final class OpenTelemetrySecurityTest {
    private static final String PARENT = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01";
    private static final TextMapGetter<Map<String, String>> GETTER = new TextMapGetter<>() {
        public String get(Map<String, String> carrier, String key) { return carrier.get(key); }
    };

    @Test void resolvedApiIncludesTheUpstreamTracestateSecurityFix() {
        String version = W3CTraceContextPropagator.class.getPackage().getImplementationVersion();
        assertNotNull(version, "The resolved API artifact must identify its version");
        var parts = version.split("[.-]");
        int major = Integer.parseInt(parts[0]), minor = Integer.parseInt(parts[1]);
        assertTrue(major > 1 || major == 1 && minor >= 67,
            "GHSA-ccrj-gw8r-854m requires OpenTelemetry API 1.67.0 or later; resolved " + version);
    }

    @Test void validRemoteTraceIdentitySamplingAndVendorStateRoundTrip() {
        var propagator = W3CTraceContextPropagator.getInstance();
        var context = propagator.extract(Context.root(), Map.of("traceparent", PARENT, "tracestate", "rojo=one,congo=two"), GETTER);
        var span = Span.fromContext(context).getSpanContext();
        assertTrue(span.isValid()); assertTrue(span.isRemote()); assertTrue(span.isSampled());
        assertEquals("0af7651916cd43dd8448eb211c80319c", span.getTraceId());
        assertEquals("b7ad6b7169203331", span.getSpanId());
        assertEquals("one", span.getTraceState().get("rojo"));
        assertEquals("two", span.getTraceState().get("congo"));
        var output = new HashMap<String, String>();
        propagator.inject(context, output, Map::put);
        assertEquals(PARENT, output.get("traceparent"));
        assertEquals("rojo=one,congo=two", output.get("tracestate"));
    }

    @Test void malformedParentsAndVendorStateDoNotBecomeValidTraceData() {
        var propagator = W3CTraceContextPropagator.getInstance();
        for (String parent : List.of("invalid", PARENT + "\n", "00-" + "0".repeat(32) + "-b7ad6b7169203331-01")) {
            var context = propagator.extract(Context.root(), Map.of("traceparent", parent), GETTER);
            assertFalse(Span.fromContext(context).getSpanContext().isValid(), parent);
        }
        var context = propagator.extract(Context.root(), Map.of("traceparent", PARENT, "tracestate", "invalid-entry"), GETTER);
        var span = Span.fromContext(context).getSpanContext();
        assertTrue(span.isValid());
        assertTrue(span.getTraceState().isEmpty());
    }
}
