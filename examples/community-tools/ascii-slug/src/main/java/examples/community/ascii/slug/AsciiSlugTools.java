// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.ascii.slug;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.util.Locale;
import java.util.regex.MatchResult;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

@ToolPackage(id = "examples.community.ascii.slug", name = "ASCII slug", publisher = "laozhej")
public class AsciiSlugTools {
    private static final Pattern WORD = Pattern.compile("[a-z0-9]+");

    public record Result(String slug) {}

    @ServerTool(name = "ascii_slug", title = "ASCII slug",
            description = "Convert ASCII text into a lowercase hyphen-separated slug.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"Hello, OLO World!\"}", expectedOutput = "{\"slug\":\"hello-olo-world\"}")
    @Example(arguments = "{\"text\":\"!!!\"}", expectedOutput = "{\"slug\":\"\"}")
    public Result asciiSlug(@Param(description = "Input text") String text) {
        if (text.length() > 65536 || !text.chars().allMatch(c -> c < 128)) {
            throw new ToolInputError("Supply at most 64 KiB of ASCII text.");
        }
        String slug = WORD.matcher(text.toLowerCase(Locale.ROOT)).results()
                .map(MatchResult::group)
                .collect(Collectors.joining("-"));
        return new Result(slug);
    }
}
