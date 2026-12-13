# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import json
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.json.pretty", name="JSON pretty", publisher="sukirtiv")


@dataclass
class Result:
    text: str


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ToolInputError("The JSON text contains a duplicate object key.")
        result[key] = value
    return result


def _constant(name):
    raise ToolInputError("The JSON text is not valid JSON.")


@server_tool(
    name="json_pretty",
    title="JSON pretty",
    description='Parse bounded JSON and return it with two-space indentation, keys in lexical order, no trailing newline and Unicode preserved. Duplicate keys are rejected.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'text': '{"b":2,"a":1}'}, expected_output={'text': '{\n  "a": 1,\n  "b": 2\n}'})
@example(arguments={'text': '[1,"é"]'}, expected_output={'text': '[\n  1,\n  "é"\n]'})
def json_pretty(
    text: Annotated[str, Param(description='JSON text, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    try:
        value = json.loads(text, object_pairs_hook=_object, parse_constant=_constant)
    except (ValueError, RecursionError):
        raise ToolInputError("The JSON text is not valid JSON.") from None
    return Result(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))
