<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Author an OLO bot

For guided prompt/configuration experiments on an imported bot, use
[Adapt a bot to your use case with monitoring](tune-bots.md).

Copy a folder under `bot/configurations/`. Its sources are:

| File | Purpose |
|---|---|
| `bot.json` | Graph, agent prompts, ordered model groups/deployments and packages |
| `referenced-config.json` | Agents/groups, grants, tools, bindings, extractors and policies |
| `trigger-connections.json` | Logical mappings; destination UIDs resolve during import |
| `package-build.json` | Exact tool/trigger version and source recipe |
| `README.md` | Setup, exact input and output; kept outside `.olo` |

When copying the text-only starter, check each source once:

- In [bot.json](../../bot/configurations/interactive-summary/bot.json), rename the bot-owned IDs and edit the agent prompt.
- In [referenced-config.json](../../bot/configurations/interactive-summary/referenced-config.json), update the matching agent, group and grant references so they resolve to the copy.
- Keep `packages` empty in [package-build.json](../../bot/configurations/interactive-summary/package-build.json) while the bot needs no tool archives.
- Keep the array empty in [trigger-connections.json](../../bot/configurations/interactive-summary/trigger-connections.json) for a manually submitted bot.

Give unrelated bots unique workflow, agent, trigger and referenced resource IDs.
Share a bot ID only for intentional revision replacement. Never put secrets,
Admin accounts, real device membership, model weights, mounts or monitoring in
sources. Every graph tool and trigger needs its exact recipe and declaration.
Factories are installed trusted code; JSON is data, never an import/eval escape.
`olo.json-graph` supports value/agent/model/tool nodes, branches, static parallel
joins and bounded loops.

In [interactive-summary/bot.json](../../bot/configurations/interactive-summary/bot.json), a finish result has one required
field, `summary`: a string from 1 to 4096 characters. `additionalProperties: false`
rejects extra fields. For example, `{"summary":"Ready for review."}` fits that
shape. If you change it, keep the agent definition’s `outputSchema`, the
workflow’s `resultSchema` and its `graph.config.outputSchema` in agreement.
The graph forwards the agent’s result to the workflow output.

Expressions include `$path`, `$literal`, comparison/boolean/add operations and
`$json` (canonical JSON text for a confirmed result). A value node can construct
a messages list, whose `$path` supplies a model node. Model nodes return
decisions as data; agent nodes may execute permitted tool proposals through
OLO ToolGate. Prefer explicit file nodes for reviewed file flows. JSON-only
state and output schemas still apply. Obsolete formats are rejected.

In [interactive-summary](../../bot/configurations/interactive-summary/bot.json),
a manual message such as `"The meeting moved to Friday."` enters the graph at
`/message`. The `summarize` node maps it to the agent’s `text` input:

```json
{"text": {"$path": "/message"}}
```

After that node finishes, the graph’s `output` expression selects its result:

```json
{"$path": "/values/summarize"}
```

That value is the whole object containing the `summary` string.

```powershell
.\bot\build.bat --configuration text-summary
```

```sh
./bot/build.sh --configuration text-summary
```

The builder records source/product/build versions and embedded package hashes
in `bot/bin/olo-profiles-<version>.json` and `SHA256SUMS`. Tools use `.olotool`;
bots use `.olo`. Unused standby models survive packaging but confer no authority.
Test a fresh destination with real effects, denied access, trigger delivery and
revision switching. A schema-valid archive is not execution acceptance.

In a local [interactive-summary](../../bot/configurations/interactive-summary/README.md) build with version
`1.0.0-guide.local.1`, the profile row’s `configuration` is the source folder
name and its `workflowId` is the workflow declared inside it. Both are
`interactive-summary` here. Import the row’s `filename`,
`interactive-summary-interactive-summary-1.0.0-guide.local.1.olo`.
Compare the archive’s SHA-256 with the full `sha256` value in **your** row.
The top-level `sourceCommit` identifies the checkout used for the build.

Continue with [devices](device.md), [models](models.md), [running](run-bots.md)
and the [SDK guide](../../TOOL-SDK-GUIDE.md).

Workflow version IDs include the configuration name and release version, so A/B
variants of one workflow do not alias an immutable version in the same build.
Choose a new `--version` after editing a previously imported configuration;
an existing immutable workflow version cannot be overwritten with different
content. Use the matching `--version` when running the local acceptance helper.

Exercise: rebuild after a prompt edit. Build `interactive-summary` with
`--version 1.0.0-guide.local.1` and import the archive. Then edit the agent
prompt in `bot.json` and build again with `--version 1.0.0-guide.local.2`.
The second build produces a new workflow version ID and a new `.olo` file name
(`interactive-summary-interactive-summary-1.0.0-guide.local.2.olo`). Import that
file as a new revision. Do not rebuild with `local.1` and different bytes, and do
not expect the imported `local.1` revision to change; its immutable content stays
as imported. See [`bot/build.py`](../../bot/build.py) for how the version is
embedded in the workflow version ID and file name. This is a source-derived
walkthrough, not an observed run.
In [the summary profile](../../bot/configurations/interactive-summary/bot.json), `profileId`, the workflow `id` and its
`workflowGroupId` all use `interactive-summary`. Its entry agent
`interactive-summarizer` belongs to `interactive-summary-agents` in
[the referenced configuration](../../bot/configurations/interactive-summary/referenced-config.json). Rename those
bot-owned IDs and their references together in an independent copy. Keep the
provider’s model ID `qwen3:0.6b` when the copy uses the same local model.

Keep shared ToolGate tool IDs in the same primary tool group; independently
owned bot model groups/deployments need distinct IDs. Agent `outputSchema` is
used for finish-result decoding and validation before downstream file nodes.
