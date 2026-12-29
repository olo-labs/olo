<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Extension counts

Count lowercase final extensions of up to 100 filename strings.

The Java package exports `examples.community.extension.counts/extension_counts` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"filenames": ["a.csv", "b.CSV", "notes"]}` | `{"counts": {"(none)": 1, "csv": 2}}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/extension-counts-0.1.0.olotool
```

To trace the example, set a breakpoint in `extensionCounts` in [the handler](src/main/java/examples/community/extension/counts/ExtensionCountsTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/extension/counts/ExtensionCountsToolsTest.java), inspect the arguments and continue to the output assertion.
