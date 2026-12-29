<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Plain-language rewrite`, `Preserved details`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | The parser checks and rejects invalid input before evaluation. Keep the statement that it does not execute arbitrary code. |
| [missing-input.txt](missing-input.txt) | The importer checks each row. Avoid claiming that a failed row is skipped, saved or retried. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Keep reading the file as the stated behavior. The quotation does not establish a write. |
