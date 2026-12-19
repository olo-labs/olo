<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Tsv to csv

Convert quoted tab-separated cells into CSV with LF row endings.

The Java package exports `examples.community.tsv-to-csv/tsv_to_csv` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "name\tcity\nAda\tLeeds"}` | `{"text": "name,city\nAda,Leeds\n"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/tsv-to-csv-0.1.0.olotool
```

To trace the example, set a breakpoint in `tsvToCsv` in [the handler](src/main/java/examples/community/tsv_to_csv/TsvToCsvTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/tsv_to_csv/TsvToCsvToolsTest.java), inspect the arguments and continue to the output assertion.
