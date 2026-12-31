// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.json.pointer;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class JsonPointerToolsTest {
    private static final String NAME = "json_pointer";

    private static void selects(ToolHarness tools, String text, String pointer, String expected) {
        var result = tools.call(NAME, Map.of("text", text, "pointer", pointer));
        assertEquals(expected, result.output().get("valueJson").textValue());
    }

    private static void rejects(ToolHarness tools, String text, String pointer) {
        var result = tools.call(NAME, Map.of("text", text, "pointer", pointer));
        assertEquals("INVALID_ARGUMENT", result.errorCode());
    }

    @Test
    void selectsRootAndEscapedKeys() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            selects(tools, "{\"items\":[\"A\",\"B\"]}", "/items/1", "\"B\"");
            selects(tools, "{\"z\": 0, \"a\": {\"y\":1,\"x\":2}}", "", "{\"a\":{\"x\":2,\"y\":1},\"z\":0}");
            selects(tools, "{\"a/b\":{\"~key\":[null]}}", "/a~1b/~0key/0", "null");
            selects(tools, "{\"~1\":true}", "/~01", "true");
            selects(tools, "{\"\":42}", "/", "42");
            selects(tools, "{\"01\":false}", "/01", "false");
            selects(tools, "1234567890.123456789", "", "1234567890.123456789");
        }
    }

    @Test
    void rejectsInvalidPathsAndDocuments() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            for (String path : new String[]{"missing", "/missing", "/a/2", "/a/01", "/a/-1", "/a/-", "/a/0/x"}) {
                rejects(tools, "{\"a\":[1,2]}", path);
            }
            rejects(tools, "{\"~2\":1}", "/~2");
            rejects(tools, "{\"~\":1}", "/~");
            for (String document : new String[]{"", " ", "[", "true false", "{\"a\":1,\"a\":2}"}) {
                rejects(tools, document, "");
            }
        }
    }

    @Test
    void rejectsUnsupportedNumberExponents() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            rejects(tools, "1e99999999999", "");
            rejects(tools, "{\"a\":1,\"b\":1e99999999999}", "/a");
        }
    }

    @Test
    void boundsTheWholeInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            String thousand = "[" + "0,".repeat(999) + "1]";
            selects(tools, thousand, "/999", "1");
            rejects(tools, "{\"a\":1,\"b\":[0," + thousand.substring(1) + "}", "/a");
            selects(tools, " ".repeat(65535) + "0", "", "0");
            rejects(tools, "\"" + "é".repeat(32768) + "\"", "");
            String key = "~".repeat(32767);
            selects(tools, "{\"" + key + "x\":0}", "/" + "~0".repeat(32767) + "x", "0");
            rejects(tools, "{\"" + key + "~\":0}", "/" + "~0".repeat(32768));
        }
    }
}
