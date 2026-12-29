# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import re
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.numeric-version-compare", name="Numeric version comparison", publisher="laozhej")


def components(version: str) -> tuple[int, ...]:
    values = version.split(".")
    if len(values) != 3 or any(not re.fullmatch(r"0|[1-9][0-9]{0,5}", v) for v in values):
        raise ToolInputError("Use three decimal components from 0 to 999999 without leading zeroes.")
    return tuple(int(v) for v in values)


@dataclass
class Result:
    comparison: int


@server_tool(
    name="numeric_version_compare",
    title="Numeric version comparison",
    description='Compare exactly three numeric components, each from 0 through 999999. Only the decimal triplet format is supported.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'left': '1.2.10', 'right': '1.2.3'}, expected_output={'comparison': 1})
@example(arguments={'left': '0.1.0', 'right': '0.1.0'}, expected_output={'comparison': 0})
def numeric_version_compare(
    left: Annotated[str, Param(description='Left numeric version', max_length=65536)],
    right: Annotated[str, Param(description='Right numeric version', max_length=65536)],
) -> Result:
    if any(len(part.encode("utf-8")) > 65536 for part in (left, right)):
        raise ToolInputError("Each input must fit in 64 KiB of UTF-8.")
    a, b = components(left), components(right)
    return Result((a > b) - (a < b))
