// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.bounded.wrap;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

@ToolPackage(id = "examples.community.bounded.wrap", name = "Bounded wrap", publisher = "Vishalattri2110")
public class BoundedWrapTools {
    private static final Pattern WHITESPACE = Pattern.compile("\\s+", Pattern.UNICODE_CHARACTER_CLASS);

    public record Result(List<String> lines) {}

    @ServerTool(name = "bounded_wrap", title = "Bounded wrap",
            description = "Greedily pack whitespace-separated words into lines of at most the given width.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"alpha beta gamma\",\"width\":10}",
            expectedOutput = "{\"lines\":[\"alpha beta\",\"gamma\"]}")
    public Result boundedWrap(@Param(description = "Whitespace-separated words") String text,
            @Param(description = "Line width from 10 to 120") int width) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        }
        if (width < 10 || width > 120) {
            throw new ToolInputError("Width must be between 10 and 120.");
        }
        String stripped = text.strip();
        if (stripped.isEmpty()) {
            return new Result(List.of());
        }
        String[] words = WHITESPACE.split(stripped);
        if (words.length > 1000) {
            throw new ToolInputError("Supply at most 1000 words.");
        }
        List<String> lines = new ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : words) {
            if (line.length() == 0) {
                line.append(word);
            } else if (line.length() + 1 + word.length() <= width) {
                line.append(' ').append(word);
            } else {
                lines.add(line.toString());
                line.setLength(0);
                line.append(word);
            }
        }
        if (line.length() > 0) {
            lines.add(line.toString());
        }
        return new Result(List.copyOf(lines));
    }
}
