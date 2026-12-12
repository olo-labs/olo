// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.unique.lines;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashSet;
import java.util.List;

@ToolPackage(id = "examples.community.unique.lines", name = "Unique lines", publisher = "laozhej")
public class UniqueLinesTools {
    public record Result(List<String> lines) {}

    @ServerTool(name = "unique_lines", title = "Unique lines",
            description = "Keep the first occurrence of each LF-delimited line.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"alpha\\nbeta\\nalpha\"}", expectedOutput = "{\"lines\":[\"alpha\",\"beta\"]}")
    @Example(arguments = "{\"text\":\"\"}", expectedOutput = "{\"lines\":[]}")
    public Result uniqueLines(@Param(description = "Input text") String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        }
        var lines = new LinkedHashSet<String>();
        int start = 0;
        int count = 0;
        while (start < text.length()) {
            if (++count > 1000) {
                throw new ToolInputError("Supply at most 1000 lines.");
            }
            int end = text.indexOf('\n', start);
            if (end < 0) end = text.length();
            String line = text.substring(start, end);
            lines.add(line.endsWith("\r") ? line.substring(0, line.length() - 1) : line);
            start = end + 1;
        }
        return new Result(List.copyOf(lines));
    }
}
