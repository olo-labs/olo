# OLO

[![Artifact Hub: OLO](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo)](https://artifacthub.io/packages/search?repo=olo)
[![Artifact Hub: ToolGate](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo-toolgate)](https://artifacthub.io/packages/search?repo=olo-toolgate)
[![Artifact Hub: Device](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo-device)](https://artifacthub.io/packages/search?repo=olo-device)
[![Test in GitHub Codespaces](https://img.shields.io/badge/Test_in-GitHub_Codespaces-181717?logo=github)](https://codespaces.new/olo-labs/olo?devcontainer_path=.devcontainer%2Ftester%2Fdevcontainer.json)

**Build AI bots. Connect your tools. Follow every run.**

OLO is an open-source, self-hosted workspace for running AI bots and managing
how they use tools. Use the console to configure agents and models, connect
tools and devices, review access, and inspect execution history.

[Try the live demo](https://ololabs.org/demos) · [Test in Codespaces](#test-in-a-disposable-codespace) ·
[Run with Docker](#run-with-docker-no-checkout) ·
[Get started](#quickstart) · [Explore capabilities](#what-olo-supports) ·
[See bot and device demos](#see-it-work) · [Documentation](docs/README.md)

**Help test OLO:** [Join the manual-testing discussion](https://github.com/olo-labs/olo/discussions/892)
for available tickets and setup help, or follow the [tester guide](docs/testing/become-an-olo-tester.md).

[![Tools and access slideshow: explore the tool catalog and runtime access in the OLO console](docs/media/console-tools-tour.gif)](docs/media/tools-and-access.md)

*Explore tools and access in the console. [Open the illustrated tools guide](docs/media/tools-and-access.md)
for setup instructions. This slideshow shows a configured development installation;
it does not represent fresh-install defaults or production qualification.*

**Find OLO useful? Give it a ⭐ on GitHub to help others discover the project.**

[**Watch the 30-second incident demo →**](docs/media/flagship-demo.mp4)
See incident input, two-agent progress and a generated handover from saved
development captures. [Captions and transcript](docs/media/README.md#flagship-demo-and-social-preview).

## What would you like to do?

| Your goal | Start here |
|---|---|
| Explore before installing | [Open the live demos](https://ololabs.org/demos) |
| Open a local console without Git | [Download and run one Docker launcher](#run-with-docker-no-checkout) |
| Try a bot with your own text | [Launch OLO](#quickstart), then [run a summary or multi-agent demo](#try-the-standard-demo-bots) |
| Connect tools for your agents | [Explore tools, packages and MCP servers](docs/media/tools-and-access.md#register-and-prepare-tools) |
| Automate work from files or logs | [Explore devices, packages and triggers](docs/media/devices-and-packages.md) |
| Decide who can run which tools | [Configure runtime access](docs/media/tools-and-access.md#bind-complete-runtime-access) |
| Understand a run or review an outcome | [Follow a bot run](docs/media/bots-and-models.md#follow-a-run-from-input-to-result) or [review audit evidence](docs/media/audit-and-approvals.md) |
| Help improve the experience | [Test one console page](docs/testing/become-an-olo-tester.md) or [make your first contribution](docs/contributors/good-first-contributions.md) |

**OLO Orchestration** runs bots with configured agents, models and triggers.
**OLO ToolGate** controls which identities may use which tools, on which devices
and resources. Start with a demo, then use the linked guides to configure your own workspace.

## Quickstart

### Test in a disposable Codespace

[**Start an OLO tester instance →**](https://codespaces.new/olo-labs/olo?devcontainer_path=.devcontainer%2Ftester%2Fdevcontainer.json)

Choose **OLO tester** as the dev container configuration and select **Create
codespace**. A GitHub account with Codespaces access and available quota is
required; no local Docker or language toolchain is needed. The tester profile
downloads the published Quickstart image, starts OLO and waits for its health
check before opening the console in a browser tab. GitHub's web editor still
appears during setup; you do not need to edit code or start services manually.

Sign in as `admin`. In the Codespaces terminal, read the initial password
privately with `docker exec olo-tester cat /data/bootstrap-password`.
If the console tab does not open, use forwarded port **8080** in the **Ports**
tab and append `/console/`. Keep the forwarded port **Private**.

This profile is for console-page testing using the published `dev` image, not
the checked-out PR's application code. Bot runs and device execution need the
[full bot stack](#install-the-full-bot-stack). Record **About → Version** and
**Build**, then follow the [tester guide](docs/testing/become-an-olo-tester.md#test-in-a-disposable-codespace).

**Done testing?** Save your sanitized feedback outside the instance. Open
[Your Codespaces](https://github.com/codespaces), identify this tester instance,
select **… → Delete**, and confirm. Deleting discards its test data and
credentials. Closing a tab or selecting **Stop codespace** retains storage;
it does not destroy the instance. See the tester guide for cleanup and restart
details. The existing [contributor dev container](docs/development/README.md)
remains available for source development.

### Test in GitHub Codespaces

[**Launch a browser environment →**](https://codespaces.new/olo-labs/olo)
No local Java, Rust or Docker installation is needed. The checked-in dev container
installs the toolchains and automatically builds and starts Quickstart, LangGraph
and the local device from the selected checkout. First setup can take several minutes.
Open forwarded port **8080**, append `/console/`, and sign in as `admin`; run
`make dev-password` in the browser terminal to read your generated password.

The source-building link above opens the default branch. To test a PR, select its head branch or use
the [PR testing instructions](docs/development/README.md#test-in-github-codespaces).
A GitHub account with Codespaces access and available quota is required.

### Try the live demo

[**Open the OLO demos page →**](https://ololabs.org/demos)

Choose **Try ready-made tools** for a shared console with no sign-in, or explore
the lab-device demo. The page includes connection instructions and downloadable
agent examples. Demo data resets daily; each demo lists its available actions
and restrictions.

### Run with Docker (no checkout)

For a local console, install and start Docker with its **Linux engine**.
Allow at least **2 CPU cores and 1536 MiB of memory** for the container.
Download the standalone script for your OS into an empty folder:

- **Windows:** [Download the PowerShell launcher](https://raw.githubusercontent.com/olo-labs/olo/main/tools/testing/start-olo-tester.ps1) (save as `start-olo-tester.ps1`).
- **Linux/macOS:** [Download the shell launcher](https://raw.githubusercontent.com/olo-labs/olo/main/tools/testing/start-olo-tester.sh) (save as `start-olo-tester.sh`).

Run the downloaded file from that folder. No Git, repository checkout, Java,
Node or Python is needed.

**Windows — PowerShell 5.1+:**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-olo-tester.ps1
```

**Linux/macOS:**

```sh
sh start-olo-tester.sh
```

The scripts download the published `ololab/olo-toolgate-quickstart:dev` image,
wait for its health check and open [your local console](http://127.0.0.1:18090/console/).
Sign in as `admin`; read the generated password privately with:

```sh
docker exec olo-tester cat /data/bootstrap-password
```

Data persists in `olo-tester-data`. Use `docker stop olo-tester` to stop and
`docker start olo-tester` to resume. Rerunning the script resumes a matching
installation without updating its image or resetting data. The `dev` tag changes;
check **About** for the running version. See the
[standalone setup guide](docs/testing/become-an-olo-tester.md#install-with-one-file-or-docker-command)
for alternate ports, direct Docker commands and troubleshooting.

This single-container setup supports console exploration. Bot runs, package
deployment and device execution need the **full bot stack** below, including
LangGraph and an enrolled Device. Use the
[production guide](docs/deployment/production.md) for production deployment.

### Install the full bot stack

**Kubernetes:** [Browse the Helm installation and catalog guide](docs/deployment/helm-catalogs.md).
Catalog listings do not certify a deployment or grant runtime access.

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
