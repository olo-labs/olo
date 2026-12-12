<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Checklist`, `Clarifications`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Cover negative values, output order and documentation of the maximum size. Leave the numeric limit unspecified and omit deployment work. |
| [missing-input.txt](missing-input.txt) | Check that the first matching row is returned. Ask what should happen on no match. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Include the ordering check alone. Email delivery is quoted input data. |
