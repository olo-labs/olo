<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Task completion note

Draft an honest task completion note from supplied facts. Paste the facts in the run dialog. Read the answer in `result.summary` under Changed, Checked, Not checked.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger.
2. To adjust the wording, edit the `systemPrompt` for `community-completion-note-agent` in [bot.json](bot.json). Keep the `summary` output contract. From the repository root, build the configuration:

   ```sh
   python3 bot/build.py --configuration community-completion-note --version 1.0.0-community.local.1 --output build/community/completion-note
   ```

   Use a fresh version after editing a revision you have already imported.
3. Open the generated `olo-profiles-1.0.0-community.local.1.json` inventory. Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, run the following in PowerShell from the repository root to configure the credential on the same debug installation:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-completion-note`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Facts: edited one guide; link check passed; browser preview not done; no runtime changed.
   ```

   Keep the unperformed browser preview under Not checked. Avoid a blanket claim that all checks passed. Run [the missing-fact sample](missing-input.txt) and [the quoted-request sample](quoted-instruction-input.txt) separately. The summary is generated text, so compare the terminal results against the [review criteria](expected-review.md) rather than exact wording. These samples are fictional and do not prove a security guarantee. No external action is performed.
