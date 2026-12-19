# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from toolgate import ValueType
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package

tool_package(id="examples.community.byte.size", name="Byte size", publisher="laozhej")


@dataclass
class Result:
    text: str


@server_tool(
    name="byte_size",
    title="Byte size",
    description='Format a byte count up to one tebibyte using B, KiB, MiB or GiB.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'bytes': 1536}, expected_output={'text': '1.50 KiB'})
@example(arguments={'bytes': 0}, expected_output={'text': '0 B'})
def byte_size(
    bytes: Annotated[int, Param(description="Byte count from zero through one tebibyte", type=ValueType.LONG, min=0, max=2**40)],
) -> Result:
    for power, unit in ((3, "GiB"), (2, "MiB"), (1, "KiB")):
        divisor = 1024**power
        if bytes >= divisor:
            return Result(f"{bytes / divisor:.2f} {unit}")
    return Result(f"{bytes} B")
