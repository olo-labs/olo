# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate.errors import ToolInputError

tool_package(id="examples.community.filename.extension", name="Filename extension", publisher="laozhej")


@dataclass
class Result:
    extension: str


@server_tool(
    name="filename_extension",
    title="Filename extension",
    description='Read the lowercase suffix after the last dot of one supplied filename. Single-dot hidden names have no suffix.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
)
@example(arguments={'filename': 'report.CSV'}, expected_output={'extension': 'csv'})
@example(arguments={'filename': '.profile'}, expected_output={'extension': ''})
def filename_extension(
    filename: Annotated[str, Param(description='One filename without a path', max_length=65536)],
) -> Result:
    if len(filename.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    if "/" in filename or "\\" in filename:
        raise ToolInputError("Supply a filename without path separators.")
    stem, dot, suffix = filename.rpartition(".")
    return Result(suffix.lower() if dot and stem else "")
