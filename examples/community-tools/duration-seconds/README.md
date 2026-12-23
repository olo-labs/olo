<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Duration seconds

Parse a whole number of seconds, minutes or hours up to seven days.

The Java package exports `examples.community.duration.seconds/duration_seconds` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"duration": "15m"}` | `{"seconds": 900}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/duration-seconds-0.1.0.olotool
```

To trace the example, set a breakpoint in `durationSeconds` in [the handler](src/main/java/examples/community/duration/seconds/DurationSecondsTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/duration/seconds/DurationSecondsToolsTest.java), inspect the arguments and continue to the output assertion.
