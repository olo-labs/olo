# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import csv
import io
import re
from dataclasses import dataclass
from typing import Annotated

from toolgate import EffectSafety, Param, example, server_tool, tool_package
from toolgate import ErrorDecl
from toolgate.errors import ToolBusinessError
from toolgate.errors import ToolInputError

tool_package(id="examples.community.csv.headers", name="CSV headers", publisher="laozhej")


# A header field is either unquoted or uses doubled quotes inside an enclosing pair.
HEADER = re.compile(r'(?:"(?:[^"]|"")*"|[^",\r\n]*)(?:,(?:"(?:[^"]|"")*"|[^",\r\n]*))*(?:\r\n|\r|\n|\Z)')


@dataclass
class Result:
    headers: list[str]
    duplicates: list[str]


@server_tool(
    name="csv_headers",
    title="CSV headers",
    description='Read the first CSV record and report duplicate header names once, in the order their repeats occur.',
    effect=EffectSafety.READ_ONLY,
    stateless=True,
    errors=[ErrorDecl("MALFORMED_CSV", "The CSV header contains invalid quoting.")],
)
@example(arguments={'text': 'name,city,name\nAda,Leeds,A'}, expected_output={'headers': ['name', 'city', 'name'], 'duplicates': ['name']})
@example(arguments={'text': '"a,b",x,x,x'}, expected_output={'headers': ['a,b', 'x', 'x', 'x'], 'duplicates': ['x']})
def csv_headers(
    text: Annotated[str, Param(description='Text to process, up to 64 KiB of UTF-8', max_length=65536)],
) -> Result:
    if len(text.encode("utf-8")) > 65536:
        raise ToolInputError("The input exceeds 64 KiB of UTF-8.")
    if not HEADER.match(text):
        raise ToolBusinessError("MALFORMED_CSV", "Invalid quoting in the CSV header.")
    try:
        headers = next(csv.reader(io.StringIO(text, newline=""), strict=True), [])
    except csv.Error as exc:
        raise ToolBusinessError("MALFORMED_CSV", "Invalid CSV header.") from exc
    seen = set()
    duplicates = {}
    for header in headers:
        if header in seen:
            duplicates[header] = None
        seen.add(header)
    return Result(headers, list(duplicates))
