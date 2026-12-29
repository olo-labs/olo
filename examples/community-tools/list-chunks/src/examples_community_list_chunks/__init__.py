# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(
    id="examples.community.list.chunks", name="List chunks", publisher="laozhej"
)


def check_strings(values: list[str]) -> None:
    if len(values) > 1000:
        raise ToolInputError("A list may contain at most 1000 strings.")
    if any(len(value.encode("utf-8")) > 65536 for value in values):
        raise ToolInputError("Each string must fit in 64 KiB of UTF-8.")


@dataclass
class Result:
    chunks: list[list[str]]


@server_tool(
    name="list_chunks",
    title="List chunks",
    description="Split ordered strings into chunks of the requested size, keeping a shorter final chunk.",
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(
    arguments={"items": ["a", "b", "c"], "chunkSize": 2},
    expected_output={"chunks": [["a", "b"], ["c"]]},
)
@example(arguments={"items": [], "chunkSize": 100}, expected_output={"chunks": []})
def list_chunks(
    items: Annotated[list[str], Param(description="Ordered input strings")],
    chunk_size: Annotated[
        int,
        Param(
            name="chunkSize", description="Maximum items in each chunk", min=1, max=100
        ),
    ],
) -> Result:
    check_strings(items)
    return Result(
        [
            items[start : start + chunk_size]
            for start in range(0, len(items), chunk_size)
        ]
    )
