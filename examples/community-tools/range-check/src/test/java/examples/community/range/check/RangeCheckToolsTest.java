// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.range.check;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class RangeCheckToolsTest {
    @Test
    void workedExample() {
        try (var tools = ToolHarness.builder().build()) {
            tools.assertExamples();
        }
    }

    @Test
    void includesBothEdgesAndPreservesInputOrder() {
        try (var tools = ToolHarness.builder().build()) {
            var result = tools.call("range_check", Map.of("values", List.of(8, 9, 2, 1), "minimum", 2, "maximum", 8));
            assertEquals(new RangeCheckTools.Result(List.of(true, false, true, false)),
                    result.output(RangeCheckTools.Result.class));
        }
    }

    @Test
    void rejectsReversedBoundsAndTooManyValues() {
        try (var tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_INPUT", tools.call("range_check",
                    Map.of("values", List.of(2), "minimum", 3, "maximum", 2)).errorCode());
            assertEquals("INVALID_INPUT", tools.call("range_check",
                    Map.of("values", Collections.nCopies(1001, 1), "minimum", 1, "maximum", 1)).errorCode());
        }
    }
}
