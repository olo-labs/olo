<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Key-value lines

`examples.community.key-value-lines/key_value_lines` (version `0.1.0`) splits each
nonblank line at the first `=`. Keys and values are trimmed. Values may be empty
or include more equals signs. No interpolation is performed.

| Input | Output |
|---|---|
| `{"text":"name=Ada\ncity=Leeds"}` | `{"values":{"name":"Ada","city":"Leeds"}}` |
| `{"text":"expr=a=b"}` | `{"values":{"expr":"a=b"}}` |
| `{"text":""}` | `{"values":{}}` |

A missing separator, empty key or duplicate key produces an error with the line
number. Input is limited to 64 KiB of UTF-8 and 1,000 lines, including blank lines.

With JDK 21 and the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed,
run these commands in this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/key-value-lines-0.1.0.olotool
```

Set a breakpoint in [`keyValueLines`](src/main/java/examples/community/key_value_lines/KeyValueLinesTools.java)
and debug [`parsesExamplesAndKeepsValuesLiteral`](src/test/java/examples/community/key_value_lines/KeyValueLinesToolsTest.java)
to inspect the first separator and the returned map. For a local MCP call, run
`toolgate dev --http 127.0.0.1:8080` and use `key-value-lines.key_value_lines`
at `http://127.0.0.1:8080/mcp`.
