# Group Label Counts

Count exact, case-sensitive labels in lexical order. This read-only handler uses only the supplied list.
`examples.community.group-label.counts/group_label_counts` (package version `0.1.0`) rejects invalid input
with `INVALID_INPUT` when the list exceeds 1,000 labels or a label exceeds 64 KiB in UTF-8.

## Input

```json
{"labels":["bug","docs","bug"]}
```

## Expected output

```json
{"counts":[{"label":"bug","count":2},{"label":"docs","count":1}]}
```

## Run locally

With JDK 21 and the ToolGate CLI on PATH, run
`./gradlew publishJavaSdkToMavenLocal` at the repository root.
From this directory, run the tests, package the tool and validate the archive.

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug, set a breakpoint in `GroupLabelCountsTools.count` and run
`GroupLabelCountsToolsTest.workedExample` in your IDE. Inspect the input and returned record.
