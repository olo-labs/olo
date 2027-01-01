<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Parse query pairs

`examples.community.query.pairs/query_pairs` (version `0.1.0`)

Decode a form query in order. Empty names and values are retained. A missing equals sign means an empty value. Empty segments are skipped. No URL is fetched.
Inputs over 64 KiB and results over 1,000 items return `INVALID_ARGUMENT`.

Input: `{"query":"q=hello+world&tag=a&tag=b"}`

Output: `{"pairs":[["q","hello world"],["tag","a"],["tag","b"]]}`

With JDK 21 and the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run from this directory:

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/query-pairs-0.1.0.olotool
```

Set a breakpoint in `QueryPairsTools.parse` and debug `QueryPairsToolsTest.checksExamplesAndLimits`
to inspect the example input and result.
