// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.decimal.total;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.regex.Pattern;

@ToolPackage(id = "examples.community.decimal.total", name = "Decimal total", publisher = "Vishalattri2110")
public class DecimalTotalTools {
    private static final Pattern AMOUNT = Pattern.compile("-?[0-9]+\\.[0-9]{2}");

    public record Result(String total) {}

    @ServerTool(name = "decimal_total", title = "Decimal total",
            description = "Add decimal amounts that each have exactly two fractional digits and return the exact total.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"amounts\":[\"10.20\",\"2.30\"]}", expectedOutput = "{\"total\":\"12.50\"}")
    @Example(arguments = "{\"amounts\":[]}", expectedOutput = "{\"total\":\"0.00\"}")
    public Result decimalTotal(@Param(description = "Up to 1,000 amounts, each a string with exactly two fractional digits")
            List<String> amounts) {
        if (amounts.size() > 1000) throw new ToolInputError("Supply at most 1000 amounts.");
        BigDecimal total = BigDecimal.ZERO;
        for (String amount : amounts) {
            if (amount == null || amount.length() > 64 || !AMOUNT.matcher(amount).matches()) {
                throw new ToolInputError("Each amount must be at most 64 characters with exactly two fractional digits, such as 10.20.");
            }
            total = total.add(new BigDecimal(amount));
        }
        return new Result(total.setScale(2, RoundingMode.UNNECESSARY).toPlainString());
    }
}
