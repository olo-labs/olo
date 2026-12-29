<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Community reproduction checklist

This manual, text-only bot turns a fictional report into a checklist. It uses
the starter's local model and requires no device, tool package, or trigger.
The result is a JSON object with one `summary` string containing **Known steps**,
**Expected**, and **Missing information**. It describes the report without
attempting to reproduce it.

## Build

To adapt the example, edit the prompts in [bot.json](bot.json) and update the
synthetic inputs and [review rubric](expected-review.md). Keep the output schema
and graph mapping together. See [bot authoring](../../../docs/help/author-bots.md)
for configuration references.

From the repository root in PowerShell, resolve Python with the
[local debug setup](../../../debug/profiled/README.md) helper and build this
configuration. If no usable Python is found, follow that setup guide to install
the private launcher runtime, then retry:

```powershell
. .\debug\profiled\python.ps1
$debugPython = Find-DebugPython
& $debugPython bot/build.py --configuration community-repro-checklist --version 1.0.0-community.local.1 --output build/community/repro-checklist
```

Use the generated inventory and `SHA256SUMS` to identify and verify the exact
`.olo` archive. Use a fresh version for changes to a revision you have already
imported. Keep generated archives and run observations out of Git.

## Import and run locally

1. Follow the [local debug setup](../../../debug/profiled/README.md). From the
   repository root in PowerShell, start the development stack with Ollama:

   ```powershell
   .\debug\profiled\start.bat -WithOllama
   ```

   A live run requires Docker's Linux engine, a prepared local model, and current
   permission to run the bot. First-time model setup can download several GB.
2. In **OLO Orchestration > Bots**, use **Import bot .olo** with the built archive.
   After import creates the referenced groups, follow the
   [local model guide](../../../docs/help/models.md#local-ollama-and-the-real-adapter)
   to configure the installation-local model credential.
   Follow [Import, publish and run](../../../docs/help/run-bots.md) to resolve
   readiness blockers, review the exact revision, provision reviewed packages,
   prepare reviewed graphs, and publish the reviewed revision. There are no
   tool packages to upload.
3. Click **Run**, paste [sample-input.txt](sample-input.txt) into **Bot input**
   and submit once. Read `result.summary` in the terminal result. Run
   [missing-input.txt](missing-input.txt) and
   [quoted-instruction-input.txt](quoted-instruction-input.txt) separately.
   Compare each result with the [authored review rubric](expected-review.md).
   Review the facts and headings because model wording can vary.
