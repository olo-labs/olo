// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.query.pairs;

import java.net.URLDecoder;
import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

@ToolPackage(id = "examples.community.query.pairs", name = "Parse query pairs", publisher = "santhil-cyber")
public class QueryPairsTools {
    public record Result(List<List<String>> pairs) {}

    private static String decode(String part) {
        try {
            return URLDecoder.decode(part, StandardCharsets.UTF_8);
        } catch (IllegalArgumentException error) {
            throw new ToolInputError("Invalid percent escape.");
        }
    }

    @ServerTool(name = "query_pairs", title = "Parse query pairs",
            description = "Decode a form query in order. Empty names and values are retained. A missing equals sign means an empty value. Empty segments are skipped. No URL is fetched.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"query\":\"q=hello+world&tag=a&tag=b\"}", expectedOutput = "{\"pairs\":[[\"q\",\"hello world\"],[\"tag\",\"a\"],[\"tag\",\"b\"]]}")
    public Result parse(@Param(description = "UTF-8 input up to 64 KiB") String query) {
        if (query.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Input exceeds 64 KiB.");
        }
        var pairs = new ArrayList<List<String>>();
        for (String field : query.split("&")) {
            if (field.isEmpty()) continue;
            if (pairs.size() == 1000) throw new ToolInputError("Too many pairs.");
            int separator = field.indexOf('=');
            String name = separator < 0 ? field : field.substring(0, separator);
            String value = separator < 0 ? "" : field.substring(separator + 1);
            pairs.add(List.of(decode(name), decode(value)));
        }
        return new Result(pairs);
    }
}
