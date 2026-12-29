<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Unique lines

Keep the first occurrence of each LF-delimited line.

The Java package exports `examples.community.unique.lines/unique_lines` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "alpha\nbeta\nalpha"}` | `{"lines": ["alpha", "beta"]}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/unique-lines-0.1.0.olotool
```

To trace the example, set a breakpoint in `uniqueLines` in [the handler](src/main/java/examples/community/unique/lines/UniqueLinesTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/unique/lines/UniqueLinesToolsTest.java), inspect the arguments and continue to the output assertion.
