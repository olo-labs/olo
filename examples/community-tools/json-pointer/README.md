<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# JSON pointer

Read one value from a JSON document in memory using an RFC 6901 pointer.
The Java package exports `examples.community.json.pointer/json_pointer` at version `0.1.0`.
Its standalone MCP name is `pointer.json_pointer`.

| Arguments | Result |
|---|---|
| `{"text":"{\"items\":[\"A\",\"B\"]}","pointer":"/items/1"}` | `{"valueJson":"\"B\""}` |
| `{"text":"{\"a/b\":{\"~key\":null}}","pointer":"/a~1b/~0key"}` | `{"valueJson":"null"}` |
| `{"text":"[true, null]","pointer":""}` | `{"valueJson":"[true,null]"}` |

The empty pointer selects the root. Escape a slash as `~1` and a tilde as `~0`.
Array indexes start at zero and cannot have leading zeroes. The result is compact JSON text
with sorted object keys, including quotes for a selected string. The parser is the JSON codec
already provided by the ToolGate Java MCP runtime.

Each input is limited to 64 KiB of UTF-8 and every array to 1,000 elements.
Missing paths, malformed escapes, invalid JSON, duplicate object keys, unsupported number
exponents and oversized inputs return `INVALID_ARGUMENT`. A selected JSON null is a successful lookup.

With JDK 21 and the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run from this folder:

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/json-pointer-0.1.0.olotool
toolgate dev --http 127.0.0.1:8080
```

Connect an MCP client to `http://127.0.0.1:8080/mcp`, list tools and call
`pointer.json_pointer` with the first row above. To debug locally, set a breakpoint in
[`lookup`](src/main/java/examples/community/json/pointer/JsonPointerTools.java)
and debug [`selectsRootAndEscapedKeys`](src/test/java/examples/community/json/pointer/JsonPointerToolsTest.java).
Inspect the selected node before serialization.
