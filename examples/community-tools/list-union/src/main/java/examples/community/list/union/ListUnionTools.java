// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.list.union;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashSet;
import java.util.List;

@ToolPackage(id = "examples.community.list.union", name = "Ordered list union", publisher = "laozhej")
public class ListUnionTools {
    public record Result(List<String> items) {}

    @ServerTool(name = "list_union", title = "Ordered list union",
            description = "Keep the first occurrence of each string across the left and right lists.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"left\":[\"a\",\"b\"],\"right\":[\"b\",\"c\"]}", expectedOutput = "{\"items\":[\"a\",\"b\",\"c\"]}")
    @Example(arguments = "{\"left\":[],\"right\":[]}", expectedOutput = "{\"items\":[]}")
    public Result listUnion(@Param(description = "First list") List<String> left,
            @Param(description = "Second list") List<String> right) {
        var items = new LinkedHashSet<String>();
        for (List<String> input : List.of(left, right)) {
            if (input.size() > 1000) throw new ToolInputError("Supply at most 1000 items per list.");
            for (String item : input) {
                if (item == null || item.getBytes(StandardCharsets.UTF_8).length > 65536) {
                    throw new ToolInputError("Each item must be a string within 64 KiB.");
                }
                items.add(item);
            }
        }
        return new Result(List.copyOf(items));
    }
}
