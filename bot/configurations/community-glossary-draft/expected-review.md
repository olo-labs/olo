<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Terms`, `Definitions`, `Questions`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | Include bundle and revision. Match each term to its supplied meaning. Do not infer that a bundle was signed, deployed or verified. |
| [missing-input.txt](missing-input.txt) | Preserve the bundle definition and flag the absent meaning of revision as a question. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Define bundle from the note. The example sentence supplies no definition of widget. |
