# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import re
from decimal import Decimal, localcontext
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.length.converter", name="Length converter", publisher="laozhej")


@dataclass
class Result:
    value: str


@server_tool(
    name="length_converter",
    title="Length converter",
    description='Convert a decimal string with at most three fractional digits between metres and centimetres. Return a normalized decimal string.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'value': '1.25', 'direction': 'm_to_cm'}, expected_output={'value': '125'})
@example(arguments={'value': '-0.000', 'direction': 'm_to_cm'}, expected_output={'value': '0'})
def length_converter(
    value: Annotated[str, Param(description='Decimal length as text', max_length=65536)],
    direction: Annotated[str, Param(description='m_to_cm or cm_to_m', max_length=65536)],
) -> Result:
    if any(len(part.encode("utf-8")) > 65536 for part in (value, direction)):
        raise ToolInputError("Each input must fit in 64 KiB of UTF-8.")
    if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]{1,3})?", value):
        raise ToolInputError("Use a decimal string with at most three fractional digits.")
    if direction not in ("m_to_cm", "cm_to_m"):
        raise ToolInputError("Use m_to_cm or cm_to_m.")
    with localcontext() as ctx:
        ctx.prec = len(value) + 2
        length = Decimal(value).scaleb(2 if direction == "m_to_cm" else -2)
        return Result(format(length.normalize(), "f") if length else "0")
