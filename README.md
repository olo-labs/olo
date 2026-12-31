# OLO

[![Artifact Hub: OLO](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo)](https://artifacthub.io/packages/search?repo=olo)
[![Artifact Hub: ToolGate](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo-toolgate)](https://artifacthub.io/packages/search?repo=olo-toolgate)
[![Artifact Hub: Device](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo-device)](https://artifacthub.io/packages/search?repo=olo-device)

Open-source, self-hosted orchestration and governed tool execution for AI agents.

**OLO Orchestration** runs bots with configured agents, models and triggers.
**OLO ToolGate** controls which identities may use which tools, on which devices
and resources. The console provides authoring, access review and execution history.

[Quickstart](#quickstart) · [Contribute](#contribute) ·
[Documentation](docs/README.md) · [Architecture](ARCHITECTURE.md) ·
[Tool SDK](TOOL-SDK-GUIDE.md) · [Security](SECURITY.md)

**Kubernetes:** browse the charts above and follow the
[Helm installation and catalog guide](docs/deployment/helm-catalogs.md).
The badges link to the catalog; they do not certify a deployment or grant runtime access.

**Want to contribute?** [Start with one small change](docs/contributors/good-first-contributions.md):
choose documentation, a Python tool, a Java tool or a text-only bot. The guide
includes ten starter tasks, focused checks and a walkthrough from fork to PR.

**Prefer testing?** [Become an OLO tester](docs/testing/become-an-olo-tester.md):
install with one Docker command, review one page and submit a screenshot with
feedback. No coding or repository checkout is needed.

## Quickstart

**One-click deployment:** [Deploy OLO ToolGate on RepoCloud](https://repocloud.io/details/OLO%20Toolgate/).

**New to Docker or Git?** Use the [beginner bot walkthroughs](bot/README.md#first-time-users-choose-a-bot)
for download links, installation, first login and instructions for each bot.

Use the published-image launcher in
[deploy/docker/quickstart/dev](deploy/docker/quickstart/dev/README.md).
You need Git and Docker with its Linux engine and current Compose support.
Windows startup can install its own private Python runtime; Linux/macOS need
Python 3.11 or newer. Host Java, Node and Rust are not needed to run these images.

On Windows:

```powershell
git clone https://github.com/olo-labs/olo.git
cd olo\deploy\docker\quickstart\dev
.\start.bat
```

On Linux/macOS, from the cloned repository:

```sh
cd deploy/docker/quickstart/dev
sh start.sh
```

### Try the standard demo bots

For a first look, the launcher can install and configure ready-to-use demo bots
for you. No application or bot compilation is needed. It offers a numbered menu
from [bot/AutoConfigure.yaml](bot/AutoConfigure.yaml):

| Choose | Demo | Try it with |
|---|---|---|
| `0` (default) | None: start a blank workspace | Import your own bot later |
| `1` | Interactive summary | Paste a paragraph and get a short summary |
| `2` | Ollama summary | Summarize text with the local model |
| `3` | Multi-agent incident | Ask two agents to assess an incident and prepare a handover |
| `4`–`8` | File and log demos | Watch sample files or logs and inspect the generated results |
| `9` or `10` | Bot hotswap demo A or B | Explore two configurations of the same bot; choose one at a time |

Enter **`2,3` to set up both bots in one run**. The launcher downloads their
verified bundles from the release matching the running application images,
prepares the local models, imports their configuration and publishes each bot
after its readiness checks pass. File/log selections also prepare their local
device, folders and watchers. The local `admin` has live tenant Super Admin
authority to run the demos; other users need their own runtime grants.
Wait for **All selected bots are ready to run**;
a failed dependency stops setup and is not reported as success.

The first local-model setup downloads several GB and can take time. Allow at
least 8 GB of memory for model preparation. Ollama uses Docker NVIDIA GPU access
when available and otherwise uses CPU, which can be slower.

Credentials are requested during setup. Press **Enter** to reuse an existing
credential. OpenRouter is optional standby; the standard local demos do not
need a paid model key. LangSmith, Langfuse and Phoenix tracing are optional.
The local LangGraph service token is provisioned automatically. Secrets stay in
the installation's private custody and never enter bot bundles or the menu file.

You can also start the same setup from the repository root with `bot\start.bat`
on Windows, or `sh bot/start.sh` on Linux/macOS. The
[deployment guide](deploy/docker/quickstart/dev/README.md#choose-demo-bots)
covers unattended selection and standalone bot setup.

1. Open **http://127.0.0.1:18090/console/**.
2. Sign in as `admin`. Read the generated password from
   `credentials/admin/password.txt` inside the launcher directory.
3. Open **Bots**, choose an installed demo and click **Run**. For `2,3`, try:
   “The database connection pool was exhausted. Restarting the pool restored
   service. Summarize the incident and suggest an investigation.”
4. Inspect its result and run history. For file/log bots, use the sample input
   and output instructions in the [bot's guide](bot/README.md#first-time-users-choose-a-bot).
   With `0 None`, import your own `.olo` and complete its readiness checks first.

A fresh installation with `0 None` has no imported bot. Its live tenant Super
Admin has runtime authority; other users receive no runtime grants from startup.
Restarts preserve credentials and data. Use matching image versions or digest
pins; startup refreshes mutable development tags and rejects missing required
image capabilities. Registry availability is not end-to-end qualification.

Continue with [running bots](docs/help/run-bots.md),
[device setup](docs/help/device.md), [models](docs/help/models.md),
[examples](bot/README.md) and [troubleshooting](docs/help/troubleshooting.md).
For source-built development, use [debug/profiled](debug/profiled/README.md).
Production requires [external identity, database, TLS and key custody](docs/deployment/production.md).

## How it works

```mermaid
flowchart LR
    accTitle: Governed tool execution
    accDescr: The caller reaches an approved resource through Gateway and a registered executor. Both Gateway and executor communicate with Control for current authorization, permits and durable evidence.
    caller["Bot / MCP client"] --> gateway["Gateway"]
    gateway --> executor["Registered Tool Host or Device"]
    executor --> resource["Approved resource"]
    gateway <--> control["Control: current authorization,<br/>permits and durable evidence"]
    executor <--> control
```

Control owns authorization and tenant state. Gateway authenticates and routes
requests. Executors check Control-issued authority before protected effects;
they run outside the Control process. A live Super Admin has human runtime
authority throughout its tenant. Ordinary administrator access, device approval
and package installation do not grant tool execution rights.

The local bot installation has three core services: Quickstart (Gateway,
Control, console and SQLite), LangGraph runtime, and Device. Optional model and
collector services are separate. Package executors may create additional containers.

Read the [component map](docs/architecture/component-map.md),
[workflow architecture](docs/architecture/workflows.md),
[trigger architecture](docs/architecture/triggers.md) and
[trust boundaries](docs/architecture/trust-boundaries.md) before changing an interface.

## What OLO supports

Select a capability to open its screenshot-rich explanation and operating guides.

| Capability | What it supports |
|---|---|
| [Bot authoring and portable bundles](docs/media/bots-and-models.md#author-and-transfer-a-bot) | Import/export `.olo` bundles, configure graph/agent references, prepare and publish |
| [Manual and multi-agent runs](docs/media/bots-and-models.md#follow-a-run-from-input-to-result) | Submit input and inspect queued, running and terminal results |
| [Models and agent configuration](docs/media/bots-and-models.md#configure-models-and-agents) | Model groups, agent prompts, routing and workflow mappings |
| [Devices and package delivery](docs/media/devices-and-packages.md#enroll-and-configure-a-device) | Review enrollment, assign device groups and reconcile signed packages |
| [Managed-file triggers](docs/media/devices-and-packages.md#connect-a-trigger-to-a-bot) | Configure package-backed watchers and authorized workflow bindings |
| [Tools, packages and MCP servers](docs/media/tools-and-access.md#register-and-prepare-tools) | Tool catalog, Tool Builder, server packages and governed upstream MCP servers |
| [Group grants and runtime access](docs/media/tools-and-access.md#bind-complete-runtime-access) | Agent/workload identities, execution bindings, resource scopes and policy |
| [Review, approvals and audit](docs/media/audit-and-approvals.md) | Configuration review, pending operations, outcome evidence and audit inspection |
| [Workspace administration](docs/media/administration.md) | Users, teams, roles, identity/delegation, installation settings and custody |
| [Monitoring and tracing](docs/help/observability.md#screenshots) | Workflow traces, Operator Insights and optional collector destinations |
| [Performance and analytics](docs/operations/performance.md#screenshots) | Inspect tool activity and evidence; configure and measure deployment performance |

These guides describe current scope and setup requirements. A screenshot or
demonstration does not qualify every runtime, integration or production topology.

## See it work

**Bot execution:** input, agent execution and the recorded result.

![Bot execution slideshow](docs/media/orchestration-flow.gif)

**Device operation:** registered devices, group assignment and package delivery.

![Device operation slideshow](docs/media/device-flow.gif)

These slideshows show a configured development installation, not fresh-install
defaults or production certification. Additional screenshots, console tours,
monitoring views and videos are in the [media guide](docs/media/README.md).

## Contribute

Contribute a bug fix, tool package, bot example, documentation improvement or
integration. [Choose your first contribution](docs/contributors/good-first-contributions.md)
and follow its fork-to-PR walkthrough. Documentation tasks can start with Git,
an editor and Python; they do not require a running OLO installation.

| Work on | Start here |
|---|---|
| Manual page testing | [Become an OLO tester](docs/testing/become-an-olo-tester.md) |
| Console | [React/TypeScript UI](apps/admin-ui/README.md) |
| Authorization, persistence or API | [Java Control Plane](apps/control-plane/README.md) |
| MCP ingress and routing | [Rust Gateway](apps/gateway/README.md) |
| Devices and execution | [Endpoint Client](apps/endpoint-client/README.md), [Tool Host](apps/tool-host/README.md) |
| Workflow execution | [Python/LangGraph runtime](apps/langgraph-runtime/README.md) |
| A tool or bot | [Tool author guide](TOOL-SDK-GUIDE.md), [bot authoring](docs/help/author-bots.md) |
| Deployment and verification | [Deployment](docs/deployment/README.md), [testing](docs/testing/README.md) |

Application source development needs Java 21, Node 22, Python 3.12+, Docker and the Rust
toolchain pinned in `rust-toolchain.toml`. Use the Gradle wrapper.
The [development guide](docs/development/README.md) lists setup and check-specific dependencies.

```sh
npm ci
python -m pip install -r tools/requirements.txt
python tools/check.py
```

Run component checks as you work; the full repository gate needs the additional
tools and services in the [testing guide](docs/testing/README.md).
Include current operating instructions and actual validation results in your PR.
Contract changes start in `packages/contracts/`; regenerate bindings instead
of editing generated models.

Read [CONTRIBUTING.md](CONTRIBUTING.md), find an
[open contributor issue](https://github.com/olo-labs/olo/issues), or
discuss a larger design before implementation. Unfinished work belongs in
[docs/plans](docs/plans/README.md); current behavior belongs in its owning guide.

## Production and security status

OLO is released for production use. Deploy a stable
[release](https://github.com/olo-labs/olo/releases) with matching component
versions. This branch's [version configuration](version.json) identifies its
development line; development and prerelease builds are labeled separately.
Local examples, imported bundles and image builds do not certify production
availability, containment or exactly-once effects.

Authorization requires current Control authority. Uncertain effects must not be
automatically replayed. Native execution and qualified OCI execution have
different trust boundaries. Consult [security limits](docs/security/zero-trust-boundaries.md),
[containment scope](docs/security/qualified-containment-matrix.md) and the
[production checklist](docs/deployment/production.md) for your deployment.

## Community and license

[Support](SUPPORT.md) · [Report a vulnerability](SECURITY.md) ·
[Code of conduct](CODE_OF_CONDUCT.md) · [Governance](GOVERNANCE.md)

OLO is licensed under [Apache-2.0](LICENSE). See [notices](NOTICE.md) for third-party licensing.
