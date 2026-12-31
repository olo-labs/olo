// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.changelog.section;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ChangelogSectionToolsTest {
    private static final String NAME = "changelog_section";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"text\":\"New tool\"}"),
                    tools.call(NAME, Map.of("text", "## Added\nNew tool\n## Fixed\nBug", "heading", "Added")).output());
            assertEquals(JSON.readTree("{\"text\":\"New tool\\n\\nMore\"}"),
                    tools.call(NAME, Map.of("text", "## Added\n\nNew tool\n\nMore\n\n## Fixed\nBug",
                            "heading", "Added")).output());
            assertEquals(JSON.readTree("{\"text\":\"\"}"),
                    tools.call(NAME, Map.of("text", "## Added\n## Fixed\nBug", "heading", "Added")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "## Added\nNew tool", "heading", "Fixed")).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "## Added\nOne\n## Added\nTwo", "heading", "Added")).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "### Added\nSub", "heading", "Added")).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "## Added\nNew tool", "heading", "")).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("text", "## Added\n" + "x".repeat(65536), "heading", "Added")).errorCode());
        }
    }
}
