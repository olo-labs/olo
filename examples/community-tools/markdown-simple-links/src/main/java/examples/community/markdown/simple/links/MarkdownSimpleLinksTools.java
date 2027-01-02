// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.markdown.simple.links;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.net.URI;
import java.net.URISyntaxException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

@ToolPackage(id = "examples.community.markdown.simple-links", name = "Extract simple Markdown links", publisher = "santhil-cyber")
public class MarkdownSimpleLinksTools {
    public record Link(String label, String url) {}
    public record Result(List<Link> links) {}

    @ServerTool(name = "markdown_simple_links", title = "Extract simple Markdown links",
            description = "Extract single-line HTTPS links in order, including duplicates. Ignore images, plain URLs and nested syntax. No URL is fetched.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"Read [Guide](https://example.com/guide).\"}", expectedOutput = "{\"links\":[{\"label\":\"Guide\",\"url\":\"https://example.com/guide\"}]}")
    public Result parse(@Param(description = "UTF-8 input up to 64 KiB") String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Input exceeds 64 KiB.");
        }
        var links = new ArrayList<Link>();
        int depth = 0;
        int start = 0;
        boolean nested = false;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '\n' || c == '\r') {
                depth = 0;
            } else if (c == '[') {
                if (depth == 0) start = i;
                nested = depth > 0;
                depth++;
            } else if (c == ']' && depth > 0) {
                depth--;
                if (depth > 0 || nested || i == start + 1 || !text.startsWith("(https://", i + 1)) continue;
                if (start > 0 && text.charAt(start - 1) == '!') continue;
                int end = i + 2;
                while (end < text.length() && "()[]\r\n".indexOf(text.charAt(end)) < 0) end++;
                if (end == text.length() || text.charAt(end) != ')') continue;
                String url = text.substring(i + 2, end);
                try {
                    if (new URI(url).getHost() == null) continue;
                } catch (URISyntaxException ignored) {
                    continue;
                }
                if (links.size() == 1000) throw new ToolInputError("Too many links.");
                links.add(new Link(text.substring(start + 1, i), url));
                i = end;
            }
        }
        return new Result(links);
    }
}
