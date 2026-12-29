// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.duration.seconds;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;

@ToolPackage(id = "examples.community.duration.seconds", name = "Duration in seconds", publisher = "laozhej")
public class DurationSecondsTools {
    public record Result(int seconds) {}

    @ServerTool(name = "duration_seconds", title = "Duration in seconds",
            description = "Parse a whole number of seconds, minutes or hours up to seven days.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"duration\":\"15m\"}", expectedOutput = "{\"seconds\":900}")
    @Example(arguments = "{\"duration\":\"168h\"}", expectedOutput = "{\"seconds\":604800}")
    public Result durationSeconds(@Param(description = "Duration ending in s, m or h") String duration) {
        if (duration.length() > 65536 || !duration.matches("[0-9]+[smh]")) {
            throw new ToolInputError("Supply a whole number followed by s, m or h.");
        }
        int unit = switch (duration.charAt(duration.length() - 1)) {
            case 'h' -> 3600;
            case 'm' -> 60;
            default -> 1;
        };
        int value = 0;
        for (int i = 0; i < duration.length() - 1; i++) {
            value = value * 10 + duration.charAt(i) - '0';
            if (value > 604800 / unit) throw new ToolInputError("Duration exceeds seven days.");
        }
        return new Result(value * unit);
    }
}
