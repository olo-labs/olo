// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.key_value_lines;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class KeyValueLinesToolsTest {
    private static final String NAME = "key_value_lines";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void parsesExamplesAndKeepsValuesLiteral() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals(JSON.readTree("{\"values\":{\"name\":\"Ada\",\"city\":\"Leeds\"}}"),
                    tools.call(NAME, Map.of("text", "name=Ada\ncity=Leeds")).output());
            assertEquals(JSON.readTree("{\"values\":{}}"), tools.call(NAME, Map.of("text", "")).output());
            assertEquals(JSON.readTree("{\"values\":{\"expr\":\"a=b\",\"path\":\"${HOME}\",\"blank\":\"\"}}"),
                    tools.call(NAME, Map.of("text", " expr = a=b \r\n \r\npath=${HOME}\nblank=")).output());
            tools.assertExamples();
        }
    }

    @Test
    void rejectsMalformedLinesWithTheirPhysicalLineNumber() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            for (String line : new String[]{"missing", " =empty", " name =duplicate"}) {
                var result = tools.call(NAME, Map.of("text", "name=Ada\n\n" + line));
                assertEquals("INVALID_ARGUMENT", result.errorCode());
                assertTrue(result.errorMessage().contains("line 3"));
            }
        }
    }

    @Test
    void enforcesUtf8ByteAndLineLimits() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            String text = "x=" + "é".repeat(32767);
            assertEquals(text.substring(2), tools.call(NAME, Map.of("text", text)).output().at("/values/x").asText());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", text + "x")).errorCode());

            String lines = IntStream.range(0, 1000).mapToObj(i -> i + "=v\n").collect(Collectors.joining());
            assertEquals(1000, tools.call(NAME, Map.of("text", lines)).output().get("values").size());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", lines + "extra=v")).errorCode());
        }
    }
}
