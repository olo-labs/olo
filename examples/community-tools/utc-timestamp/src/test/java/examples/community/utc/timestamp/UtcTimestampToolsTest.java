// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.utc.timestamp;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class UtcTimestampToolsTest {
    private static final String NAME = "utc_timestamp";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"timestamp\":\"1970-01-01T00:00:00Z\"}"),
                    tools.call(NAME, Map.of("seconds", 0)).output());
            assertEquals(JSON.readTree("{\"timestamp\":\"2100-12-31T23:59:59Z\"}"),
                    tools.call(NAME, Map.of("seconds", 4133980799L)).output());
            assertEquals(JSON.readTree("{\"timestamp\":\"1970-01-02T00:00:00Z\"}"),
                    tools.call(NAME, Map.of("seconds", 86400)).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("seconds", -1)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("seconds", 4133980800L)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("seconds", 0.25)).errorCode());
        }
    }
}
