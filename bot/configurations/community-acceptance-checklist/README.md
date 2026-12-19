<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Requirements review checklist

Turn supplied requirements into a review checklist. Paste the source text in the run dialog. Read the answer in `result.summary` under Checklist, Clarifications.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger.
2. To adjust the wording, edit the `systemPrompt` for `community-acceptance-checklist-agent` in [bot.json](bot.json). Keep the `summary` output contract. From the repository root, build the configuration:

   ```sh
   python3 bot/build.py --configuration community-acceptance-checklist --version 1.0.0-community.local.2 --output build/community/acceptance-checklist
   ```

   Use a fresh version after editing a revision you have already imported.
3. Open the generated `olo-profiles-1.0.0-community.local.2.json` inventory. Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, run the following in PowerShell from the repository root to configure the credential on the same debug installation:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-acceptance-checklist`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Requirements: reject negative values; keep output order; document maximum input size.
   ```

   Produce one check per requirement. Do not add deployment work. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare the terminal results against the [review criteria](expected-review.md).
