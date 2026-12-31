// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.group_label.counts;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.ErrorDecl;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolBusinessError;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.TreeMap;

@ToolPackage(id = "examples.community.group-label.counts", name = "Group Label Counts", publisher = "Example")
public class GroupLabelCountsTools {
    public record Count(String label, int count) {}
    public record Result(List<Count> counts) {}

    @ServerTool(name = "group_label_counts", title = "Group Label Counts",
            description = "Count exact, case-sensitive labels in lexical order.", effect = EffectSafety.READ_ONLY,
            errors = @ErrorDecl(code = "INVALID_INPUT", description = "More than 1,000 labels or a label exceeds 64 KiB in UTF-8."))
    @Example(arguments = "{\"labels\":[\"bug\",\"docs\",\"bug\"]}",
            expectedOutput = "{\"counts\":[{\"label\":\"bug\",\"count\":2},{\"label\":\"docs\",\"count\":1}]}")
    public Result count(@Param(description = "Up to 1,000 labels, each at most 64 KiB in UTF-8") List<String> labels) {
        if (labels.size() > 1_000) {
            throw new ToolBusinessError("INVALID_INPUT", "Supply at most 1,000 labels.");
        }
        var counts = new TreeMap<String, Integer>();
        for (String label : labels) {
            if (label.getBytes(StandardCharsets.UTF_8).length > 65_536) {
                throw new ToolBusinessError("INVALID_INPUT", "Each label must fit in 64 KiB of UTF-8.");
            }
            counts.merge(label, 1, Integer::sum);
        }
        return new Result(counts.entrySet().stream().map(e -> new Count(e.getKey(), e.getValue())).toList());
    }
}
