// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.duration.seconds;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class DurationSecondsToolsTest {
    private static final String NAME = "duration_seconds";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"seconds\":900}"),
                    tools.call(NAME, Map.of("duration", "15m")).output());
            assertEquals(JSON.readTree("{\"seconds\":604800}"),
                    tools.call(NAME, Map.of("duration", "168h")).output());
            assertEquals(JSON.readTree("{\"seconds\":0}"),
                    tools.call(NAME, Map.of("duration", "000s")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("duration", "1h30m")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("duration", "604801s")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("duration", "9".repeat(65536) + "s")).errorCode());
        }
    }
}
