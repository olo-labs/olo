// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.decimal.total;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class DecimalTotalToolsTest {
    private static final String NAME = "decimal_total";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"total\":\"12.50\"}"),
                    tools.call(NAME, Map.of("amounts", List.of("10.20", "2.30"))).output());
            assertEquals(JSON.readTree("{\"total\":\"0.00\"}"), tools.call(NAME, Map.of("amounts", List.of())).output());
            assertEquals(JSON.readTree("{\"total\":\"0.00\"}"),
                    tools.call(NAME, Map.of("amounts", List.of("10.20", "-10.20"))).output());
            assertEquals(JSON.readTree("{\"total\":\"-2.30\"}"),
                    tools.call(NAME, Map.of("amounts", List.of("-10.20", "7.90"))).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("amounts", List.of("10.2"))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("amounts", List.of("10.200"))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("amounts", List.of("ten"))).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("amounts", java.util.Collections.nCopies(1001, "1.00"))).errorCode());
        }
    }
}
