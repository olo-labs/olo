# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import base64
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.base64.text", name="Base64 text", publisher="laozhej")


@dataclass
class Result:
    encoded: str


@server_tool(
    name="base64_text",
    title="Base64 text",
    description='Encode UTF-8 bytes with the standard padded Base64 alphabet. This reversible encoding provides no confidentiality.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': 'hello'}, expected_output={'encoded': 'aGVsbG8='})
@example(arguments={'text': ''}, expected_output={'encoded': ''})
def base64_text(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    return Result(base64.b64encode(text.encode("utf-8")).decode("ascii"))
