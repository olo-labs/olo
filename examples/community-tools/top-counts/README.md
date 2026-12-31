<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Top counts

Pick the `n` largest name/count pairs, ordered by count descending and then name ascending, with
`n` from 1 to 10.

The Java package exports `examples.community.top.counts/top_counts` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"items": [{"name": "b", "count": 2}, {"name": "a", "count": 2}], "n": 1}` | `{"items": [{"name": "a", "count": 2}]}` |
| `{"items": [{"name": "c", "count": 2}, {"name": "b", "count": 5}, {"name": "a", "count": 2}], "n": 3}` | `{"items": [{"name": "b", "count": 5}, {"name": "a", "count": 2}, {"name": "c", "count": 2}]}` |
| `{"items": [], "n": 3}` | `{"items": []}` |

Names must be distinct and counts nonnegative, so a duplicate name or a negative count is rejected.
The list holds at most 1,000 pairs and each name at most 64 KiB of UTF-8; `n` outside 1 to 10 is
rejected as well.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/top-counts-0.1.0.olotool
```

To trace the example, set a breakpoint in `topCounts` in [the handler](src/main/java/examples/community/top/counts/TopCountsTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/top/counts/TopCountsToolsTest.java), inspect the arguments and continue to the output assertion.
