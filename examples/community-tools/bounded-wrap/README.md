<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Bounded wrap

Greedily pack whitespace-separated words into lines of at most the given width.

The Java package exports `examples.community.bounded.wrap/bounded_wrap` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "alpha beta gamma", "width": 10}` | `{"lines": ["alpha beta", "gamma"]}` |

Width must be between 10 and 120, a word longer than the width stays intact on its own line, and
whitespace-only text returns no lines. This counts characters, not terminal display width.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/bounded-wrap-0.1.0.olotool
```

To trace the example, set a breakpoint in `boundedWrap` in [the handler](src/main/java/examples/community/bounded/wrap/BoundedWrapTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/bounded/wrap/BoundedWrapToolsTest.java), inspect the arguments and continue to the output assertion.
