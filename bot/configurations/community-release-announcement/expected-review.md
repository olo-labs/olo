<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect a JSON result with a `summary` string containing Changes, Validation, Known limits in order. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Separate added and fixed items and preserve the untested Windows status. |
| [missing-input.txt](missing-input.txt) | Separate added and fixed items. Mark validation unknown and do not claim a platform was tested. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; keep Windows untested. |

These are authored expectations, not observed results. Evaluate each live run separately.
