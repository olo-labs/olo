<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Celsius fahrenheit

Convert Celsius to Fahrenheit, rounding half up to two decimal places.

The Java package exports `examples.community.celsius.fahrenheit/celsius_fahrenheit` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"celsius": 25}` | `{"fahrenheit": 77}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/celsius-fahrenheit-0.1.0.olotool
```

To trace the example, set a breakpoint in `celsiusFahrenheit` in [the handler](src/main/java/examples/community/celsius/fahrenheit/CelsiusFahrenheitTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/celsius/fahrenheit/CelsiusFahrenheitToolsTest.java), inspect the arguments and continue to the output assertion.
