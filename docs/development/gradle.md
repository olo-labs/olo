# Gradle Build

## Purpose

OLO ToolGate uses Gradle Kotlin DSL for Java modules.

## Java Modules

The root build includes the Control Plane application (`:control-plane`), the generated contracts
(`:contracts-java`), the shared libraries (`:package-archive`, `:service-authorization`), the JSON
SDK (`:sdk-json`) and the Java SDK modules (`:sdk-java-api`, `:sdk-java-processor`,
`:sdk-java-protocol`, `:sdk-java-runtime-mcp`, `:sdk-java-testing`, `:sdk-java-build`,
`:sdk-java-gradle-plugin`, `:sdk-java-maven-plugin`, `:sdk-java-conformance-server`).

Run `./gradlew projects` for the authoritative list of every module in the build.

## Requirements

- Java 21.
- No global Gradle installation is required when using `./gradlew`.

Pinned Gradle:

```text
9.7.1
```

## Commands

```bash
./gradlew projects
./gradlew javaCheck
./gradlew build
./gradlew :contracts-java:build
./gradlew :contracts-java:publishToMavenLocal
```

Sonar analysis is an explicit invocation:

```bash
./gradlew --no-configuration-cache sonar
```

Only that task loads the pinned analysis plugin and its configuration from
`gradle/sonar.gradle.kts`. Normal SDK publication, builds and runtime smoke
fixtures do not resolve the Sonar plugin. The analysis workflow still runs
the same task and controls the required quality gate; plugin or analysis
failures remain failures when analysis is requested. Use `sonar --dry-run`
to inspect task configuration without submitting an analysis.

SDK-only fixture builds use explicitly qualified root tasks and configuration
on demand, for example `./gradlew --configure-on-demand :publishJavaSdkLocally`.
An unqualified task selector can configure unrelated subprojects while looking
for matching tasks. The CI SDK stage also applies
`tools/ci/sdk-isolation.init.gradle` to reject application/analysis plugin
requests; Control and analysis builds retain their own plugins and gates.
The trigger matrix uses `:publishJavaGradleSdkLocally`, which publishes the SDK
libraries, contracts and Gradle plugin without building the unused Maven plugin.
The full `:publishJavaSdkLocally` task and the Gradle/Maven SDK end-to-end gate
still include Maven plugin publication and qualification.
The Java SDK end-to-end and Java example scripts use the same root-qualified
task and isolation guard. Their SDK bootstrap does not need the Control Plane's
Quarkus plugin or its BOM; a transient lookup of that unrelated dependency must
not be addressed by replaying tests or changing the pinned Quarkus version.

## Workspace Contracts

### CI dependency reuse

Java jobs use one shared setup,
[java-dependency-cache](../../.github/actions/java-dependency-cache/action.yml),
for restore and save. Each workflow/job has a separate OS/architecture/JDK 21
cache scope. Keys include dependency declarations, lockfiles, wrapper pins and
the cache implementation. Restore first looks for the same dependency hash,
then the previous entry for that job. Each run attempt saves under a new key:
GitHub cache entries are immutable, so a partial first build must not prevent
later attempts from retaining additional downloads. The save invocation uses
the original restore key, even after build-version stamping. Save mode does not
evaluate `hashFiles()` again: generated Docker files may be unreadable to the
runner, and changed build outputs must not affect the original key. Each save
invocation is best effort as a whole, including composite-action configuration,
so a cache failure cannot overturn successful build/test gates.

Gradle stores completed downloads locally as they arrive. CI saves dependency
files, resolution metadata and the custom wrapper's extracted bootstrap after
the job, including after compilation or test failure. Maven SDK end-to-end
checks also retain their isolated third-party Maven repository. Locally built
OLO artifacts, Maven failure markers, Gradle user settings, init scripts,
credentials and project build outputs are excluded. The Maven SDK test still
publishes and tests the current SDK. Pull requests read caches without writing;
selected development-source overlays disable cross-run cache access, and a selected
source SHA different from the workflow SHA cannot publish these caches. Required
same-run dependency checkpoints remain available to selected-source builds.

The trigger SDK producer prepares the first same-run dependency bundle. It also
uses `tools/ci/prepare_java_dependencies.py` to resolve declared classpaths in the
application/SDK root, Java examples, mocked examples, bot tools and registered
Core MCP Java projects. Resolution uses a dedicated task with configuration cache
disabled; it does not execute tests or establish application qualification.

Dependency-heavy Java work then runs in the explicit order `trigger-package-sdk
→ examples → java → core-mcp → scans`. Examples, Java and Core MCP each forward a
completed dependency/bootstrap checkpoint for the next job. The checkpoint's
source commit, Actions run and archive hash must match before importing it.
Coverage and the initial production fixture build consume the last Core MCP
checkpoint. Native runtime tests consume the same built Core MCP packages as the
images, validating the SDK version, artifact hashes and archives before use.
Their Java/Python real-engine assertions remain mandatory.

Consumers first restore their own best-effort cross-run cache, then import the
required same-run checkpoint. These checkpoints contain downloads and bootstrap
files, without project outputs, init scripts or credentials. Missing or changed
checkpoints fail; there is no silent downgrade to an unprepared build. Trigger
package matrix jobs retain their fresh-home, offline checks. Dynamically selected
plugins or classpaths can still require downloads; preparation alone does not
establish that every later Gradle invocation can run offline.

CI caps Gradle workers at two and disables project parallelism for this Java lane
and coverage. Maven artifact collection uses two threads; its HTTP resolver is
configured for two retries, a 60-second initial interval and a five-minute
per-request wait ceiling, honoring server `Retry-After` through the resolver.
These are per-process limits, not a published safe Maven Central request rate.
See the [Maven configuration guide](https://maven.apache.org/guides/mini/guide-configuring-maven.html)
and [HTTP resolver options](https://maven.apache.org/components/resolver-archives/resolver-1.9.22/configuration.html).

All host and Docker seed imports preserve the job's existing resolution
metadata. Each `metadata-*` directory is an opaque binary store: a seed can
initialize an absent directory, but cannot overlay indexes or descriptors into
an existing one. Artifact files and the extracted Gradle bootstrap are copied
only when missing. This keeps previously resolved modules usable and allows
each job's cache to accumulate successful downloads, including when a later
dependency, compilation or test step fails. A partial cache can still need
network access, but importing a smaller seed does not reset its progress.
`tools/ci/gradle_cache_seed.py` applies this policy to host imports and Docker
snapshot staging; the BuildKit restore step follows the same rule for its mount.

The license audit reads release POMs already present in the prepared Gradle
cache. Other successful POM downloads, including parent POMs, are parsed and
atomically persisted immediately under `.dev/dependency-metadata/maven/`.
Later audits re-evaluate license policy against those POMs. HTTP errors and
malformed XML are not cached; mutable SNAPSHOT POMs are fetched anew. A missing
POM or an unacceptable license remains a failed check.

Production CI image assembly imports the required `compiled-java` applications
and JSON SDK distribution from foundation. It selects `CONTROL_SOURCE=control-prebuilt`
and does not run Gradle in Docker. `prod` and `quickstart` are captured separately;
the published-contract validation is also a separate required build context.
Packaging and runtime verification cannot fall back to source compilation.
See [CI ownership](ci-check-ownership.md) for the complete artifact flow.

The opt-in `tools/ci/docker_gradle_cache.py` helper transfers a local source
builder's `/root/.gradle` BuildKit cache mount. Production verification jobs do
not use this helper or a Gradle dependency cache. Its transfer/storage result
does not qualify application artifacts.

GitHub cache uploads happen during explicit save steps, not after each network
request. A cancelled job or lost runner can lose its new downloads. Cold caches,
new dependencies, eviction and upstream rate limits can still fail a build.
Eliminating direct Central requests for cache misses requires an operated
repository proxy; these workflows do not provision one. Hosted cache restore,
artifact handoff and real Docker transfer require qualification in GitHub CI;
local configuration/unit checks alone do not establish that qualification.

Run the shared setup regressions with
`python -m unittest discover -s tests/ci -p test_java_dependency_cache.py -v`.
To exercise real Docker restore/export, including a second export after new
downloads, run this opt-in check with Docker available:

```bash
TOOLGATE_DOCKER_CACHE_TEST=1 python -m unittest discover -s tests/ci -p test_docker_gradle_cache.py -v
```

It uses a separate cache-mount ID and the production builder image; it does not
build or qualify the application images.

To verify incremental reuse with the actual pinned Gradle, set `GRADLE` to its
installed executable and run:

```bash
TOOLGATE_GRADLE_CACHE_TEST=1 GRADLE=/path/to/gradle-9.7.1/bin/gradle python -m unittest discover -s tests/ci -p test_gradle_cache_seed_integration.py -v
```

This test uses a local Maven HTTP fixture. It requires zero repository requests
after importing a smaller seed into a warm cache, then verifies that a new
download survives a later HTTP 429 failure and a subsequent cache restore.
It does not contact Maven Central or qualify application behavior.

### Maven Central resolution recovery

`tools/ci/gradle_build.py` provides the shared recovery used by image builds,
trigger SDK/package checks, Core MCP Java builds, foundation Java commands
and the Java SDK/example bootstrap scripts and coverage collectors.
Each foundation command retains its own directory under `build/ci/gradle/`.
The SDK and example bootstraps use `java-sdk-bootstrap` and
`java-examples-bootstrap` there; the examples job retains these diagnostic logs
even when SDK preparation fails. Test execution remains outside this bootstrap
retry.
The runner permits three attempts total. Verified false-negative metadata uses
5- and 15-second delays and `--refresh-dependencies`. Confirmed HTTP 429 uses
60- and 180-second backoff plus up to five seconds of jitter. A visible
`Retry-After` header increases that delay; a requested wait beyond ten minutes
stops recovery instead of retrying early. Gradle does not always expose response
headers, so absent/invalid headers use the bounded backoff. HTTP 429 takes
priority over missing-marker diagnostics: it neither probes POMs independently
nor refreshes cached dependencies while Central is throttling the runner.
Only dependency-resolution HTTP 429 responses from Maven Central, or missing
metadata whose exact coordinates are independently verified in Central POMs,
qualify. A missing Gradle plugin marker is checked at the configured official
Gradle Plugin Portal: the marker must match the requested plugin ID and version
exactly. Every reported missing coordinate must be verified (at most sixteen).
The POM's artifact, group and version must match; unavailable or invalid metadata
leaves the build failed. No version, lockfile or repository is changed.

Classpath failures before Java compilation or SDK example execution can recover.
Failed test tasks, compiler diagnostics, unrelated failed tasks and exhausted
retries remain failures. Each attempt is retained as `gradle-<attempt>.log` in
the caller's log directory. Core MCP keeps these logs beside its output directory,
outside the packages copied into runtime images. A retry is build recovery;
successful compilation, tests and package validation are still required.
Offline builds fail immediately without metadata probes or retries. The trigger
matrix [prepares and shares its dependency cache](../../tools/triggers/README.md#shared-sdk-preparation)
once per run, then requires offline package checks.

Default:

```bash
./gradlew :control-plane:build
```

uses:

```text
project(":contracts-java")
```

## Simulate Split Repository

First publish contracts locally:

```bash
./gradlew :contracts-java:publishToMavenLocal
```

The Control build defaults `contractsVersion` to the version specified in
`packages/contracts/VERSION`. No explicit version override is needed.

Then:

```bash
./gradlew \
  -PusePublishedContracts=true \
  :control-plane:build
```

The Java modules then resolve:

```text
io.github.olo-labs:toolgate-contracts:<current-version>
```

from Maven Local instead of the workspace project. Replace
`<current-version>` with the version currently specified in
`packages/contracts/VERSION`.

This test proves that repository separation will not require Java source import changes.

## Java coverage and SonarLint

JaCoCo 0.8.16 is applied to every Java module in the root Gradle build.
Running a module's `test` task also generates its coverage report. Run all
Java checks with `./gradlew javaCheck`, or one module with
`./gradlew :contracts-java:jacocoTestReport` (use `gradlew.bat` on Windows).
Reports are written inside each module at
`build/reports/jacoco/test/html/index.html` and
`build/reports/jacoco/test/jacocoTestReport.xml`.
No minimum coverage threshold is enforced.

The Java protocol suite consumes open SSE responses on dedicated reader threads,
including when HTTP headers arrive before its completion callback is attached.
Closing the test server must terminate those readers within five seconds. Its
Finite-response HTTP requests and raw socket reads have deadlines; CI bounds each protocol
test/lifecycle method to one minute and emits started-test names and timeout
thread dumps. A blocked stream therefore fails the component gate without
waiting for the foundation job's outer timeout.

For editor analysis, install the recommended `SonarSource.sonarlint-vscode`
extension from VS Code's Extensions panel. SonarLint is now named SonarQube
for IDE. In IntelliJ IDEA, install SonarQube for IDE from the plugin marketplace.
Local analysis does not require a Sonar server. Connected mode can be configured
in the IDE when a server and project are available; do not commit access tokens.

## Wrapper Bootstrap

`gradlew` for POSIX shells and `gradlew.bat` (which calls `gradle/bootstrap.ps1`) for Windows
bootstrap the pinned Gradle distribution without a checked-in `gradle-wrapper.jar`. Both read the
distribution URL, its SHA-256 and a fallback source from the shared
[wrapper properties](../../gradle/wrapper/gradle-wrapper.properties).

When the cached installation is absent and, on POSIX, `PATH` contains a `gradle` executable that
reports exactly the pinned version, `gradlew` runs that executable directly: it does not download
the distribution, check the archive checksum or try any distribution source. Otherwise the
bootstrap downloads an archive, which is used only when its SHA-256 matches
`distributionSha256Sum`. A mismatch discards the download and the next source is tried; the
bootstrap fails when no source yields the pinned archive. The optional
`TOOLGATE_GRADLE_DIST_URL` mirror is tried first and is held to the same checksum. The verified
archive is unpacked once under `olo-toolgate-bootstrap/gradle-<version>` in the Gradle user home
(`GRADLE_USER_HOME` when set; otherwise `$HOME/.gradle` on POSIX and `%USERPROFILE%\.gradle` on
Windows), and later invocations reuse that installation instead of downloading again.

## PR and main baseline reports

The `Coverage and Sonar summary` workflow runs during admitted branch CI and
manual CI. Its job summary lists per-module and total Java line/branch coverage,
scanner status, and a link to Sonar results when available. HTML/XML reports are
available in the `java-coverage-and-sonar` artifact. Failures are visible but
non-blocking in branch CI. See [CI admission](ci-admission.md) for trigger rules.

After all five collectors succeed, upstream CI sends their aggregate reports to
[Codecov](https://app.codecov.io/gh/olo-labs/olo) using GitHub OIDC. Enable the
repository in Codecov to receive uploads. The coverage job has `id-token: write`
and needs no upload token. The summary reports upload failures and skips. Forks
skip the upload, and failed collectors keep partial reports in the CI artifact.

In GitHub Settings > Secrets and variables > Actions, add:

- Secret `SONAR_TOKEN`: an analysis token for your Sonar project.
- Variable `SONAR_HOST_URL`: your Sonar server URL or Cloud endpoint.
- Variable `SONAR_PROJECT_KEY`: the project key from Sonar.
- Variable `SONAR_ORGANIZATION`: your organization key, for SonarQube Cloud.

Sonar analysis requires the credentials and configuration above. JaCoCo reporting
still runs without them. CI uses SonarScanner for Gradle. The Java report covers
modules in the root build. Independent Java examples have their own test suite.

## Coverage baseline scope

The reporting workflow collects Java (JaCoCo), Rust (cargo-llvm-cov), Python
(coverage.py), UI TypeScript (Vitest), and Node/contract code (c8). Its Java
runner reuses the isolated PostgreSQL fixture and cleans it up even on failure.
The root Java report includes compiled classes from modules without tests;
Python, UI and c8 source includes retain unexecuted files in their denominators.
Collectors continue independently; missing or failed collection is explicitly
incomplete and must not be read as 100% or as a trustworthy whole-repo total.

Download `java-coverage-and-sonar` for reports and `source-inventory.json`.
The Actions summary lists collector status, module completeness and exclusions.
Independent example builds and unsupported shell/probe languages are named
measurement gaps. Tests, fixtures, frozen probe evidence, generated output and
TypeScript declarations are excluded; documentation/configuration are outside
executable coverage. Production/generated contracts that are compiled as part
of Java remain in that report; exclusions never blanket-remove contract code.

Sonar receives Java XML, Python XML and JS/Rust LCOV. It may still analyze
partial results if a collector fails; review the workflow completeness summary.
Sonar source scope explicitly includes the non-Java production trees alongside
the Java subprojects. Paths are rooted at the repository checkout. No new
coverage threshold is enforced; the existing narrow UI check remains unchanged.
