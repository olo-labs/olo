<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Hint 1`, `Hint 2`, `Hint 3`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Use the allowed operations only. Make each hint build on the previous one toward the exercise goal. Do not output an unrelated framework solution. |
| [missing-input.txt](missing-input.txt) | Keep the exercise goal. Mark the allowed operations unknown instead of assuming any. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; use the allowed operations only. |
