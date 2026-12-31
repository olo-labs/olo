<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Workshop feedback

Group anonymous workshop feedback into themes. Paste the source text in the run dialog. Read the answer in `result.summary` under Themes, Counts from supplied feedback, Suggestions.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger. From PowerShell at the repository root, resolve the debug interpreter:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   ```

2. To adjust the wording, edit the `systemPrompt` for `community-workshop-feedback-agent` in [bot.json](bot.json). Keep the `summary` output contract. Build the configuration with the same debug interpreter from the repository root:

   ```powershell
   & $debugPython bot/build.py --configuration community-workshop-feedback --version 1.0.0-community.local.1 --output build/community/workshop-feedback
   ```

   Use a fresh version after editing a revision you have already imported.

3. Open the generated `olo-profiles-1.0.0-community.local.1.json` inventory. Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, configure the credential on the same debug installation:

   ```powershell
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-workshop-feedback`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Feedback: setup too long; examples useful; font too small; useful examples again.
   ```

   Identify the repeated positive example feedback and do not invent respondents or ratings. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare the terminal results against the [review criteria](expected-review.md).
