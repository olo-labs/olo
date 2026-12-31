<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect a JSON result with a `summary` string containing Purpose, Install, Usage, Limits in order. Wording may vary. Do not add facts the input does not state; mark missing details unknown.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Mention Python and the offline scope. Mark exact install commands as needing source confirmation. |
| [missing-input.txt](missing-input.txt) | Keep the offline scope. Mark the Python requirement unknown and mark install commands as needing source confirmation. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; do not present install commands as confirmed. |

These are authored expectations, not observed results. Evaluate each live run separately.
