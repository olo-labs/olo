// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.unique.lines;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class UniqueLinesToolsTest {
    private static final String NAME = "unique_lines";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"lines\":[\"alpha\",\"beta\"]}"),
                    tools.call(NAME, Map.of("text", "alpha\nbeta\nalpha")).output());
            assertEquals(JSON.readTree("{\"lines\":[]}"),
                    tools.call(NAME, Map.of("text", "")).output());
            assertEquals(JSON.readTree("{\"lines\":[\"A\",\"a\",\"\",\" x \"]}"),
                    tools.call(NAME, Map.of("text", "A\r\na\nA\n\n x \n")).output());
        }
    }

    @Test
    void acceptsMaximumByteAndLineCounts() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            String text = "x".repeat(65536);
            assertEquals(java.util.List.of(text),
                    tools.call(NAME, Map.of("text", text)).output(UniqueLinesTools.Result.class).lines());
            assertEquals(java.util.List.of("x"),
                    tools.call(NAME, Map.of("text", "x\n".repeat(1000))).output(UniqueLinesTools.Result.class).lines());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "é".repeat(32769))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "x\n".repeat(1001))).errorCode());
        }
    }
}
