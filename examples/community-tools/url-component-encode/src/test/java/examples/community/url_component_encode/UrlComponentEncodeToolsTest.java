// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.url_component_encode;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class UrlComponentEncodeToolsTest {
    private static final String NAME = "url_component_encode";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"encoded\":\"a%20b%2Fc\"}"),
                    tools.call(NAME, Map.of("text", "a b/c")).output());
            assertEquals(JSON.readTree("{\"encoded\":\"%C3%A9~\"}"),
                    tools.call(NAME, Map.of("text", "é~")).output());
            assertEquals(JSON.readTree("{\"encoded\":\"-._~%2B%25\"}"),
                    tools.call(NAME, Map.of("text", "-._~+%")).output());
            String value = "台北 /+";
            String encoded = tools.call(NAME, Map.of("text", value)).output().path("encoded").asText();
            assertEquals(value, java.net.URLDecoder.decode(encoded, java.nio.charset.StandardCharsets.UTF_8));
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "é".repeat(32769))).errorCode());
        }
    }
}
