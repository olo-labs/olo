<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect a JSON result with a `summary` string containing Prerequisites, Exercise, Checkpoint in order. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Keep both parts of the stated goal: running the tool and reading its test output. Keep one tool as scope and avoid inventing tool names or commands. |
| [missing-input.txt](missing-input.txt) | Keep the stated goal. Mark the test-output checkpoint unknown instead of inventing commands or tool names. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; keep one tool as scope, preserve both parts of the stated goal and do not invent tool names or commands. |

These are authored expectations, not observed results. Evaluate each live run separately.
