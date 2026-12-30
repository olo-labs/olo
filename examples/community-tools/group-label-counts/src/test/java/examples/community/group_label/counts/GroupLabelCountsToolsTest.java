// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.group_label.counts;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class GroupLabelCountsToolsTest {
    @Test
    void workedExample() {
        try (var tools = ToolHarness.builder().build()) {
            tools.assertExamples();
        }
    }

    @Test
    void emptyInputHasNoRows() {
        try (var tools = ToolHarness.builder().build()) {
            assertEquals(new GroupLabelCountsTools.Result(List.of()), tools.call("group_label_counts",
                    Map.of("labels", List.of())).output(GroupLabelCountsTools.Result.class));
        }
    }

    @Test
    void sortsWithoutFoldingCase() {
        try (var tools = ToolHarness.builder().build()) {
            var result = tools.call("group_label_counts", Map.of("labels", List.of("bug", "Bug", "bug")));
            assertEquals(List.of(new GroupLabelCountsTools.Count("Bug", 1), new GroupLabelCountsTools.Count("bug", 2)),
                    result.output(GroupLabelCountsTools.Result.class).counts());
        }
    }

    @Test
    void rejectsTooManyLabelsAndOversizedUtf8() {
        try (var tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_INPUT", tools.call("group_label_counts",
                    Map.of("labels", Collections.nCopies(1001, "a"))).errorCode());
            assertEquals("INVALID_INPUT", tools.call("group_label_counts",
                    Map.of("labels", List.of("é".repeat(32769)))).errorCode());
        }
    }
}
