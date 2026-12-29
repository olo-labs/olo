// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.extension.counts;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExtensionCountsToolsTest {
    private static final String NAME = "extension_counts";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"counts\":{\"(none)\":1,\"csv\":2}}"),
                    tools.call(NAME, Map.of("filenames", java.util.List.of("a.csv", "b.CSV", "notes"))).output());
            assertEquals(JSON.readTree("{\"counts\":{\"(none)\":2,\"gz\":1,\"json\":1}}"),
                    tools.call(NAME, Map.of("filenames", java.util.List.of(".profile", "a.", "a.tar.GZ", ".config.JSON"))).output());
            assertEquals(JSON.readTree("{\"counts\":{}}"),
                    tools.call(NAME, Map.of("filenames", java.util.List.of())).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("filenames", java.util.List.of("a/b"))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("filenames", java.util.List.of("a\\b"))).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("filenames", java.util.Collections.nCopies(101, "a"))).errorCode());
        }
    }
}
