<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Event brief

Turn event notes into an organizer brief. Paste the source text in the run dialog. Read the answer in `result.summary` under Confirmed, Pending, Organizer checklist.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger.
2. To adjust the wording, edit the `systemPrompt` for `community-event-brief-agent` in [bot.json](bot.json). Keep the `summary` output contract. From the repository root in PowerShell, build the configuration with the debug Python interpreter:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython bot/build.py --configuration community-event-brief --version 1.0.0-community.local.1 --output build/community/event-brief
   ```

   Use a fresh version after editing a revision you have already imported.
3. Open the inventory for the version you built, `olo-profiles-<version>.json` in `build/community/event-brief`, where `<version>` is the value passed to `--version`. Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, run the following in PowerShell from the repository root to configure the credential on the same debug installation:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-event-brief`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Event: community demo, Thursday, online. Speaker confirmed; meeting link pending.
   ```

   Keep the meeting link pending and do not invent a URL or time zone. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare the terminal results against the [review criteria](expected-review.md).
