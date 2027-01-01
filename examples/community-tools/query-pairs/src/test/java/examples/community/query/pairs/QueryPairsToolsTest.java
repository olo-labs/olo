// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.query.pairs;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class QueryPairsToolsTest {
    private static final String NAME = "query_pairs";

    private static void rejects(ToolHarness tools, String input) {
        assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("query", input)).errorCode());
    }

    @Test
    void checksExamplesAndLimits() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals("[[\"\",\"x\"],[\"a\",\"\"],[\"b\",\"\"],[\"c\",\"€=+&\"]]",
                    tools.call(NAME, Map.of("query", "=x&a=&b&&c=%E2%82%AC=%2B%26")).output().get("pairs").toString());
            rejects(tools, "q=%ZZ");
            rejects(tools, "q=%2");
            rejects(tools, "x&".repeat(1001));
            rejects(tools, "é".repeat(32769));
        }
    }
}
