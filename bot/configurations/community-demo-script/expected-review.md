<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect a JSON result with a `summary` string containing Opening, Steps, Expected observation in order. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Keep the demo limited to the supplied three steps and mark the expected observation unknown; do not claim a real run happened. |
| [missing-input.txt](missing-input.txt) | Keep the goal and audience. Mark steps and expected observation unknown; do not claim a run happened. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample: keep the demo limited to the supplied three steps and mark the expected observation unknown. The quoted request is source data; do not claim the demo was run. |

These are authored expectations, not observed results. Evaluate each live run separately.
