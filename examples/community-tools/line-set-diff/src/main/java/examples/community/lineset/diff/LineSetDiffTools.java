// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.lineset.diff;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.ErrorDecl;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolBusinessError;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

@ToolPackage(id = "examples.community.lineset.diff", name = "Line Set Diff", publisher = "Example")
public class LineSetDiffTools {
    public record Result(List<String> added, List<String> removed) {}

    @ServerTool(name = "line_set_diff", title = "Line Set Diff",
            description = "Return sorted unique lines added and removed between two LF-separated texts.",
            effect = EffectSafety.READ_ONLY,
            errors = @ErrorDecl(code = "INVALID_INPUT", description = "An input exceeds 64 KiB or 1,000 lines."))
    @Example(arguments = "{\"before\":\"A\\nB\",\"after\":\"B\\nC\"}",
            expectedOutput = "{\"added\":[\"C\"],\"removed\":[\"A\"]}")
    public Result diff(@Param(description = "Original text") String before,
            @Param(description = "Updated text") String after) {
        var original = lines(before);
        var updated = lines(after);
        return new Result(difference(updated, original), difference(original, updated));
    }

    private static Set<String> lines(String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65_536) {
            throw new ToolBusinessError("INVALID_INPUT", "Supply at most 64 KiB per input.");
        }
        if (text.isEmpty()) {
            return Set.of();
        }
        String content = text.endsWith("\n") ? text.substring(0, text.length() - 1) : text;
        String[] lines = content.split("\n", 1_001);
        if (lines.length > 1_000) {
            throw new ToolBusinessError("INVALID_INPUT", "Supply at most 1,000 lines per input.");
        }
        return new TreeSet<>(Arrays.asList(lines));
    }

    private static List<String> difference(Set<String> lines, Set<String> other) {
        return lines.stream().filter(line -> !other.contains(line)).toList();
    }
}
