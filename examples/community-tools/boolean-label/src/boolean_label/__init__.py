# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, ToolContext, ToolInputError, server_tool, tool_package


tool_package(
    id="examples.community.boolean.label",
    name="Boolean Label",
    publisher="OLO Labs",
)


@dataclass
class BooleanValue:
    value: bool


@server_tool(
    name="boolean_label",
    title="Normalize boolean label",
    description=(
        "Convert a supplied string to a boolean. Accepts true, yes, or 1 "
        "as true and false, no, or 0 as false, ignoring surrounding "
        "whitespace and letter case. Rejects all other values."
    ),
    effect=EffectSafety.READ_ONLY,
)
def boolean_label(
    text: Annotated[str, Param(description="Boolean text: true, yes, 1, false, no, or 0", max_length=65_536)],
    *,
    context: ToolContext,
) -> BooleanValue:
    if len(text) > 65_536:
        raise ToolInputError("text must be at most 65536 characters")

    normalized = text.strip().lower()
    if normalized in {"true", "yes", "1"}:
        return BooleanValue(value=True)
    if normalized in {"false", "no", "0"}:
        return BooleanValue(value=False)

    raise ToolInputError("text must be one of: true, yes, 1, false, no, 0")
