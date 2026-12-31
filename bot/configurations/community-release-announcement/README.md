<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Release announcement

Draft a release announcement from the supplied list. Paste the source text in the run dialog. Read the answer in `result.summary` under Changes, Validation, Known limits.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual workflow uses the local `qwen3:0.6b` model and needs no tool archive, device or trigger.
2. To adjust the wording, edit the `systemPrompt` for `community-release-announcement-agent` in [bot.json](bot.json). Keep the `summary` output contract. From the repository root, build the configuration in PowerShell using the debug stack's private Python:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython bot/build.py --configuration community-release-announcement --version 1.0.0-community.local.1 --output build/community/release-announcement
   ```

   On Linux and macOS with Python 3.11+ on `PATH`, this `sh` command is equivalent:

   ```sh
   python3 bot/build.py --configuration community-release-announcement --version 1.0.0-community.local.1 --output build/community/release-announcement
   ```

   Use a fresh version after editing a revision you have already imported.
3. Open the generated `olo-profiles-<version>.json` inventory for the version passed to `--version`; for example, `olo-profiles-1.0.0-community.local.1.json`. Under **OLO Orchestration > Bots**, import the `.olo` named by its `filename`. Once the imported model group exists, run the following in the same PowerShell session from the repository root to configure the credential on the same debug installation:

   ```powershell
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-release-announcement`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, then publish. Resolve any reported blockers. See the [run guide](../../../docs/help/run-bots.md) for the console controls and required grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once:

   ```text
   Release draft: added CSV preview; fixed empty input crash; Linux build tested; Windows untested.
   ```

   Separate added and fixed items and preserve the untested Windows status. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare the terminal results against the [review criteria](expected-review.md).
