// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.celsius.fahrenheit;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.math.BigDecimal;
import java.math.RoundingMode;

@ToolPackage(id = "examples.community.celsius.fahrenheit", name = "Celsius to Fahrenheit", publisher = "laozhej")
public class CelsiusFahrenheitTools {
    public record Result(BigDecimal fahrenheit) {}

    @ServerTool(name = "celsius_fahrenheit", title = "Celsius to Fahrenheit",
            description = "Convert Celsius to Fahrenheit, rounding half up to two decimal places.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"celsius\":25}", expectedOutput = "{\"fahrenheit\":77.0}")
    @Example(arguments = "{\"celsius\":-40.0}", expectedOutput = "{\"fahrenheit\":-40.0}")
    public Result celsiusFahrenheit(@Param(description = "Temperature in Celsius", min = "-1000", max = "1000") double celsius) {
        if (!Double.isFinite(celsius) || celsius < -1000 || celsius > 1000) {
            throw new ToolInputError("Supply a finite temperature between -1000 and 1000 Celsius.");
        }
        BigDecimal fahrenheit = BigDecimal.valueOf(celsius).multiply(new BigDecimal("1.8")).add(BigDecimal.valueOf(32));
        return new Result(fahrenheit.setScale(2, RoundingMode.HALF_UP));
    }
}
