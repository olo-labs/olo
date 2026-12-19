// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.ascii.slug;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class AsciiSlugToolsTest {
    private static final String NAME = "ascii_slug";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"slug\":\"hello-olo-world\"}"),
                    tools.call(NAME, Map.of("text", "Hello, OLO World!")).output());
            assertEquals(JSON.readTree("{\"slug\":\"\"}"),
                    tools.call(NAME, Map.of("text", "!!!")).output());
            assertEquals(JSON.readTree("{\"slug\":\"a-3-z\"}"),
                    tools.call(NAME, Map.of("text", " -- A_3++Z. ")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "café")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "a".repeat(65537))).errorCode());
        }
    }
}
