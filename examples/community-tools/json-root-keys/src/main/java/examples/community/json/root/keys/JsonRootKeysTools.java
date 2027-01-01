// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.json.root.keys;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.json.JsonMapper;
import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

@ToolPackage(id = "examples.community.json.root-keys", name = "List JSON root keys", publisher = "santhil-cyber")
public class JsonRootKeysTools {
    private static final JsonMapper JSON = JsonMapper.builder()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS,
                    DeserializationFeature.FAIL_ON_READING_DUP_TREE_KEY)
            .build();

    public record Result(List<String> keys) {}

    @ServerTool(name = "json_root_keys", title = "List JSON root keys",
            description = "List object keys in lexical order. A root array, any other non-object root, duplicate keys and invalid JSON return INVALID_ARGUMENT.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"{\\\"z\\\":1,\\\"a\\\":2}\"}", expectedOutput = "{\"keys\":[\"a\",\"z\"]}")
    public Result parse(@Param(description = "UTF-8 input up to 64 KiB") String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Input exceeds 64 KiB.");
        }
        try {
            var root = JSON.readTree(text);
            if (!root.isObject()) throw new ToolInputError("Expected a JSON object.");
            if (root.size() > 1000) throw new ToolInputError("Too many keys.");
            var keys = new ArrayList<String>();
            root.fieldNames().forEachRemaining(keys::add);
            keys.sort(String::compareTo);
            return new Result(keys);
        } catch (JsonProcessingException error) {
            throw new ToolInputError("Invalid JSON or duplicate key.");
        }
    }
}
