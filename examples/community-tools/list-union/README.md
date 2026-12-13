<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# List union

Keep the first occurrence of each string across the left and right lists.

The Java package exports `examples.community.list.union/list_union` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"left": ["a", "b"], "right": ["b", "c"]}` | `{"items": ["a", "b", "c"]}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/list-union-0.1.0.olotool
```

To trace the example, set a breakpoint in `listUnion` in [the handler](src/main/java/examples/community/list/union/ListUnionTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/list/union/ListUnionToolsTest.java), inspect the arguments and continue to the output assertion.
