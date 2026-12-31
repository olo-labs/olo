// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.lineset.diff;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LineSetDiffToolsTest {
    @Test
    void workedExample() {
        try (var tools = ToolHarness.builder().build()) {
            tools.assertExamples();
        }
    }

    @Test
    void sortsUniqueLinesAndIgnoresOneFinalNewline() {
        try (var tools = ToolHarness.builder().build()) {
            var result = tools.call("line_set_diff", Map.of("before", "Z\nA\nZ\nB\n", "after", "D\nB\nC\nD"));
            assertEquals(new LineSetDiffTools.Result(List.of("C", "D"), List.of("A", "Z")),
                    result.output(LineSetDiffTools.Result.class));
        }
    }

    @Test
    void preservesBlankLinesAndCarriageReturns() {
        try (var tools = ToolHarness.builder().build()) {
            var result = tools.call("line_set_diff", Map.of("before", "", "after", "A\r\n\n"));
            assertEquals(new LineSetDiffTools.Result(List.of("", "A\r"), List.of()),
                    result.output(LineSetDiffTools.Result.class));
        }
    }

    @Test
    void checksUtf8BytesAndCountsLinesBeforeDeduplication() {
        try (var tools = ToolHarness.builder().build()) {
            String text = "é".repeat(32_768);
            String lines = "A\n".repeat(1_000);
            var result = tools.call("line_set_diff", Map.of("before", text, "after", lines));
            assertEquals(new LineSetDiffTools.Result(List.of("A"), List.of(text)),
                    result.output(LineSetDiffTools.Result.class));
            assertEquals("INVALID_INPUT", tools.call("line_set_diff",
                    Map.of("before", text + "a", "after", "")).errorCode());
            assertEquals("INVALID_INPUT", tools.call("line_set_diff",
                    Map.of("before", "", "after", lines + "A")).errorCode());
        }
    }
}
