// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.url_component_encode;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;

@ToolPackage(id = "examples.community.url-component-encode", name = "URL component encoding", publisher = "laozhej")
public class UrlComponentEncodeTools {
    public record Result(String encoded) {}

    @ServerTool(name = "url_component_encode", title = "URL component encoding",
            description = "Percent-encode one UTF-8 component using RFC 3986 unreserved characters.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"a b/c\"}", expectedOutput = "{\"encoded\":\"a%20b%2Fc\"}")
    @Example(arguments = "{\"text\":\"é~\"}", expectedOutput = "{\"encoded\":\"%C3%A9~\"}")
    public Result urlComponentEncode(@Param(description = "Input text") String text) {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        if (bytes.length > 65536) throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        String hex = "0123456789ABCDEF";
        StringBuilder encoded = new StringBuilder();
        for (byte value : bytes) {
            int c = Byte.toUnsignedInt(value);
            if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')
                    || c == '-' || c == '.' || c == '_' || c == '~') {
                encoded.append((char) c);
            } else {
                encoded.append('%').append(hex.charAt(c >>> 4)).append(hex.charAt(c & 15));
            }
        }
        return new Result(encoded.toString());
    }
}
