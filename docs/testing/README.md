# Testing and verification

Want to help test one page? [Become an OLO tester](become-an-olo-tester.md) for
a one-command Docker installation, available tickets, a feedback template and
an example submission. No local repository checkout is needed for that path.

Run checks for the behavior you change, then the required repository/CI gates.
Use the [local CI runner](../development/local-ci.md) to inspect workflows and
replay supported jobs. It reports coverage gaps explicitly.

In CI, the Control Plane test tasks log each test as it starts and stop at the
first failure. JUnit gives each test and lifecycle method six minutes by default,
so a stalled test can fail with its name and stack trace. The Java workflow step
also has a 35-minute cap for stalls outside JUnit.

PostgreSQL enterprise fixtures drop their owned databases only after runtime
connections close, waiting up to five seconds for server-side backend exit.
They do not force termination or give the migration role process-signalling
privileges. Other SQL errors and connections still present after that bound
fail cleanup.

The production Gateway image smoke test (`python tools/gateway/container.py`)
checks that password replacement invalidates a captured delegated session even
after grants and delegation are approved. It then reloads a credential with the
current human session epoch and checks discovery, execution and delegation
revocation. It also qualifies offline SQLite backup and restore. The backup
check inspects containers listed for the source volume to confirm they have
stopped. Docker can briefly list a stopped container as running.

| Scope | Entry point |
|---|---|
| Full repository | `python tools/check.py` |
| Shared Python/current Quickstart/contract/PHP/Helm gate | `python tools/check.py --ci-common --ci-part python` |
| Contract generation and fixtures | `python tools/contracts/generate.py --check`; `python tools/contracts/fixtures.py --check` |
| Contract regression tests | `python -m unittest discover -s tests/contracts -v` |
| Java modules | `./gradlew javaCheck` or `gradlew.bat javaCheck` |
| Rust workspace | `cargo test --workspace --locked` |
| Console | `npm run ui:check`; [UI verification](../../apps/admin-ui/README.md) |
| Quickstart and real enrollment/effects | `python tools/quickstart/check.py --build` |
| Enterprise acceptance | `python tools/enterprise/finish.py`; [scope and limits](../enterprise-access-control/README.md) |
| TypeScript authoring preview | `npm ci --ignore-scripts`; `npm run sdk:check` (descriptor checks only; runtime qualification remains #242) |
| .NET authoring preview | `python tools/dotnet/check.py` (.NET 10 SDK; descriptors and local NuGet consumption only) |
| SDK conformance | [Cases and runner contract](../../tool-sdk/conformance/README.md) |
| Performance | [Gateway methodology](../gateway/performance.md) |
| Release checks and scans | [Release process](../development/how-to-release.md) |
| Production artifact handoff, tamper rejection and phase boundaries | `python -m unittest discover -s tests/ci -p test_production_build.py -v` |
| Java request pressure, checkpoint integrity and retry boundaries | `python -m unittest discover -s tests/ci -p test_java_dependency_pressure.py -v` |
| Zero Trust diagnostic scorecard | [Runner, nonzero results and CI publication](zero-trust-scorecard.md) |
| Documentation | `make docs` or [documentation checks and Python fallback](../contributors/documentation-guide.md) |
| OLO Helm topology, unique device volumes, router boundaries and publication archives | `python -m unittest discover -s tests/ci -p test_olo_chart.py -v` (requires Helm) |

Use deterministic fixtures for unit tests and real service boundaries for
integration/E2E checks. Run persistence changes against SQLite and PostgreSQL.
Release identity, packaging or publishing changes require both the complete
`tests/ci` suite and the shared Python foundation gate above, with Helm installed.
Publisher callers and fresh-runner fixtures must carry the full current release
identity and all required chart archives. Do not disable archive validation to
repair an incomplete fixture. A passing metadata preflight alone does not verify
the contract, runtime or package stages.
Marketplace catalog and package-upload rejection fixtures derive an unsupported
contract major from the current build, so a release version change cannot make
the negative fixture supported. These checks require no previous-version support.
Catalog selection fixtures use the current product version and later patch
versions for delisted and unsupported entries.
Trigger security-delta fixtures advance their clock between chronological uploads.
Security-delta comparisons order equal upload timestamps by package digest. A digest
includes SDK/build metadata and cannot stand in for the fixture's intended chronology.
Sonar's PL/SQL mapping is restricted to Oracle-specific file suffixes. This
repository's .sql files use PostgreSQL and SQLite semantics, including SQLite
empty strings; the executable engine/schema tests verify those dialects.
Sonar's separate automatic-analysis service may ignore Gradle scanner settings.
Fresh SQLite schemas use native TEXT types and explicit typed byte-length
namespace checks, including Unicode, NUL and binary-value rejection coverage.
Backward-format preservation is not required for the current breaking build;
current initialization, denial behavior and containment checks remain required.
The [foundation guide](../development/foundation.md) lists required tools and
container-backed checks; dependencies that are missing must be reported.

## Security-sensitive changes

The reusable [CodeQL workflow](../../.github/workflows/codeql.yml), called after
preflight by the admitted CI pipeline, scans Actions, C#,
Java/Kotlin, JavaScript/TypeScript, Python and Rust with `security-extended`.
Java uses manual compilation through the checksum-pinned repository Gradle,
including the root build, Java examples, mocked tools and bot tools. It disables
Gradle build/configuration caches and reruns compilation so extraction observes
the compiler. Copyable standalone community examples and starter templates are
not compiled by that Java job. Other languages use buildless extraction.
Keep GitHub default setup unconfigured when using this advanced workflow.
Verify a fresh hosted analysis before treating an older warning as resolved;
local compilation and structural workflow checks do not qualify CodeQL results.

On Windows, `python tools/check.py` preserves indexed injected Git configuration
in Git's quoted parameter form before launching child gates. This retains empty
credential-helper resets across `unittest.mock.patch.dict(os.environ)`, whose
Windows C-runtime restore otherwise deletes empty values. Configuration order
and command-line overrides are preserved; configuration values are not logged.
The Linux Docker-socket symlink test runs on Linux, not privileged Windows.
Knowledge qualification link-rejection fixtures skip only when Windows denies
symbolic-link creation privilege; content-digest checks remain independent.
Execute the link-rejection cases on Linux to verify the actual filesystem boundary.
The operator-listener mTLS custody fixture likewise requires a POSIX filesystem;
its filesystem permissions are qualified on Linux rather than emulated on Windows.
The Gradle log relay emits UTF-8 even when Windows' redirected console defaults
to a legacy encoding.

Audit pagination is bounded at the storage entry point before computing
the look-ahead row. Store tests reject negative cursors and page sizes outside
1–10,000, including integer extremes, and retain valid empty-page behavior.
The HTTP service retains its narrower 1–100 limit; the bounded store also serves
internal audit readers.

Prove denied effects as well as successful responses. Cover malformed input,
forged identity, cross-tenant access, replay, expired or revoked authority,
resource traversal, SSRF, secret leakage and invalid signatures.

For devices, cover independent enablement and approval, timed/unlimited approval,
stable revision checks during check-in, exact-key recovery, irreversible revocation
and restart. HTTP 423 suspension must preserve identity without granting access.
For execution, cover crash/retry, duplicate admission, stale fences and unknown
outcomes. Health and deployment state never replace authorization.

## Enterprise acceptance

`python tools/enterprise/finish.py` runs the integrated gates and retains their
logs and source fingerprints under `build/enterprise/finish/`. `--only NAME`
reruns one gate; a partial report never establishes complete acceptance.

`python tools/enterprise/acceptance.py --require-complete` maps 80 use cases and
16 additional acceptance cases to named tests and fresh browser/Gateway evidence.
It writes `build/enterprise/acceptance.json` and fails when evidence is missing,
failed or skipped. Run the producing gates first; the acceptance command does not
execute those tests. Keep these reports as CI/release artifacts, rather than
checking generated progress tables into source control.

## Evidence

Record the source revision, command, environment and result. Keep generated logs
under ignored build output. A conformance case marked `authored` is a requirement,
not a passing test. Historical compatibility records and enterprise evidence
remain useful only with their recorded scope and limitations.

## Actual knowledge target qualification

After checking out the coordinated target feature branch, run this from the repository root,
replacing the two placeholder paths with the local olo-knowledge checkout and the Gradle 8.12
executable:

```sh
python tools/security/knowledge.py \
  --knowledge-source /path/to/olo-mono/olo-knowledge \
  --gradle /path/to/gradle-8.12/bin/gradle
```

It publishes this SDK and runs real PostgreSQL/TLS/vector/corpus
component qualification, retaining source/SDK-bound evidence under
build/security/knowledge/conformance.json. The component uses scripted Control;
full-stack and production SLO acceptance remain separate. The --verify-only mode
checks previously executed evidence against current component/verifier source and
the exact published SDK artifact, and refuses stale or skipped evidence.


The shared Python group runs the current Quickstart security/restore unit suite
in both local and CI verification. CI invokes the shared command once and keeps
it mandatory. Contract-only mode omits runtime fixture tests. Current-format
restore and crash recovery remain required; preserving older database or wire
formats is not a quality-gate requirement for this fresh breaking build.
