<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect a JSON result with a `summary` string containing Agenda, Materials, Completion check in order. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Keep the total proposed duration at 30 minutes and preserve the three stated goals. |
| [missing-input.txt](missing-input.txt) | Keep the 30-minute total and both stated goals. Mark the rest unknown instead of inventing another goal. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; keep the total at 30 minutes and preserve the three goals. |

These are authored expectations, not observed results. Evaluate each live run separately.
