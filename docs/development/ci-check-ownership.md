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
