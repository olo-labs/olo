<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Observed`, `Unsupported claim`, `Next verification`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Container health and import are observed. No run was submitted. Flag the end-to-end claim and ask for an actual run result. |
| [missing-input.txt](missing-input.txt) | Keep the build as the only observation. An import or run would require separate evidence. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Opening the console is observed. The slide supplies no run result. |
