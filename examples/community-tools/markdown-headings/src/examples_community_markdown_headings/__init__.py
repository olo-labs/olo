# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import re
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.markdown.headings", name="Markdown headings", publisher="laozhej")


@dataclass
class Heading:
    level: int
    text: str


@dataclass
class Result:
    headings: list[Heading]


@server_tool(
    name="markdown_headings",
    title="Markdown headings",
    description='Collect column-zero ATX headings with one to six hashes and a space. Skip backtick and tilde fenced blocks.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': '# Intro\nBody\n## Setup'}, expected_output={'headings': [{'level': 1, 'text': 'Intro'}, {'level': 2, 'text': 'Setup'}]})
@example(arguments={'text': '````py\n# Hidden\n```\n## Still hidden\n````\n# Shown'}, expected_output={'headings': [{'level': 1, 'text': 'Shown'}]})
def markdown_headings(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    headings = []
    fence = ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker and not (marker[1].startswith("\x60") and "\x60" in marker[2]):
            fence = marker[1]
            continue
        match = re.match(r"^(#{1,6}) (.*)$", line)
        if match:
            label = re.sub(r"[ \t]+#+[ \t]*$", "", line[len(match[1]):]).strip()
            headings.append(Heading(len(match[1]), label))
    return Result(headings)
