<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Shared`, `Only A`, `Only B`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Shared contains build and unit test. Only A contains pack. Only B contains validate archive. Nothing states a runtime test was performed. |
| [missing-input.txt](missing-input.txt) | Identify the missing list. Do not classify A’s steps as exclusive or B as empty without the second list. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Shared is build. Unit test belongs only to A and validate archive only to B. The comment is not a step or an execution record. |
