<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Import, publish, run and switch OLO bots

Start the [blank Quickstart](../../debug/profiled/README.md), then prepare
[models](models.md) and [a device](device.md). Build an example with `bot/build.bat`
or `bot/build.sh`; outputs go to `bot/bin`. Each `.olo` contains one bot workflow,
its referenced configuration and exact `.olotool` tool/trigger archives. No
README, account/password, private key, model weight or device identity is bundled.

| File you have | Where it goes |
|---|---|
| `interactive-summary-interactive-summary-1.0.0-demo.local.olo` | Select it in **OLO Orchestration > Bots** to import the packaged workflow. The [text-only starter](../../bot/configurations/interactive-summary/README.md) shows how to build it. |
| `hello-0.1.0.olotool` | For a standalone server tool, select it in **Server packages → Upload a package**. Follow the [tool deployment guide](../../TOOL-SDK-GUIDE.md#13-run-it-under-toolgate). |
| [`bot.json`](../../bot/configurations/interactive-summary/bot.json) | Edit this workflow source in the configuration folder, then build a fresh `.olo` for import. See [Author bots](author-bots.md). |

In **OLO Orchestration > Bots**, import `.olo` and select that bot. Resolve every
item in its persistent red bullet list, which refreshes while selected. Stage the immutable revision, then use these actions in order:

| Console action | What it does |
|---|---|
| **Review exact revision** | Record the review for the selected revision. |
| **Provision reviewed packages** | Apply its package requirements. The [text-only starter](../../bot/configurations/interactive-summary/README.md) has no tool packages. |
| **Prepare reviewed graphs** | Prepare the workflow graphs for that revision. |
| **Publish reviewed revision** | Make the ready revision available for runs. Submit a run separately to see its outcome. |

Refresh lifecycle status after external setup.
A disabled Publish button means the reviewed revision is not ready; blockers
explain missing secrets, packages, device state or graph readiness.

Use a published bot's run symbol, enter its README's input and submit. The
dialog shows queued/running/completed state, recorded agent/model/tool/node
progress and the result or failure. Manual execution requires explicit human
workflow and resource grants; administration does not bypass these checks. See
the [all-bot permission and resource matrix](../../bot/PERMISSIONS.md) for every
supplied configuration. Current runtime authority governs every tool/model call. File triggers also run
when their watcher sees a new matching file. Check run observations/results and
the configured output files. Never resend an unknown write outcome blindly.

For example, suppose you paste “The trial starts Monday” into the
[text-only summary bot](../../bot/configurations/interactive-summary/README.md).
Queued and running entries in **Execution progress** tell you the state of the
run. After **Run succeeded**, look in **Result** for `result.summary`, which
might read “Trial starts Monday.” These values are illustrative.

For a text-only multi-agent run, use
[`multiagent-incident`](../../bot/configurations/multiagent-incident/README.md).
Its README supplies the exact incident input. The first agent classifies it;
the second uses the triage plus original incident to write a handover. Both use
local Qwen3. The second agent is explicitly eligible for delegated invocation;
entry eligibility alone does not enable a subsequent graph handoff.

If a [text-only submission](../../bot/configurations/interactive-summary/README.md) loses its connection:

1. Keep its run dialog open. If it shows a run ID and progress stops loading, choose **Resume progress** to read more events for that run.
2. If the dialog says submission status is unknown and has no run ID, choose **Check same submission**. It reuses the original input and submission key so you can recover the run without starting another.

Distinct bot IDs can coexist. `hotswap-demo-a/b` intentionally share
`hotswap-demo`: publishing B replaces that bot's revision. It does not recreate
containers, change users or move A's files. Admitted runs remain pinned to A;
subsequent admissions use B. The other cases use distinct IDs/references.

Export a workflow to transfer its referenced data and exact packages. In a
fresh destination, set secrets, approve/assign its own device and prepare its
folders. Model/network/monitoring settings belong to that installation.
Factory reset clears backend bot/data, leaving the initial Admin ready to
import; it does not promise to erase operator-owned folders, external weights
or cloud telemetry.
