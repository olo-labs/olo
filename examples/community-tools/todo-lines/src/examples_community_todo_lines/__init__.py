# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import re
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.todo.lines", name="TODO lines", publisher="laozhej")


@dataclass
class Match:
    line: int
    text: str


@dataclass
class Result:
    matches: list[Match]


@server_tool(
    name="todo_lines",
    title="TODO lines",
    description='Return each original line containing the case-sensitive marker TODO: together with its one-based line number.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': 'done\nTODO: add test\nTodo: later'}, expected_output={'matches': [{'line': 2, 'text': 'TODO: add test'}]})
@example(arguments={'text': 'Todo: later\nNOTTODO: no'}, expected_output={'matches': []})
def todo_lines(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    matches = []
    for number, line in enumerate(text.splitlines(), start=1):
        if re.search(r"(?<!\w)TODO:", line):
            matches.append(Match(number, line))
    return Result(matches)
