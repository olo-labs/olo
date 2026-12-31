// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.list.page;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.List;

@ToolPackage(id = "examples.community.list.page", name = "List page", publisher = "Vishalattri2110")
public class ListPageTools {
    public record Result(List<String> items, int total) {}

    @ServerTool(name = "list_page", title = "List page",
            description = "Return one page of an in-memory string list together with the total item count.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"items\":[\"a\",\"b\",\"c\"],\"page\":2,\"pageSize\":2}",
            expectedOutput = "{\"items\":[\"c\"],\"total\":3}")
    @Example(arguments = "{\"items\":[\"a\",\"b\",\"c\"],\"page\":3,\"pageSize\":2}",
            expectedOutput = "{\"items\":[],\"total\":3}")
    public Result listPage(@Param(description = "Up to 1,000 strings, each at most 64 KiB of UTF-8") List<String> items,
            @Param(description = "One-based page number", min = "1") int page,
            @Param(description = "Items per page, 1 to 100", min = "1", max = "100") int pageSize) {
        if (page < 1) throw new ToolInputError("Page numbers start at 1.");
        if (pageSize < 1 || pageSize > 100) throw new ToolInputError("Supply a page size between 1 and 100.");
        if (items.size() > 1000) throw new ToolInputError("Supply at most 1000 items.");
        for (String item : items) {
            if (item == null || item.getBytes(StandardCharsets.UTF_8).length > 65536) {
                throw new ToolInputError("Each item must be a string within 64 KiB.");
            }
        }
        long start = (long) (page - 1) * pageSize;
        if (start >= items.size()) return new Result(List.of(), items.size());
        int from = (int) start;
        int to = (int) Math.min(items.size(), start + pageSize);
        return new Result(List.copyOf(items.subList(from, to)), items.size());
    }
}
