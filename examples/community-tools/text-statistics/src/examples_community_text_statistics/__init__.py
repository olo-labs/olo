# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.text.statistics", name="Text statistics", publisher="laozhej")


@dataclass
class Result:
    characters: int
    utf8Bytes: int
    lines: int


@server_tool(
    name="text_statistics",
    title="Text statistics",
    description='Count Unicode code points, UTF-8 bytes and logical lines. Combining characters count separately even when they form one visible grapheme.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': 'hi\nall'}, expected_output={'characters': 6, 'utf8Bytes': 6, 'lines': 2})
@example(arguments={'text': ''}, expected_output={'characters': 0, 'utf8Bytes': 0, 'lines': 0})
def text_statistics(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    return Result(len(text), len(text.encode("utf-8")), len(text.splitlines()))
