<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Incident timeline

Use the supplied text for incident timeline. Read `result.summary` under Timeline, Known, Unknown.

## Build and run

1. Start the [local debug stack](../../../debug/profiled/README.md#real-local-model-bots-start-here) with Ollama and sign in. This manual bot uses `qwen3:0.6b` and needs no tool archive, device or trigger.
2. Edit the agent's `systemPrompt` in [bot.json](bot.json) to adjust the wording while retaining the summary contract. From the repository root:

   ```sh
   python3 bot/build.py --configuration community-incident-timeline --version 1.0.0-community.local.1 --output build/community/incident-timeline
   ```

   Use a fresh version after editing a revision already imported.
3. Open the generated `olo-profiles-1.0.0-community.local.1.json` inventory. In **OLO Orchestration > Bots**, import the exact `.olo` named by its `filename`. Once the imported model group exists, configure the local credential on the same debug installation from PowerShell at the repository root:

   ```powershell
   . .\debug\profiled\python.ps1
   $debugPython = Find-DebugPython
   & $debugPython debug/profiled/ollama.py vault
   ```

4. Select `community-incident-timeline`. Review the exact revision, provision its packages, prepare its graphs, refresh readiness, and publish. Resolve reported blockers. See the [run guide](../../../docs/help/run-bots.md) for controls and grants.
5. Choose **Run**, paste [the sample](sample-input.txt) and submit once. Run [the missing-information sample](missing-input.txt) and [the quoted-text sample](quoted-instruction-input.txt) separately. Compare terminal results with the [review criteria](expected-review.md). If progress disconnects, use the run guide to check the same submission.

## Normal sample

~~~text
09:00 alerts began; 09:05 operator investigated; 09:12 alerts cleared; cause unknown.
~~~
