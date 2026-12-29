// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.initials;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class InitialsToolsTest {
    private static final String NAME = "initials";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"initials\":\"AL\"}"),
                    tools.call(NAME, Map.of("parts", java.util.List.of("Ada", "Lovelace"))).output());
            assertEquals(JSON.readTree("{\"initials\":\"\"}"),
                    tools.call(NAME, Map.of("parts", java.util.List.of())).output());
            assertEquals(JSON.readTree("{\"initials\":\"AXB\"}"),
                    tools.call(NAME, Map.of("parts", java.util.List.of("ada", "x", "B"))).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("parts", java.util.List.of(""))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("parts", java.util.List.of("Zoë"))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("parts", java.util.Collections.nCopies(1001, "a"))).errorCode());
        }
    }
}
