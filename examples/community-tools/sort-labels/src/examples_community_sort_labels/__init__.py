# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.sort.labels", name="Sort labels", publisher="laozhej")


@dataclass
class Result:
    labels: list[str]


@server_tool(
    name="sort_labels",
    title="Sort labels",
    description='Return a sorted copy of the labels in Unicode code-point order, keeping duplicates.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'labels': ['z', 'a', 'a']}, expected_output={'labels': ['a', 'a', 'z']})
@example(arguments={'labels': []}, expected_output={'labels': []})
def sort_labels(
    labels: Annotated[list[str], Param(description="Up to 1000 case-sensitive labels")],
) -> Result:
    if len(labels) > 1000:
        raise ToolInputError("Supply at most 1000 labels.")
    for label in labels:
        if len(label.encode("utf-8")) > 65536:
            raise ToolInputError("Each label must fit in 64 KiB of UTF-8.")
    return Result(sorted(labels))
