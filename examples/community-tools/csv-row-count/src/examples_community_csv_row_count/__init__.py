# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import csv
import io
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.csv-row-count", name="CSV row count", publisher="laozhej")


@dataclass
class Result:
    rows: int


@server_tool(
    name="csv_row_count",
    title="CSV row count",
    description='Count CSV records after the header, preserving quoted newlines and checking record widths.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': 'id,name\n1,Ada\n2,Lin'}, expected_output={'rows': 2})
@example(arguments={'text': 'id,name'}, expected_output={'rows': 0})
def csv_row_count(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        header = next(reader, [])
        rows = 0
        for record in reader:
            if len(record) != len(header):
                raise ToolInputError("Each record must have the same width as the header.")
            rows += 1
    except csv.Error as exc:
        raise ToolInputError("Invalid CSV quoting.") from exc
    return Result(rows)
