<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Decimal total

Add decimal amounts that each have exactly two fractional digits, and return the exact total as a
two-decimal string. The amounts are sample values without currency conversion.

The Java package exports `examples.community.decimal.total/decimal_total` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"amounts": ["10.20", "2.30"]}` | `{"total": "12.50"}` |
| `{"amounts": []}` | `{"total": "0.00"}` |
| `{"amounts": ["-10.20", "7.90"]}` | `{"total": "-2.30"}` |

An empty list returns `0.00`. An amount without exactly two fractional digits, or a list longer
than 1,000 items, produces an error. Each amount is limited to 64 characters.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/decimal-total-0.1.0.olotool
```

To trace the example, set a breakpoint in `decimalTotal` in [the handler](src/main/java/examples/community/decimal/total/DecimalTotalTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/decimal/total/DecimalTotalToolsTest.java), inspect the arguments and continue to the output assertion.
