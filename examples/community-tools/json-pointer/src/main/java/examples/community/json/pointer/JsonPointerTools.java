// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.json.pointer;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.cfg.JsonNodeFeature;
import com.fasterxml.jackson.databind.json.JsonMapper;
import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;

@ToolPackage(id = "examples.community.json.pointer", name = "JSON pointer", publisher = "ningyixi")
public class JsonPointerTools {
    private static final JsonMapper JSON = JsonMapper.builder()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS,
                    DeserializationFeature.FAIL_ON_READING_DUP_TREE_KEY,
                    DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
            .enable(JsonNodeFeature.WRITE_PROPERTIES_SORTED)
            .build();

    public record Result(String valueJson) {}

    @ServerTool(name = "json_pointer", title = "Read a JSON value",
            description = "Select a value by RFC 6901 JSON Pointer and return compact JSON with sorted object keys.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"{\\\"items\\\":[\\\"A\\\",\\\"B\\\"]}\",\"pointer\":\"/items/1\"}",
            expectedOutput = "{\"valueJson\":\"\\\"B\\\"\"}")
    @Example(arguments = "{\"text\":\"[true, null]\",\"pointer\":\"\"}",
            expectedOutput = "{\"valueJson\":\"[true,null]\"}")
    public Result lookup(@Param(description = "JSON document, up to 64 KiB of UTF-8") String text,
                         @Param(description = "JSON Pointer, empty for the root, up to 64 KiB of UTF-8") String pointer) {
        checkSize(text);
        checkSize(pointer);
        if (!pointer.isEmpty() && !pointer.startsWith("/")) {
            throw new ToolInputError("A nonempty pointer must start with '/'.");
        }
        for (int i = 0; i < pointer.length(); i++) {
            if (pointer.charAt(i) != '~') continue;
            i++;
            if (i == pointer.length() || "01".indexOf(pointer.charAt(i)) < 0) {
                throw new ToolInputError("Escape '~' as ~0 and '/' as ~1.");
            }
        }
        try {
            JsonNode root = JSON.readTree(text);
            if (root.isMissingNode()) throw new ToolInputError("Supply a JSON document.");
            checkArrays(root);
            JsonNode selected = root.at(pointer);
            if (selected.isMissingNode()) throw new ToolInputError("The pointer does not select an existing value.");
            return new Result(JSON.writeValueAsString(selected));
        } catch (JsonProcessingException | NumberFormatException e) {
            throw new ToolInputError("Supply one valid JSON document with unique object keys and supported numbers.");
        }
    }

    private static void checkSize(String value) {
        if (value == null || value.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Each input must be a string of at most 64 KiB.");
        }
    }

    private static void checkArrays(JsonNode root) {
        var pending = new ArrayDeque<JsonNode>();
        pending.push(root);
        while (!pending.isEmpty()) {
            JsonNode node = pending.pop();
            if (node.isArray() && node.size() > 1000) {
                throw new ToolInputError("Each array may contain at most 1000 items.");
            }
            for (JsonNode child : node) {
                if (child.isContainerNode()) pending.push(child);
            }
        }
    }
}
