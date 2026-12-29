# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(
    id="examples.community.matrix.transpose",
    name="Matrix transpose",
    publisher="laozhej",
)


@dataclass
class Result:
    rows: list[list[str]]


@server_tool(
    name="matrix_transpose",
    title="Matrix transpose",
    description="Transpose a rectangular matrix of strings with up to 25 rows and 25 columns.",
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={"rows": [["a", "b"], ["c", "d"]]},
    expected_output={"rows": [["a", "c"], ["b", "d"]]},
)
@example(arguments={"rows": []}, expected_output={"rows": []})
def matrix_transpose(
    rows: Annotated[
        list[list[str]], Param(description="A rectangular matrix of strings")
    ],
) -> Result:
    if not rows:
        return Result([])
    width = len(rows[0])
    if len(rows) > 25 or not 1 <= width <= 25:
        raise ToolInputError("A nonempty matrix must have 1 to 25 rows and columns.")
    for row in rows:
        if len(row) != width:
            raise ToolInputError("Rows must have equal width.")
        if any(len(cell.encode("utf-8")) > 65536 for cell in row):
            raise ToolInputError("Each cell must fit in 64 KiB of UTF-8.")
    return Result([list(column) for column in zip(*rows)])
