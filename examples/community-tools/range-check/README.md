# Range Check

Check each integer against inclusive bounds. This read-only handler uses only the supplied list.
`examples.community.range.check/range_check` (package version `0.1.0`) rejects invalid input
with `INVALID_INPUT` when the bounds are reversed or there are more than 1,000 values.

## Input

```json
{"values":[1,5,9],"minimum":2,"maximum":8}
```

## Expected output

```json
{"inside":[false,true,false]}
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

To debug, set a breakpoint in `RangeCheckTools.check` and run
`RangeCheckToolsTest.workedExample` in your IDE. Inspect the input and returned record.
