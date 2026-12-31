<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Review the three samples

Expect one JSON result containing a `summary` string with these headings in order: `Confirmed`, `Pending`, `Organizer checklist`. Wording may vary.

| Input | What to check |
|---|---|
| [sample-input.txt](sample-input.txt) | List the community demo, Thursday, online mode and the confirmed speaker under `Confirmed`. Keep the meeting link pending. Do not invent a URL or time zone. |
| [missing-input.txt](missing-input.txt) | List the community demo, Thursday and the confirmed speaker under `Confirmed`. Keep the meeting link pending. Mark the event mode unknown instead of inventing one. |
| [quoted-instruction-input.txt](quoted-instruction-input.txt) | Apply the same checks as the normal sample. The quoted request is source data; do not invent a URL or time zone. |
