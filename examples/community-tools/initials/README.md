<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Initials

Read uppercase initials from ASCII alphabetic name parts in supplied order.

The Java package exports `examples.community.initials/initials` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"parts": ["Ada", "Lovelace"]}` | `{"initials": "AL"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/initials-0.1.0.olotool
```

To trace the example, set a breakpoint in `initials` in [the handler](src/main/java/examples/community/initials/InitialsTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/initials/InitialsToolsTest.java), inspect the arguments and continue to the output assertion.
