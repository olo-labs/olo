// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.range.check;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.ErrorDecl;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolBusinessError;
import java.util.List;

@ToolPackage(id = "examples.community.range.check", name = "Range Check", publisher = "Example")
public class RangeCheckTools {
    public record Result(List<Boolean> inside) {}

    @ServerTool(name = "range_check", title = "Range Check",
            description = "Check each integer against inclusive bounds.", effect = EffectSafety.READ_ONLY,
            errors = @ErrorDecl(code = "INVALID_INPUT", description = "The bounds are reversed or there are more than 1,000 values."))
    @Example(arguments = "{\"values\":[1,5,9],\"minimum\":2,\"maximum\":8}",
            expectedOutput = "{\"inside\":[false,true,false]}")
    public Result check(@Param(description = "Up to 1,000 integers") List<Integer> values,
            @Param(description = "Inclusive lower bound") int minimum,
            @Param(description = "Inclusive upper bound") int maximum) {
        if (minimum > maximum) {
            throw new ToolBusinessError("INVALID_INPUT", "Minimum must not exceed maximum.");
        }
        if (values.size() > 1_000) {
            throw new ToolBusinessError("INVALID_INPUT", "Supply at most 1,000 values.");
        }
        return new Result(values.stream().map(value -> minimum <= value && value <= maximum).toList());
    }
}
