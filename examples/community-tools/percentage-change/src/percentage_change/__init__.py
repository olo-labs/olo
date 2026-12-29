# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import math
from dataclasses import dataclass

from toolgate import EffectSafety, ToolContext, ToolInputError, server_tool, tool_package


tool_package(
    id="examples.community.percentage.change",
    name="Percentage Change",
    publisher="adithyausa",
)


@dataclass
class PercentageChange:
    percent: float


@server_tool(
    name="percentage_change",
    title="Calculate percentage change",
    description=(
        "Calculate 100 * (updated - original) / abs(original), rounded to "
        "two decimal places. A decrease is negative."
    ),
    effect=EffectSafety.READ_ONLY,
)
def percentage_change(
    original: float,
    updated: float,
    *,
    context: ToolContext,
) -> PercentageChange:
    for name, value in (("original", original), ("updated", updated)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ToolInputError(f"{name} must be a finite number")
        if not math.isfinite(value):
            raise ToolInputError(f"{name} must be a finite number")
        if abs(value) > 1_000_000_000_000:
            raise ToolInputError(f"{name} must be between -1e12 and 1e12")

    if original == 0:
        raise ToolInputError("original must not be zero")

    percent = 100 * (updated - original) / abs(original)
    return PercentageChange(percent=round(percent, 2))
