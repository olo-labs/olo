// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.sha256.text;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Sha256TextToolsTest {
    private static final String NAME = "sha256_text";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"sha256\":\"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\"}"),
                    tools.call(NAME, Map.of("text", "abc")).output());
            assertEquals(JSON.readTree("{\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"}"),
                    tools.call(NAME, Map.of("text", "")).output());
            assertEquals(JSON.readTree("{\"sha256\":\"edeaaff3f1774ad2888673770c6d64097e391bc362d7d6fb34982ddf0efd18cb\"}"),
                    tools.call(NAME, Map.of("text", "abc\n")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", "é".repeat(32769))).errorCode());
        }
    }
}
