# Develop ToolGate

OLO is released for production use. See [production and security status](../../README.md#production-and-security-status)
for release selection, deployment requirements and current limitations.

Run commands from the repository root. `make dev` builds and starts the local
contributor stack; `make stop` stops it while retaining data. `make client`
remains a scaffold.

## Test in GitHub Codespaces

[![Test in GitHub Codespaces](https://img.shields.io/badge/Test_in-GitHub_Codespaces-181717?logo=github)](https://codespaces.new/olo-labs/olo)

Use a browser and a GitHub account with Codespaces access and available quota;
no local Java, Rust, Docker or editor installation is needed. The badge opens
the default branch's creation page. Confirm the branch and create the codespace.
The configuration does not impose minimum CPU, memory or storage requirements,
so it does not filter out machine types allowed by your account or organization.
Machine availability does not establish that a source build will fit: startup
and resource capacity still require live qualification. Choose a larger allowed
machine if a build runs out of memory or disk space.

If creation reports **no machine types are available**, check that the selected
branch contains this configuration, then check your account's Codespaces access,
quota/billing and organization machine-type policies. Earlier revisions with
`hostRequirements.storage` set to `64gb` exclude 32 GB machines, including the
2-core and 4-core types. Use a branch containing this fix; an older Git tag still
uses its own configuration. See [minimum specifications](https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/configuring-dev-containers/setting-a-minimum-specification-for-codespace-machines)
and [organization machine policies](https://docs.github.com/en/codespaces/managing-codespaces-for-your-organization/restricting-access-to-machine-types).

For a PR, open its GitHub page and use **Code → Codespaces → Create a codespace**
for its head branch, or navigate to that branch (in the contributor's fork when
applicable) and use **Code → Codespaces** there. Check that the selected revision
contains [the dev container configuration](../../.devcontainer/devcontainer.json).
The [GitHub PR guide](https://docs.github.com/en/codespaces/developing-in-a-codespace/using-github-codespaces-for-pull-requests)
describes the current creation UI. Review the branch before launching: container
lifecycle commands execute its code. Use trusted branches without production secrets.

Wait for dependency setup and the automatic source build/start to finish. This
uses the same Quickstart, LangGraph and device stack as the local dev container,
not a published image that could omit PR changes. First startup can take several
minutes. In the **Ports** panel, open port **8080** in a browser and append
`/console/` to its forwarded address. Keep the forwarded ports **Private**;
GitHub authentication protects private forwarding, and OLO still requires its
own sign-in. Use `admin` and run `make dev-password` in the browser terminal.
Port 8443 is an optional HTTPS API forward, not the console entry point.
See [GitHub's port forwarding guide](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace).

Run `make dev` after source changes and `make dev-check` for the scoped browser
login and Hello World checks described below. Record `git rev-parse HEAD` and
the checks actually performed when reporting PR feedback. Resuming a stopped
codespace runs startup again and retains the installation. Use `make stop` to
stop the stack; stop the codespace through GitHub to stop compute usage. Export
needed evidence before deleting a codespace, which removes its local state.
Codespaces usage and retained storage are subject to GitHub billing/quota rules.

This is a preconfigured environment; this repository change does not enable
GitHub-hosted prebuilds. Maintainers can configure those separately in repository
**Settings → Codespaces → Prebuilds**. GitHub snapshots setup through
`onCreateCommand`/`updateContentCommand`; this configuration installs dependencies
in `postCreateCommand` and starts services in `postStartCommand`, so those steps
still run after restoring a prebuild. See [GitHub's prebuild guide](https://docs.github.com/en/codespaces/prebuilding-your-codespaces/about-github-codespaces-prebuilds).
Hosted Codespaces creation, forwarded-console login and stop/resume still need
live qualification; local configuration checks do not establish those results.

## Local dev container setup

Install Docker with Linux containers and VS Code's Dev Containers extension.
No host Java, Node, Python or Rust installation is needed.

1. Open the cloned repository in VS Code and run **Dev Containers: Reopen in
   Container**. For better performance, use **Dev Containers: Clone Repository
   in Container Volume**, especially on Windows.
2. Wait for dependency installation and the first source build. Setup starts
   Gateway, Control, the console, embedded package registry, LangGraph and the
   local device automatically. First startup downloads and compiles dependencies;
   later starts reuse source-matched images and build caches.
3. Open [the local console](http://127.0.0.1:8080/console/). VS Code also opens
   port 8080 in a browser. Sign in as `admin`; run `make dev-password` in the
   container terminal to show your local password. No `.env` editing is required.

Use the host's native CPU architecture; emulated containers are not supported by
the Docker-in-Docker feature. Ports 8080 and 8443 must be available on the host.
The internal registry uses port 18552 inside the development container.

The configuration in [`.devcontainer`](../../.devcontainer/devcontainer.json)
provides Python 3.12, Node 22, Java 21, Maven, PHP, Helm 3.17.3, native build tools
and Docker with Compose. Creation installs the Rust toolchain and components from
`rust-toolchain.toml`, Python validation requirements, npm workspace dependencies,
Git hooks and Playwright Chromium with its system dependencies, and builds the
TypeScript contracts used by the UI. Initial setup
needs network access and can take several minutes. Failed setup stops with a
nonzero result; fix the reported error and rerun `bash .devcontainer/post-create.sh`
for dependency setup, then `make dev` for service startup. Service startup waits
for Compose health checks and a successful console response before reporting ready.

Docker's storage drive needs space for toolchains, application images and build
caches. If Docker reports `read-only file system` or I/O errors after running out
of space, free host disk space and restart Docker Desktop before retrying
`make dev`. Restarting Docker Desktop interrupts other local containers.

Terminals use a Python virtual environment at `/home/vscode/.venvs/toolgate`;
the container does not reuse a host `.venv`. Prefer a fresh clone in a Linux
filesystem (WSL on Windows) or **Dev Containers: Clone Repository in Container
Volume** for filesystem performance and to avoid sharing native npm/build outputs
with host tools. Run builds and checks inside the container.
Setup adds only the opened checkout to the container user's Git `safe.directory`
list so Git hooks also install on bind mounts with a different reported owner.

The [Docker-in-Docker feature](https://github.com/devcontainers/features/tree/main/src/docker-in-docker)
runs a separate daemon and requires a privileged development container. Use it
only for trusted code on a development machine that permits privileged containers.
Test containers, workspace bind mounts and their published `localhost` ports are
managed inside the development container. Its Docker images and volumes are
separate from the host daemon and persist in feature-managed Docker volumes;
rebuilding the editor container does not reset that state. Do not remove those
volumes if they contain state you need.

The launcher reuses the [source-built installation](../../debug/profiled/README.md)
and its current credential provisioning and ownership checks. Contributor state
and credentials live in ignored `.dev/contributor/`, with separate
`toolgate-contributor` Docker volumes. Startup preserves existing accounts,
credentials and current-schema data; unsupported stores are refused without
conversion or deletion. `make clean` retains `.dev` installations and caches.

The console starts blank. Model-provider credentials, bot import and device
approval remain explicit tasks in the [community guides](../help/README.md).
Startup does not grant runtime access, seed bot effects or replay uncertain runs.
Optional local CI replay tools such as `act` still require the
[local CI setup](local-ci.md).

## Everyday contributor commands

| Task | Command |
|---|---|
| Start, resume, or rebuild changed source | `make dev` |
| Stop services and retain data | `make stop` |
| Show service status | `make dev-status` |
| Follow service logs | `make dev-logs` |
| Display the current local Admin password | `make dev-password` |
| Verify console login and real Java/Python Hello World execution | `make dev-check` |

`make dev-check` first signs into the running console using the saved Admin
password, checks the dashboard and session refresh, then signs out. Browser
evidence is written under ignored `build/devcontainer/`. It then uses the
source-built Quickstart image in a disposable test installation and checks
authentication, reviewed grants, discovery, actual tool
execution, exact retries and live revocation; it leaves the contributor store
unchanged. It does not qualify model-backed bots or wider component acceptance.
Evidence is written under ignored `build/quickstart/hello-world-smoke.json`.
Run the component checks below for the code you change.

After UI/backend/device/runtime edits, run `make dev` to build changed images and
replace affected services while retaining their volumes. The source-built
console remains available on port 8080.

## Native setup prerequisites

Use Java 21, Python 3.12+, Node 22, Docker and the Rust toolchain pinned in
`rust-toolchain.toml`. The Gradle wrapper downloads its pinned distribution.
PHP, Helm and other check-specific tools are described in the
[foundation workflow](foundation.md) and [local CI guide](local-ci.md).

Install Python requirements from `tools/requirements.txt` in a virtual environment.
Run `npm ci` to install workspace packages and the repository's commit hooks.
Browser checks need Playwright Chromium; follow the foundation guide for setup.

## Run and verify

| Task | Command or guide |
|---|---|
| Build and verify Quickstart with disposable fixtures | `python tools/quickstart/check.py --build` |
| Persistent Windows debug installation | `debug/profiled/start.bat`; [debug guide](../../debug/README.md) |
| Published-image local installation | [Community Quickstart](../../deploy/docker/quickstart/dev/README.md) |
| Run an evaluation image and retain its state | [Quickstart Compose](../../deploy/compose/QuickStart/README.md) |
| Full repository checks | `python tools/check.py` (or `make check`) |
| Contract checks | `python tools/check.py --contracts-only` |
| Java checks | `./gradlew javaCheck` or `gradlew.bat javaCheck` |
| UI checks | `npm run ui:check` |
| Documentation structure | `make docs` |
| Inspect CI coverage | `python tools/ci/local.py plan` |
| Replay supported CI jobs | [Local CI](local-ci.md) |

Docker-backed integration checks need their documented dependencies and may build
images. Missing tooling is a failure, not a silently skipped check.

## Find the right guide

- [Repository layout](../architecture/component-map.md) and [component ownership](../architecture/component-map.md)
- [Gradle build](gradle.md), [schema workflow](schema-workflow.md) and [release guide](how-to-release.md)
- [Testing](../testing/README.md) and [debugging](../operations/debugging.md)
- [How to release: two manual jobs](how-to-release.md), [release process](how-to-release.md) and [development releases](development-releases.md)
- [CI ownership](ci-check-ownership.md) and [CI admission](ci-admission.md)
- [Directory membership](../security/enterprise-access-control.md) and [managed roles](../security/user-roles.md)
