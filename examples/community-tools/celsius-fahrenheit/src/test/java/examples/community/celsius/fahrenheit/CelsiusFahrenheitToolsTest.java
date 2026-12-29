// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.celsius.fahrenheit;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class CelsiusFahrenheitToolsTest {
    private static final String NAME = "celsius_fahrenheit";

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(77.0, tools.call(NAME, Map.of("celsius", 25)).output().path("fahrenheit").asDouble());
            assertEquals(-40.0, tools.call(NAME, Map.of("celsius", -40)).output().path("fahrenheit").asDouble());
            assertEquals(32.05, tools.call(NAME, Map.of("celsius", 0.025)).output().path("fahrenheit").asDouble());
            assertEquals(-1768.0, tools.call(NAME, Map.of("celsius", -1000)).output().path("fahrenheit").asDouble());
            org.junit.jupiter.api.Assertions.assertThrows(io.ololabs.toolgate.sdk.errors.ToolInputError.class,
                    () -> new CelsiusFahrenheitTools().celsiusFahrenheit(Double.NaN));
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("celsius", 1001)).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("celsius", "NaN")).errorCode());
        }
    }
}
