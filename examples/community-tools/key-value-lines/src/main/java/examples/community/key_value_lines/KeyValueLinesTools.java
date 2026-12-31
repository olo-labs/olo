// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.key_value_lines;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;

@ToolPackage(id = "examples.community.key-value-lines", name = "Key-value lines", publisher = "Jedi-ming")
public class KeyValueLinesTools {
    public record Result(Map<String, String> values) {}

    @ServerTool(name = "key_value_lines", title = "Key-value lines",
            description = "Split nonblank lines at the first equals sign and trim each key and value.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"name=Ada\\ncity=Leeds\"}",
            expectedOutput = "{\"values\":{\"name\":\"Ada\",\"city\":\"Leeds\"}}")
    @Example(arguments = "{\"text\":\"expr=a=b\"}", expectedOutput = "{\"values\":{\"expr\":\"a=b\"}}")
    public Result keyValueLines(@Param(description = "One key=value pair per line") String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        }
        var values = new LinkedHashMap<String, String>();
        var lines = text.lines().iterator();
        int number = 0;
        while (lines.hasNext()) {
            if (++number > 1000) throw new ToolInputError("Supply at most 1000 lines.");
            String line = lines.next();
            if (line.isBlank()) continue;
            int separator = line.indexOf('=');
            if (separator < 0) throw new ToolInputError("Missing '=' on line " + number + ".");
            String key = line.substring(0, separator).strip();
            if (key.isEmpty()) throw new ToolInputError("Empty key on line " + number + ".");
            if (values.putIfAbsent(key, line.substring(separator + 1).strip()) != null) {
                throw new ToolInputError("Duplicate key on line " + number + ".");
            }
        }
        return new Result(values);
    }
}
