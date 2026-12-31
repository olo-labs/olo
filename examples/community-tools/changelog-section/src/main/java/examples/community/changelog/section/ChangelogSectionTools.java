// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.changelog.section;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

@ToolPackage(id = "examples.community.changelog.section", name = "Changelog section", publisher = "Vishalattri2110")
public class ChangelogSectionTools {
    public record Result(String text) {}

    @ServerTool(name = "changelog_section", title = "Changelog section",
            description = "Return the lines under one exact level-two heading until the next level-two heading.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"## Added\\nNew tool\\n## Fixed\\nBug\",\"heading\":\"Added\"}",
            expectedOutput = "{\"text\":\"New tool\"}")
    public Result changelogSection(@Param(description = "Markdown sample text") String text,
            @Param(description = "Exact level-two heading text") String heading) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        }
        if (heading.isEmpty() || heading.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Supply one nonempty heading of at most 64 KiB of UTF-8.");
        }
        String[] lines = text.replace("\r\n", "\n").split("\n", -1);
        int found = -1;
        for (int index = 0; index < lines.length; index++) {
            if (!lines[index].startsWith("## ") || !lines[index].substring(3).equals(heading)) {
                continue;
            }
            if (found >= 0) {
                throw new ToolInputError("Heading appears more than once: " + heading);
            }
            found = index;
        }
        if (found < 0) {
            throw new ToolInputError("Heading not found: " + heading);
        }
        int end = found + 1;
        while (end < lines.length && !lines[end].startsWith("## ")) {
            end++;
        }
        int start = found + 1;
        while (start < end && lines[start].isBlank()) {
            start++;
        }
        while (end > start && lines[end - 1].isBlank()) {
            end--;
        }
        return new Result(String.join("\n", Arrays.copyOfRange(lines, start, end)));
    }
}
