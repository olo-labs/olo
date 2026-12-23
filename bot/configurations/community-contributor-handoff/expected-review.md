<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Done`, `Next`, `Files to inspect`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | The normal fixture is done. The invalid-input fixture and README remain, with no stated blocker. Avoid inventing paths. |
| [missing-input.txt](missing-input.txt) | Keep documentation as an outstanding task. Progress and file paths are unknown. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | The sample was added. Tests remain outstanding despite the quote. |
