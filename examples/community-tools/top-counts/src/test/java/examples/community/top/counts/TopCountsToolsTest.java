// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.top.counts;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class TopCountsToolsTest {
    private static final String NAME = "top_counts";
    private static final ObjectMapper JSON = new ObjectMapper();

    private static Map<String, Object> pair(String name, int count) {
        return Map.of("name", name, "count", count);
    }

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"items\":[{\"name\":\"a\",\"count\":2}]}"), tools.call(NAME,
                    Map.of("items", List.of(pair("b", 2), pair("a", 2)), "n", 1)).output());
            assertEquals(JSON.readTree("{\"items\":[{\"name\":\"b\",\"count\":5},{\"name\":\"a\",\"count\":2},"
                    + "{\"name\":\"c\",\"count\":2}]}"), tools.call(NAME,
                    Map.of("items", List.of(pair("c", 2), pair("b", 5), pair("a", 2)), "n", 3)).output());
            assertEquals(JSON.readTree("{\"items\":[]}"), tools.call(NAME, Map.of("items", List.of(), "n", 1)).output());
            assertEquals(JSON.readTree("{\"items\":[{\"name\":\"a\",\"count\":0}]}"),
                    tools.call(NAME, Map.of("items", List.of(pair("a", 0)), "n", 10)).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of(pair("a", 1), pair("a", 2)), "n", 1)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of(pair("a", -1)), "n", 1)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of(pair("a", 1)), "n", 0)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of(pair("a", 1)), "n", 11)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("items",
                    IntStream.range(0, 1001).mapToObj(i -> pair("name" + i, 1)).toList(), "n", 1)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME,
                    Map.of("items", List.of(pair("a".repeat(65537), 1)), "n", 1)).errorCode());
        }
    }
}
