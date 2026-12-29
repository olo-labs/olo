# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from html import escape
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.html-text-escape", name="HTML text escape", publisher="laozhej")


@dataclass
class Result:
    text: str


@server_tool(
    name="html_text_escape",
    title="HTML text escape",
    description='Escape & as &amp;, < as &lt;, > as &gt;, double quotes as &quot; and apostrophes as &#x27; in plain text. Existing entities are escaped again.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': '<b>A&B</b>'}, expected_output={'text': '&lt;b&gt;A&amp;B&lt;/b&gt;'})
@example(arguments={'text': '&amp;'}, expected_output={'text': '&amp;amp;'})
def html_text_escape(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    return Result(escape(text, quote=True))
