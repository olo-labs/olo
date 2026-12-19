// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.list.union;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ListUnionToolsTest {
    private static final String NAME = "list_union";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"items\":[\"a\",\"b\",\"c\"]}"),
                    tools.call(NAME, Map.of("left", java.util.List.of("a", "b"), "right", java.util.List.of("b", "c"))).output());
            assertEquals(JSON.readTree("{\"items\":[]}"),
                    tools.call(NAME, Map.of("left", java.util.List.of(), "right", java.util.List.of())).output());
            assertEquals(JSON.readTree("{\"items\":[\"B\",\"b\",\"a\",\"\"]}"),
                    tools.call(NAME, Map.of("left", java.util.List.of("B", "b", "B"), "right", java.util.List.of("a", "b", ""))).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("left", java.util.Collections.nCopies(1001, "x"), "right", java.util.List.of())).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("left", java.util.List.of(), "right", java.util.List.of("é".repeat(32769)))).errorCode());
        }
    }
}
