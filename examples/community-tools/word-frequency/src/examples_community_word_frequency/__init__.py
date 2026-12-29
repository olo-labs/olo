# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from collections import Counter
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.word.frequency", name="Word frequency", publisher="laozhej")


@dataclass
class Result:
    counts: dict[str, int]


@server_tool(
    name="word_frequency",
    title="Word frequency",
    description='Count whitespace-delimited tokens after lowercasing. Punctuation stays with the token.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': 'red blue red'}, expected_output={'counts': {'blue': 1, 'red': 2}})
@example(arguments={'text': ''}, expected_output={'counts': {}})
def word_frequency(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    counts = Counter(token.lower() for token in text.split())
    return Result(dict(sorted(counts.items())))
