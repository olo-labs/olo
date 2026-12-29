# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(
    id="examples.community.markdown.table", name="Markdown table", publisher="laozhej"
)


def check_strings(values: list[str]) -> None:
    if len(values) > 1000:
        raise ToolInputError("A list may contain at most 1000 strings.")
    if any(len(value.encode("utf-8")) > 65536 for value in values):
        raise ToolInputError("Each string must fit in 64 KiB of UTF-8.")


def table_line(cells: list[str]) -> str:
    escaped = [
        cell.replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("\r\n", " ")
        .replace("\r", " ")
        .replace("\n", " ")
        for cell in cells
    ]
    return "| " + " | ".join(escaped) + " |"


@dataclass
class Result:
    text: str


@server_tool(
    name="markdown_table",
    title="Markdown table",
    description="Render a rectangular string table using LF row separators, escaped cell pipes and single-line cell text.",
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={"headers": ["Name"], "rows": [["Ada"]]},
    expected_output={"text": "| Name |\n| --- |\n| Ada |"},
)
@example(
    arguments={"headers": ["A", "B"], "rows": []},
    expected_output={"text": "| A | B |\n| --- | --- |"},
)
def markdown_table(
    headers: Annotated[list[str], Param(description="Nonempty column headings")],
    rows: Annotated[
        list[list[str]], Param(description="Rows matching the number of columns")
    ],
) -> Result:
    check_strings(headers)
    if not headers or len(rows) > 1000:
        raise ToolInputError("Supply at least one heading and at most 1000 rows.")
    lines = [table_line(headers), table_line(["---"] * len(headers))]
    for row in rows:
        if len(row) != len(headers):
            raise ToolInputError("Each row must match the header width.")
        check_strings(row)
        lines.append(table_line(row))
    return Result("\n".join(lines))
