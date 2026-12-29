# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import re
from datetime import date
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.date.distance", name="Date distance", publisher="laozhej")


def parse_day(value: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ToolInputError("Use YYYY-MM-DD.")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ToolInputError("Use a valid Gregorian date.") from exc


@dataclass
class Result:
    days: int


@server_tool(
    name="date_distance",
    title="Date distance",
    description='Subtract the start date from the end date using Gregorian calendar days and strict YYYY-MM-DD input.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'start': '2026-12-01', 'end': '2026-12-04'}, expected_output={'days': 3})
@example(arguments={'start': '2024-02-28', 'end': '2024-03-01'}, expected_output={'days': 2})
def date_distance(
    start: Annotated[str, Param(description='Start date in YYYY-MM-DD form', max_length=65536)],
    end: Annotated[str, Param(description='End date in YYYY-MM-DD form', max_length=65536)],
) -> Result:
    if any(len(part.encode("utf-8")) > 65536 for part in (start, end)):
        raise ToolInputError("Each input must fit in 64 KiB of UTF-8.")
    return Result((parse_day(end) - parse_day(start)).days)
