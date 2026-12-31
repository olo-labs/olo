// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.list.page;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ListPageToolsTest {
    private static final String NAME = "list_page";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"items\":[\"c\"],\"total\":3}"),
                    tools.call(NAME, Map.of("items", List.of("a", "b", "c"), "page", 2, "pageSize", 2)).output());
            assertEquals(JSON.readTree("{\"items\":[\"a\",\"b\"],\"total\":3}"),
                    tools.call(NAME, Map.of("items", List.of("a", "b", "c"), "page", 1, "pageSize", 2)).output());
            assertEquals(JSON.readTree("{\"items\":[],\"total\":0}"),
                    tools.call(NAME, Map.of("items", List.of(), "page", 1, "pageSize", 2)).output());
            assertEquals(JSON.readTree("{\"items\":[],\"total\":3}"),
                    tools.call(NAME, Map.of("items", List.of("a", "b", "c"), "page", 99, "pageSize", 2)).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("items", List.of("a"), "page", 0, "pageSize", 2)).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("items", List.of("a"), "page", 1, "pageSize", 0)).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("items", List.of("a"), "page", 1, "pageSize", 101)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", Collections.nCopies(1001, "x"), "page", 1, "pageSize", 2)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of("a".repeat(65537)), "page", 1, "pageSize", 2)).errorCode());
        }
    }
}
