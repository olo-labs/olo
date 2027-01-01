# CI check ownership

`ci.yml` owns automatic validation. `ci-manual.yml` calls the same reusable stages
for explicit operator validation, bypassing admission. In automatic CI, admission and preflight run once;
foundation and scoped diagnostics start after preflight. Within foundation,
dependency-heavy Java work follows `trigger-package-sdk → examples → java →
core-mcp → scans`. Native builds and instrumented coverage wait for foundation;
the six native platforms still run in parallel. The production build waits for
all of them in automatic and manual CI. Foundation and images each run one job per gate group; their final
`foundation / check` and `images / verify` jobs are the release gates and pass only
when every group passed. Main CI does not publish development releases. Manual development
publication selects any source branch; product publication retains its separate
full-test graph. See [development releases](development-releases.md) and
[how to release](how-to-release.md).

In contributor forks outside `olo-labs`, `fork-ci.yml` owns push validation. Its
`preflight`, `build-and-unit-tests` and `native-build-and-unit-tests` jobs call
the same preflight, foundation and client stages, with native tests enabled.
Every caller excludes `olo-labs`, non-forks and branch deletion. These suites
run for all changed paths, alongside the focused contributor checks. Fork CI
does not invoke production image qualification, coverage/Sonar or publishers;
the main ToolGate CI push graph remains excluded from forks.

The focused contributor checks run Java example discovery regressions on every
push before the conditional Java build. These exercise the shared smoke runner's
required-global and caller-identity development fixtures, environment isolation
and startup rejection behavior with stub build tools. The reused foundation
examples job separately builds the real packages and checks their extracted jars;
the fast regressions do not qualify those packages or live upstream services.

The read-only PR contribution check selects the runner's installed JDK 21 and
runs root `help` through `tools/ci/gradle_build.py` with configuration caching
disabled. It configures every root Gradle project, including the Control Plane's
Quarkus plugin, without an SDK-only init script or configuration-on-demand.
Forks run the same check before conditional SDK publication. No dependency cache
is restored by the PR job. The shared runner permits bounded recovery only for
recognized dependency-resolution failures; genuine missing plugin versions still
fail. Logs remain under `build/ci/gradle/contribution-configuration` and in the
job output. The PR job has a 15-minute limit for fresh dependency resolution.
This checks project configuration, not dependency-graph submission or runtime
behavior. GitHub's separate automatic dependency-submission job is managed by
GitHub and can still fail independently on registry or service availability.

The shared Rust gate includes broker diagnostic EOF, overflow and deadline
regressions. Contributor preflight also checks that the Rust unit gate and live
JVM containment gate remain mandatory, including the produced SDK samples.
Those workflow checks prove wiring; the Linux rootless gate supplies containment
evidence.
The shared Python job also builds the business processor and runs its native
Pillow arithmetic and PDFium/Tesseract regressions in a read-only container with
network access disabled. Contributor CI inherits this required gate; ordinary
host unit discovery skips these image-dependent tests.

## macOS child execution and capacity

All macOS stages use the isolated `macos-worker.yml` child workflow.
Foundation's macOS Python SDK stage and both native macOS architectures have
Linux controller jobs. The client workflow keeps one native build/test body:
parent runs select Linux/Windows, and validated child requests select exactly
one macOS target. No build or test step uses blanket error suppression.

The controller accepts only GitHub's explicit hosted-runner acquisition error
on a completed, cancelled macOS job with runner ID zero, an empty runner name
and no steps. That case emits an Actions warning and an `unavailable` receipt
while the parent controller succeeds. The child retains GitHub's cancelled
job status; GitHub may label the child workflow itself `cancelled` or `failure`.
Both aggregate labels are accepted only when the complete job list proves one
capacity-only Mac cancellation and every other job succeeded or was skipped.
Any assigned runner, started step, test/build failure, ordinary
cancellation, missing evidence, API error or observation timeout fails the
parent. Linux and Windows failure handling is unchanged.

Skipped conditional jobs can retain a macOS runner label in GitHub's API. They
do not count as an execution slot, and are accepted as skipped only with no
assigned runner or executed steps. Native build-version materialization uses
an explicit Bash shell on every OS so the parent/child run-number fallback is
identical on Windows, Linux and macOS.

Each request binds the repository, parent run/attempt, controller commit, source
commit, original build/version numbers, requested platform and a unique
correlation ID. Before dispatch, the trusted controller creates a unique
lightweight tag at the exact controller commit:
`refs/tags/ci-macos/<parent-run>/<parent-attempt>/<request-id>`. It reads the tag
back and requires the same ref, commit object type and SHA before dispatching.
Tag creation and dispatch each occur once. An uncertain creation is confirmed
by a read, never another write; an uncertain dispatch is looked up, never replayed.
The tags are retained as dispatch provenance and are never moved or deleted by
the helper. They are controller references, not release tags or publication approval.

GitHub workflow dispatch resolves a branch or tag at dispatch time. Dispatching
through the dedicated tag lets the original branch advance during long-running
foundation checks without changing the child controller. The child validates
that exact dispatch ref, SHA and live parent attempt before scheduling macOS.
The parent verifies the child workflow, tag name, controller commit, correlation
ID and first attempt before accepting results. A moved tag or rerun of the child
is rejected. Native version materialization receives the original source ref
through `config.py --source-ref`; controller tag names never become development
branch version labels. SDK workers likewise retain the original ref environment.

Caller workflows permit `contents: write` for controller tag creation,
`actions: write` for dispatch and cancellation, and
`checks: read` to verify GitHub runner-capacity annotations, including private
repositories. Only
the Linux dispatch controllers use the write permissions to execute controller
code checked out at `github.workflow_sha`. Reusable-workflow caller jobs propagate
the permission ceiling, including the native child's reusable wrapper; actual
native workers, SDK workers and validation jobs explicitly request
read-only repository/Actions permissions; no release secrets are inherited.
The SDK job checks out only the controller commit. Its trusted preparation helper
fetches the validated source and exact-parent development overlay before creating
a separate non-administrator macOS account. Install hooks, tests and wheel builds
run under that UID with a private home/venv and an explicit environment containing
no GitHub or Actions cache tokens. Git authentication is an environment-only
override during controller preparation and is never persisted in the checkout.
The worker enters its private source directory after changing UID; the controller
does not traverse that tree after transferring ownership. The directory path and
build commands are passed as arguments to a fixed shell wrapper, starting from
`/` so both identities can traverse the initial working directory.
The worker cannot write the controller checkout. Cleanup first attempts to remove
only the private UID's launchd user domain, preventing its services from being
relaunched on demand. It then sends one kill signal
and confirms process absence before account deletion; uncertainty fails the job
and retains the account. Its temporary source tree is left for hosted-runner
disposal rather than recursively deleted by a privileged cleanup command.
If process absence remains unconfirmed, bounded process names/states are logged
without arguments or environments; a failed domain removal never excuses a
remaining process. This helper requires macOS `sudo`, `dscl`, `launchctl`, `pkill`,
`pgrep` and `ps`. Its unit tests
cover command/environment construction and cleanup failures; they do not qualify
macOS account access controls. Execute the dispatched SDK job on the hosted
runner after changing this boundary.
Development overlays come only from the bound parent run. Successful native
artifacts are downloaded by exact name from that child, checked for unsafe ZIP
paths and links, staged outside the source tree, and uploaded into the parent
alongside a `macos-child-*` receipt. This is an authenticated, source-bound child
import, not a claim that the original macOS execution occurred in the parent run.

Both current native receipts are required before constructing a public client
bundle. Only targets with a validated capacity-unavailable receipt are omitted;
every other Linux, Windows and available macOS target remains required. The
bundle, Chrome extension, dependent images, Control and Quickstart checks continue.
The client workflow's `ready` output means this validated bundle was uploaded;
`complete` separately records whether both macOS native targets passed. Download
checks verify the served manifest against the staged bundle and exercise each
available target; only the absent macOS browser check is skipped.

Full six-target tenant certification and release publication still require all
macOS native artifacts, and an unavailable macOS SDK stage also suppresses release
promotion. Release verification rejects the successful capacity-warning step;
warning-green CI is incomplete macOS qualification and is not a publishable release.
No previous run's macOS package is substituted. The manifest CLI requires all
three platforms by default; only the receipt-derived `--unavailable-targets` list
permits exact macOS omissions. Checksums, binary architecture checks, installer
matching and public filename restrictions apply to every included artifact.

GitHub must register the child workflow before accepting dispatch. A path-filtered
push of `macos-worker.yml` runs a read-only, Linux-only registration job; validation,
native and SDK jobs are guarded to run only for `workflow_dispatch`. This lets a
new branch register its worker before full CI reaches the controller. Installing
the worker on the default branch also makes it discoverable for dispatch.
Contributors must sync the worker into the branch being tested, enable Actions,
and permit the scoped Actions write token. An inaccessible or unregistered worker
(HTTP 404), denied token or invalid dispatch is a configuration failure with an
explicit diagnostic, not a capacity warning. Explicit rejected dispatches are
not replayed or looked up as uncertain executions.
Controller and child code must resolve to the same commit; rerun a fresh parent
after the controlling branch advances. SDK children have a 30-minute execution
timeout; native children retain 45 minutes. Controllers bound observation to
75 minutes and attempt cancellation of a known child on parent cancellation.
If the parent runner is lost or a dispatch response is unconfirmed, child
execution can persist until its own timeout; it cannot publish a release.

Local regression and configuration checks do not qualify live GitHub dispatch,
runner-capacity behavior or six-platform runtime acceptance. Those require
hosted execution after the worker registration job has run.

| Check | Main owner |
| --- | --- |
| Branch and merged PR title admission | admission |
| Release/version metadata, generated contract bindings | preflight |
| CI regressions, extension protocol/package regressions, staged secret proof | preflight |
| UI generation, source headers, canonical contract fixtures | foundation / python |
| Java checks/builds, PostgreSQL/SQLite unit and enterprise suites | foundation / java |
| Maven JAR/POM/sources/Javadoc, artifact-mode services and missing-dependency rejection | foundation / java |
| Workspace Rust format, unit tests and clippy on Linux x64 | foundation / rust |
| Java SDK Gradle/Maven sample projects and protocol/package effects | foundation / examples |
| TypeScript contract type checks/build/tests, UI types/unit checks and production bundle/SBOM | foundation / ui |
| UI Chromium download/experience checks | foundation / browser |
| Configured core MCP packages, Python SDK against the built CLI, SDK worker tests | foundation / core-mcp |
| PHP fixtures/lint; shared Helm lint and every component install/upgrade/negative/schema variant | foundation / python |
| Source dependency, license and secret scans, actionlint | foundation / scans |
| Client native test/clippy on the other five OS/architecture contexts | clients |
| All six native builds, OS service lifetime, packaging, installer compile/smoke | clients |
| Linux x64 managed interpreter provisioning and OCI isolation | clients |
| Canonical public client/installer manifests and extension packaging | clients public-bundle |
| Composed Quickstart boot, browser/effect flow, persistence, SQLite and PostgreSQL modes; Quickstart Python unit/security suite | images / quickstart |
| Production Control replicas/races/custody/shutdown, real PostgreSQL quarantine restore, native client downloads | images / control |
| Production Gateway delegated effects, headers/container proof and benchmark | images / gateway |
| Linux device enrollment/tools/health/container proof | images / device, images / secured-device |
| LangChain native smoke on the device image | images / langchain |
| Standalone LangGraph worker/listener image, dependency smoke, vulnerability scan and SBOM | images / langgraph-runtime |
| Production binaries, profile-specific applications, image candidates and runtime fixtures | foundation, clients, images / build |
| Immutable production image archives and fixture handoff | images / package |
| Every production image vulnerability scan, SBOM and checksum | images (the job that verifies the image) |
| Raw contract/Java/Helm release assets, source release SBOM and asset checksums | foundation / check |
| Packaged Helm metadata/license/example rendering and Kubernetes schemas | foundation / check; product publisher rechecks archive contents |
| Prepared source/version verification and product registry publication | Build and release binaries |
| Versioned Helm OCI, all production GHCR image attestations, native/source/image asset provenance | Build and release binaries |
| Pinned branch/SHA development packages and isolated Docker/npm aliases | Manual development release |
| Artifact Hub repository ownership metadata after public chart publication | Publish Artifact Hub repository metadata (manual, production-release environment) |

Foundation builds the UI once, in its `ui` job. The browser, Java and core MCP
jobs consume that artifact. Java captures the checked production Quarkus
application before the separate published-contract proof, then builds and
captures the distinct `quickstart` profile. Its `compiled-java` tar preserves
both applications and the JSON SDK distribution. The examples job retains the
built SDK repository, and its checked tool archives supply the image catalog.
The initial trigger SDK producer also resolves declared application, SDK, example,
bot and Core MCP Java classpaths without executing their tests. The existing
offline trigger matrix preparation and all actual qualification gates remain.
Each Java job forwards its completed dependency cache to the next one, with a
source/run receipt and archive hash. Coverage and initial image fixture compilation
consume the last Core MCP checkpoint. Native runtime qualification validates and
uses the actual built Core MCP packages instead of building them again. All
cross-run Java download caches use the [common cache setup](gradle.md#ci-dependency-reuse);
each job retains additional downloads, including after failed checks.
`images / build` imports these required same-run outputs. One musl release build
supplies Gateway, Tool Host and CLI to every production image. This job also
prepares the registry, Python environments, all six production image candidates,
the LangGraph verification extension, LangChain images/packages, the Quickstart
starter and the executable Gateway benchmark. All compilation, fixture builds
and dependency resolution for these candidates finish in this phase. A cold
build requires reachable declared repositories; caches only reduce downloads.

`images / package` validates the source/version receipt and file hashes, loads
the retained candidates, checks their image config IDs and archives each image.
It does not compile, resolve build dependencies or invoke a Docker build. Fixture
permissions are preserved in a tar created before the first Actions upload.

Every runtime gate depends on packaging and loads those exact archives. The
Quickstart, Control, Gateway, device, secured device and LangGraph gates retain
their original runtime, browser, database, effect, security, vulnerability and
SBOM checks. LangChain uses Compose `up --no-build` for services and an
agent override (`examples/langchain/compose.ci.yaml`) that removes its build
configuration and forbids pulls for `run --pull never`. A missing agent image
fails instead of building or pulling a replacement. Smoke
helpers use `TOOLGATE_ARTIFACT_ONLY=1` and reject missing prepared outputs instead
of rebuilding them. Tests of governed runtime package/container creation still
exercise the product's real effects; they do not recompile release binaries.
The final image gate requires build, package and every verification job to
succeed. `run_tests: false` is rejected. Publication consumes the checked
archives/packages and does not rebuild them.

Standalone local Docker commands can explicitly build source. CI selects the
precompiled Dockerfile stages, which fail when their required inputs are absent.
The receipts describe same-run material identity; they do not authenticate
arbitrary artifacts from another run or establish runtime qualification.

The same test on another OS/architecture, with published contracts, another
database mode or another production binary is a distinct context and remains.
Prepared product releases use the shared validation bodies in their own complete graph.
Product `build-only` runs all gates and retains the verified bundle without
publishing it.
Legacy component workflows remain callable but are absent from the main call
graph, so their old job bodies do not repeat main checks.
