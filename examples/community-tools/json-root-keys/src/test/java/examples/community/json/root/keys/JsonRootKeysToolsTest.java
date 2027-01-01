// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.json.root.keys;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class JsonRootKeysToolsTest {
    private static final String NAME = "json_root_keys";

    private static void rejects(ToolHarness tools, String input) {
        assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", input)).errorCode());
    }

    @Test
    void checksExamplesAndLimits() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals("[]", tools.call(NAME, Map.of("text", "{}")).output().get("keys").toString());
            rejects(tools, "[]");
            rejects(tools, "null");
            rejects(tools, "{");
            rejects(tools, "{} {}");
            rejects(tools, "{\"a\":1,\"a\":2}");
            rejects(tools, "{\"x\":{\"a\":1,\"a\":2}}");
            rejects(tools, "é".repeat(32769));
        }
    }
}
