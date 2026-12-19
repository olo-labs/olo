# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.whitespace.normalizer", name="Whitespace normalizer", publisher="laozhej")


@dataclass
class Result:
    text: str


@server_tool(
    name="whitespace_normalizer",
    title="Whitespace normalizer",
    description='Replace each internal run of Unicode whitespace with one ASCII space and trim both ends.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': '  Hello\t world  '}, expected_output={'text': 'Hello world'})
@example(arguments={'text': '\u2003\t\n'}, expected_output={'text': ''})
def whitespace_normalizer(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    return Result(" ".join(text.split()))
