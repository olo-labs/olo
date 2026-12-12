# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(
    id="examples.community.prefix.lines", name="Prefix lines", publisher="laozhej"
)


def check_strings(values: list[str]) -> None:
    if len(values) > 1000:
        raise ToolInputError("A list may contain at most 1000 strings.")
    if any(len(value.encode("utf-8")) > 65536 for value in values):
        raise ToolInputError("Each string must fit in 64 KiB of UTF-8.")


@dataclass
class Result:
    lines: list[str]


@server_tool(
    name="prefix_lines",
    title="Prefix lines",
    description="Prepend the same single-line prefix to every string, retaining empty entries and input order.",
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={"lines": ["one", "two"], "prefix": "> "},
    expected_output={"lines": ["> one", "> two"]},
)
@example(
    arguments={"lines": ["", "a", "a"], "prefix": "• "},
    expected_output={"lines": ["• ", "• a", "• a"]},
)
def prefix_lines(
    lines: Annotated[list[str], Param(description="Ordered strings to prefix")],
    prefix: Annotated[str, Param(description="Single-line prefix", max_length=65536)],
) -> Result:
    check_strings(lines)
    if len(prefix.encode("utf-8")) > 65536:
        raise ToolInputError("The prefix must fit in 64 KiB of UTF-8.")
    if prefix and prefix.splitlines() != [prefix]:
        raise ToolInputError("The prefix must contain no line breaks.")
    return Result([prefix + line for line in lines])
