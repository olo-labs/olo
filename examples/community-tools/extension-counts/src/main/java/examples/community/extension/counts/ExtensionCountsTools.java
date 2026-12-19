// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.extension.counts;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

@ToolPackage(id = "examples.community.extension.counts", name = "Filename extension counts", publisher = "laozhej")
public class ExtensionCountsTools {
    public record Result(Map<String, Integer> counts) {}

    @ServerTool(name = "extension_counts", title = "Filename extension counts",
            description = "Count lowercase final extensions of up to 100 filename strings.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"filenames\":[\"a.csv\",\"b.CSV\",\"notes\"]}", expectedOutput = "{\"counts\":{\"(none)\":1,\"csv\":2}}")
    @Example(arguments = "{\"filenames\":[\".profile\",\"a.\",\"a.tar.GZ\",\".config.JSON\"]}", expectedOutput = "{\"counts\":{\"(none)\":2,\"gz\":1,\"json\":1}}")
    public Result extensionCounts(@Param(description = "Filenames without path separators") List<String> filenames) {
        if (filenames.size() > 100) throw new ToolInputError("Supply at most 100 filenames.");
        var counts = new TreeMap<String, Integer>();
        for (String name : filenames) {
            if (name == null || name.getBytes(StandardCharsets.UTF_8).length > 65536
                    || name.contains("/") || name.contains("\\")) {
                throw new ToolInputError("Each filename must fit in 64 KiB and contain no path separators.");
            }
            int dot = name.lastIndexOf('.');
            String key = dot > 0 && dot < name.length() - 1 ? name.substring(dot + 1).toLowerCase(Locale.ROOT) : "(none)";
            counts.merge(key, 1, Integer::sum);
        }
        return new Result(counts);
    }
}
