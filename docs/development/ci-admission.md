# Branch CI and RC admission

**ToolGate CI** (`ci.yml`) is the automatic branch-push validation entry point for the upstream repository.
It does not publish development packages. Admission runs once, then preflight,
foundation, six native platform builds and production image checks retain their
existing validation gates. See [check ownership](ci-check-ownership.md).

**Contributor CI** (`fork-ci.yml`) runs in forks outside the `olo-labs` account
with GitHub Actions enabled. Every job explicitly excludes the `olo-labs` owner,
non-fork repositories and branch deletions.
Each branch push checks source headers, npm licenses, obvious secrets, Markdown
links and the generated bot permission guide. Changes to Java examples, the SDK,
contracts or Gradle build files also run the Java example suite. When the previous
commit is unavailable, the workflow runs that suite as well. A newer push cancels
the previous run on that branch. This workflow uses a read-only token and runs
on GitHub-hosted runners. The upstream PR policy still runs on PR updates.

Every branch push also starts `preflight`, `build-and-unit-tests` and
`native-build-and-unit-tests`, regardless of which files changed. These jobs
reuse the current preflight, foundation and client workflows. Preflight checks
metadata, generated contracts, CI regressions and extension packages. Foundation
builds and tests Java, Rust, TypeScript/UI, Python, .NET, PHP, trigger packages
and configured core MCP packages, including its existing browser, database and
scan gates. Native checks run the existing six OS/architecture builds with
`run_tests: true`. Foundation waits for preflight; native checks consume the
completed foundation artifacts. Failed suites fail the workflow.

This graph uses no inherited or upstream secrets, publishes no registry packages,
and does not call the production image qualification or coverage/Sonar workflows.
It exercises the repository's existing build/test suites; it does not establish
complete production or end-to-end qualification. The separate ToolGate CI push
pipeline remains excluded from forks so these suites run once per push.

Contributors must sync these workflow files into the branch they push. Local
commits start CI when pushed to GitHub; a push with multiple commits checks the
pushed revision. Fork main needs no `RC:` title or repository variable.

Automatic CI needs no repository variable. To pause it, disable the relevant
workflow in GitHub Actions. On upstream main the merged PR title must start
with the exact, case-sensitive prefix `RC:`.

macOS stages run in isolated child workflows. Confirmed failure to acquire a
hosted macOS runner produces a parent warning-success; failures after assignment
remain failures. Missing macOS qualification prevents a complete client bundle
and release promotion. Push the worker workflow to run its Linux-only registration job before dispatch,
or install it on the default branch; keep the tested branch in sync. See the [shared capacity policy and trust
boundary](ci-check-ownership.md#macos-child-execution-and-capacity), which applies
to Contributor CI, automatic/manual ToolGate CI and release callers.

- Main push: the commit-to-PR API finds the merged PR for the exact pushed commit
  and checks its title. Merge, squash and rebase commits use the same rule; the
  commit message is not checked. A direct push without a merged PR is not admitted.
- Manual CI dispatch: the same merged-PR title check applies to the selected main
  commit. Other branch pushes and manual dispatches run checks without a merged PR.
  There is no comment input or override in this workflow.
- **ToolGate CI - Manual** (`ci-manual.yml`) is an explicit dispatch-only entry point.
  It bypasses RC title admission while running the same
  preflight, foundation, native and image checks. Select the source branch in
  **Run workflow**; this entry point does not publish artifacts to registries.
- Pull requests, comments and version tags do not trigger CI. A merge's push
  triggers one run, avoiding a duplicate pull-request run.
  Product releases use the separate [two manual jobs](how-to-release.md), with
  their own immutable-source selection and complete validation gates.
- Reusable component workflows have no independent automatic triggers. Compatibility
  admission/tag helpers remain callable but are outside main's publication graph.

When admission rejects the ref, all dependent build jobs are skipped.
Main push/dispatch events use a short admission job to look up the PR;
lookup errors fail closed. This needs `GITHUB_TOKEN` with Pull requests read.
Every reusable caller must grant the scopes requested by its called workflow;
omitted scopes in a job-level permission map become `none`. Ownership tests
validate these permissions before hosted execution.

[Manual development release](development-releases.md#run-a-development-release)
is explicitly dispatched using workflow controls from any repository branch. Its
only input, `source_branch`, accepts any repository branch and pins its latest
commit once. It does not require `RC:` or enable automatic CI. It builds
and publishes without tests, scans or CI verification; compilation and packaging
checks still apply. Main CI never invokes its publisher.

These changes take effect on branches containing the updated workflow files. Existing runs are not
stopped. Local `debug/profiled/start.bat` remains usable while CI is paused and does not
commit or push.
