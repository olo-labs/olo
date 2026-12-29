<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Utc timestamp

Format integer Unix seconds from 1970 through 2100 as a UTC timestamp.

The Java package exports `examples.community.utc.timestamp/utc_timestamp` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"seconds": 0}` | `{"timestamp": "1970-01-01T00:00:00Z"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/utc-timestamp-0.1.0.olotool
```

To trace the example, set a breakpoint in `utcTimestamp` in [the handler](src/main/java/examples/community/utc/timestamp/UtcTimestampTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/utc/timestamp/UtcTimestampToolsTest.java), inspect the arguments and continue to the output assertion.
