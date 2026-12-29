// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.sha256.text;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

@ToolPackage(id = "examples.community.sha256.text", name = "SHA-256 text", publisher = "laozhej")
public class Sha256TextTools {
    public record Result(String sha256) {}

    @ServerTool(name = "sha256_text", title = "SHA-256 text",
            description = "Hash the exact UTF-8 bytes of a string with SHA-256.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"abc\"}", expectedOutput = "{\"sha256\":\"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\"}")
    @Example(arguments = "{\"text\":\"\"}", expectedOutput = "{\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"}")
    public Result sha256Text(@Param(description = "Input text") String text) {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        if (bytes.length > 65536) throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        try {
            return new Result(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("SHA-256 unavailable", unavailable);
        }
    }
}
