// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.markdown.simple.links;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MarkdownSimpleLinksToolsTest {
    private static final String NAME = "markdown_simple_links";

    private static void rejects(ToolHarness tools, String input) {
        assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("text", input)).errorCode());
    }

    @Test
    void checksExamplesAndLimits() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            String link = "[A](https://a.com)";
            String ignored = "https://a.com !" + link + " [outer " + link + "] "
                    + "[B](https://b.com/(nested)) [C](http://c.com) [D\nE](https://d.com)";
            assertEquals("[]", tools.call(NAME, Map.of("text", ignored)).output().get("links").toString());
            var links = tools.call(NAME, Map.of("text", link + "[B](https://b.com)" + link)).output().get("links");
            assertEquals(3, links.size());
            assertEquals("B", links.get(1).get("label").textValue());
            assertEquals(links.get(0), links.get(2));
            rejects(tools, link.repeat(1001));

            rejects(tools, "é".repeat(32769));
        }
    }
}
