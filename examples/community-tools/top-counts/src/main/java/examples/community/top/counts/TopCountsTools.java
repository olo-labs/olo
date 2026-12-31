// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.top.counts;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;

@ToolPackage(id = "examples.community.top.counts", name = "Top counts", publisher = "Vishalattri2110")
public class TopCountsTools {
    public record Item(@Param(description = "Distinct name") String name,
            @Param(description = "Nonnegative count", min = "0") int count) {}

    public record Result(List<Item> items) {}

    @ServerTool(name = "top_counts", title = "Top counts",
            description = "Return the n largest name/count pairs, ordered by count descending then name ascending.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"items\":[{\"name\":\"b\",\"count\":2},{\"name\":\"a\",\"count\":2}],\"n\":1}",
            expectedOutput = "{\"items\":[{\"name\":\"a\",\"count\":2}]}")
    @Example(arguments = "{\"items\":[],\"n\":3}", expectedOutput = "{\"items\":[]}")
    public Result topCounts(@Param(description = "Up to 1,000 distinct name/count pairs") List<Item> items,
            @Param(description = "How many pairs to return, 1 to 10", min = "1", max = "10") int n) {
        if (n < 1 || n > 10) throw new ToolInputError("Supply n between 1 and 10.");
        if (items.size() > 1000) throw new ToolInputError("Supply at most 1000 items.");
        var names = new HashSet<String>();
        for (Item item : items) {
            if (item == null) throw new ToolInputError("Each item must be a name/count pair.");
            if (item.name() == null || item.name().getBytes(StandardCharsets.UTF_8).length > 65536) {
                throw new ToolInputError("Each name must be a string within 64 KiB.");
            }
            if (item.count() < 0) throw new ToolInputError("Counts must not be negative.");
            if (!names.add(item.name())) throw new ToolInputError("Duplicate name: " + item.name() + ".");
        }
        var ordered = new ArrayList<>(items);
        ordered.sort(Comparator.comparingInt(Item::count).reversed().thenComparing(Item::name));
        return new Result(List.copyOf(ordered.subList(0, Math.min(n, ordered.size()))));
    }
}
