// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.bounded.wrap;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class BoundedWrapToolsTest {
    private static final String NAME = "bounded_wrap";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"lines\":[\"alpha beta\",\"gamma\"]}"),
                    tools.call(NAME, Map.of("text", "alpha beta gamma", "width", 10)).output());
            assertEquals(JSON.readTree("{\"lines\":[]}"),
                    tools.call(NAME, Map.of("text", "  \n\t ", "width", 10)).output());
            assertEquals(JSON.readTree("{\"lines\":[\"supercalifragilistic\",\"beta\"]}"),
                    tools.call(NAME, Map.of("text", "supercalifragilistic beta", "width", 10)).output());
            assertEquals(JSON.readTree("{\"lines\":[\"alpha beta\"]}"),
                    tools.call(NAME, Map.of("text", "alpha\u2003beta", "width", 10)).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "alpha beta", "width", 9)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "alpha beta", "width", 121)).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "x".repeat(65537), "width", 10)).errorCode());
        }
    }
}
