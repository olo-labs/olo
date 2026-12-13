# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, ToolContext, ToolInputError, server_tool, tool_package


tool_package(
    id="examples.community.list.intersection",
    name="List Intersection",
    publisher="adithyausa",
)


@dataclass
class Intersection:
    items: list[str]


@server_tool(
    name="list_intersection",
    title="Intersect two string lists",
    description=(
        "Return the exact strings present in both input lists once each, "
        "sorted in lexical order. Matching is case-sensitive."
    ),
    effect=EffectSafety.READ_ONLY,
)
def list_intersection(
    left: Annotated[list[str], Param(description="First list of strings")],
    right: Annotated[list[str], Param(description="Second list of strings")],
    *,
    context: ToolContext,
) -> Intersection:
    if len(left) > 1_000 or len(right) > 1_000:
        raise ToolInputError("each list must contain at most 1000 items")

    for side, values in (("left", left), ("right", right)):
        for index, value in enumerate(values):
            if len(value.encode("utf-8")) > 65_536:
                raise ToolInputError(
                    f"{side}[{index}] must be at most 65536 UTF-8 bytes"
                )

    return Intersection(items=sorted(set(left).intersection(right)))
