# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import json
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.json-field-mask", name="JSON field mask", publisher="sukirtiv")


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
    raise ToolInputError("The text is not valid JSON.")


@server_tool(
    name="json_field_mask",
    title="JSON field mask",
    description='Replace the values of exactly named top-level fields in a JSON object with [MASKED] and return compact JSON with sorted keys. Nested fields are not traversed; this is not a secret scanner or security boundary.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={'text': '{"name":"Ada","token":"sample"}', 'fields': ['token']},
    expected_output={'text': '{"name":"Ada","token":"[MASKED]"}'},
)
@example(
    arguments={'text': '{"b":1,"a":2}', 'fields': ['missing']},
    expected_output={'text': '{"a":2,"b":1}'},
)
def json_field_mask(
    text: Annotated[str, Param(description='JSON object text, up to 64 KiB of UTF-8', max_length=65536)],
    fields: Annotated[list[str], Param(description='Up to 1000 exact top-level field names to mask')],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    if len(fields) > 1000:
        raise ToolInputError("Supply at most 1000 field names.")
    try:
        value = json.loads(text, object_pairs_hook=_object, parse_constant=_constant)
    except (ValueError, RecursionError):
        raise ToolInputError("The text is not valid JSON.") from None
    if not isinstance(value, dict):
        raise ToolInputError("The JSON text must be an object.")
    names = set(fields)
    masked = {key: "[MASKED]" if key in names else item for key, item in value.items()}
    return Result(json.dumps(masked, separators=(",", ":"), sort_keys=True, ensure_ascii=False))
