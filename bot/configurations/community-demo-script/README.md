<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Demonstration script

Draft a short demonstration script from the supplied facts. Paste the source text in the run dialog. Read the answer in `result.summary` under Opening, Steps, Expected observation.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger.
2. To adjust the wording, edit the `systemPrompt` for `community-demo-script-agent` in [bot.json](bot.json). Keep the `summary` output contract. From the repository root, build the configuration in PowerShell using the debug stack's private Python:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython bot/build.py --configuration community-demo-script --version 1.0.0-community.local.1 --output build/community/demo-script
   ```

   Use a fresh version after editing a revision you have already imported.
3. Open the generated `olo-profiles-*.json` inventory in the output directory and check that its `version` field matches the version passed to `--version`. The filename is derived from that version with unsupported characters replaced and a hash suffix added when the version was transformed (for example, `--version 1.0.0+demo.2` writes `olo-profiles-1.0.0-demo.2-9a6f5458.json`). Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, run the following in the same PowerShell session from the repository root to configure the credential on the same debug installation:

   ```powershell
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-demo-script`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Demo goal: import a sample bot, run it with fictional text, inspect result. Audience: first-time users.
   ```

   Keep the demo limited to the supplied steps and do not claim a real run happened. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare the terminal results against the [review criteria](expected-review.md).
