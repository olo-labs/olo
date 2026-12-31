# Line Set Diff

`examples.community.lineset.diff/line_set_diff` (package version `0.1.0`) compares
two texts in memory. It returns each added or removed line once in lexical order.
Only LF separates lines. One trailing LF is ignored, and an empty input has no
lines. Spaces, case and carriage returns are significant.

Each input can contain up to 64 KiB of UTF-8 text and 1,000 lines before duplicate
removal. The read-only tool returns `INVALID_INPUT` if either limit is exceeded.

## Input

```json
{"before":"A\nB","after":"B\nC"}
```

## Expected output

```json
{"added":["C"],"removed":["A"]}
```

## Run locally

With JDK 21 and the ToolGate CLI on PATH, run
`./gradlew publishJavaSdkToMavenLocal` at the repository root.
From this directory, run:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

For a local MCP call, run `toolgate dev --http 127.0.0.1:8080` and call
`diff.line_set_diff` at `http://127.0.0.1:8080/mcp` with the input above.

To debug, set a breakpoint in `LineSetDiffTools.diff` and run
`LineSetDiffToolsTest.workedExample` in your IDE. Inspect both sets before returning the result.
