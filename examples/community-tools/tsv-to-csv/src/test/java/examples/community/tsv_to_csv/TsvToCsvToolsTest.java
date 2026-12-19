// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.tsv_to_csv;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TsvToCsvToolsTest {
    private static final String NAME = "tsv_to_csv";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"text\":\"name,city\\nAda,Leeds\\n\"}"),
                    tools.call(NAME, Map.of("text", "name\tcity\nAda\tLeeds")).output());
            assertEquals(JSON.readTree("{\"text\":\"a,\\\"x,y\\\"\\n\"}"),
                    tools.call(NAME, Map.of("text", "a\t\"x,y\"")).output());
            assertEquals(JSON.readTree("{\"text\":\"\\\"a\\\"\\\"b\\\",\\\"x\\ny\\\"\\n,\\n\"}"),
                    tools.call(NAME, Map.of("text", "\"a\"\"b\"\t\"x\ny\"\r\n\t")).output());
            assertEquals(JSON.readTree("{\"text\":\"\"}"),
                    tools.call(NAME, Map.of("text", "")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "é".repeat(32769))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "\"unfinished")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "\t".repeat(1000))).errorCode());
        }
    }
}
