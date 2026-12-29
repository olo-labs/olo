# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(
    id="examples.community.integer.histogram",
    name="Integer histogram",
    publisher="laozhej",
)


@dataclass
class Result:
    counts: list[int]


@server_tool(
    name="integer_histogram",
    title="Integer histogram",
    description="Count integer scores from 0 through 99 in ten consecutive buckets of width ten.",
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={"scores": [0, 9, 10, 99]},
    expected_output={"counts": [2, 1, 0, 0, 0, 0, 0, 0, 0, 1]},
)
@example(
    arguments={"scores": []}, expected_output={"counts": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}
)
def integer_histogram(
    scores: Annotated[
        list[int], Param(description="Up to 1000 integer scores from 0 through 99")
    ],
) -> Result:
    if len(scores) > 1000:
        raise ToolInputError("Supply at most 1000 scores.")
    counts = [0] * 10
    for score in scores:
        if not 0 <= score <= 99:
            raise ToolInputError("Scores must be between 0 and 99.")
        counts[score // 10] += 1
    return Result(counts)
