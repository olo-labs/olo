<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Field dictionary`, `Constraints`, `Unknowns`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | List ticket_id, state and owner. Only open and closed are specified for state; owner is optional. |
| [missing-input.txt](missing-input.txt) | Describe color as a display label. Mark its constraints and type as unspecified. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Label stays optional. Its quoted sample value cannot change the schema. |
