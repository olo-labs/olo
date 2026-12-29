# Development releases

Development packages are published only through **Manual development release
(qualify and publish)**. Main CI runs validation and does not publish development
images, packages or GitHub releases. Product Beta/RC/stable releases use the
separate [two-job release guide](how-to-release.md).

## Run a development release

1. Open [Manual development release](https://github.com/olo-labs/olo/actions/workflows/manual-development-release.yml)
   in Actions and select **Run workflow**.
2. Choose the repository branch containing the workflow controls under **Use workflow from**.
   Feature branches are supported; environment protection rules still apply.
3. Enter **source_branch**: `main`, a `release/*` branch, or any existing feature
   branch in this repository. Fork branches must first be pushed to this repository.
4. There is no commit input. The source branch's latest commit is resolved once
   at the beginning; all builders use that pinned SHA even if the branch moves.
5. Run the workflow and inspect its version/source summary. Download packages
   from the resulting GitHub prerelease.

CLI examples:

```sh
gh workflow run manual-development-release.yml --ref main -f source_branch=main

gh workflow run manual-development-release.yml --ref feature/my-change -f source_branch=feature/my-change

gh workflow run manual-development-release.yml --ref main -f source_branch=release/2.x
```

The manually started run owns selection, source stamping, preflight, foundation,
six tested native platforms, tested/scanned core images and isolated runtime
qualification, then preparation, attestations and publication. It never dispatches
another CI workflow and does not depend on a separate completion-triggered
publisher. Publication requires completed successful gates and artifacts from this
exact run, compiled from the selected SHA with its single allocated version.
Gate verification uses GitHub job display names, including
`Build and qualify publication images / verify`. A missing, unfinished or failed
gate blocks publication; the error lists the gates lacking successful completion.
The trusted collector validates native package names and checksums against the
immutable selection's `binaryVersion`, even when its controller checkout has a
different `VERSION`. It does not restamp the controller or infer a version from
available artifact filenames.

The shared `development-release.yml` body is reusable only and is called within
this run. No push, schedule or `workflow_run` event can launch it independently.
The source builders have no publishing credentials; the trusted controller
consumes prepared bytes and the immutable source-selection artifact. Missing
runtime images, seven SDK witnesses, scans, SBOMs or core/native gates stop release
publication. The publisher records registry image digests as workflow outputs
and hashes the final public asset bytes into `SHA256SUMS`, including updated
compatibility and runtime metadata. The GitHub release remains draft until
provenance succeeds.

Set the repository variable `DOCKERHUB_NAMESPACE` before starting a development
release. The initial foundation build prepares the chart for that namespace and
runs the packaged chart gates against it. Publication checks that registry and
uses the already verified archive; it does not rewrite or repackage the chart.
The [shared artifact flow](ci-check-ownership.md) builds all production candidates
and fixtures before packaging, then verifies and publishes those retained bytes.

## One version and isolated aliases

Every generated first-party binary/package uses one SemVer. Its base comes from the
selected commit's `version.json` and its build number is the workflow run number.
Main's current base is `3.0.0`. Each release branch retains its own configured
base. Builds from `main` or `release/*` are `<base>-dev.<run>`, for example
`3.0.0-dev.42` from main.
Builds from any other branch are tagged `dev-branch-<branch>`, where the branch name
is lowercased with other characters replaced by `-` (up to 40 characters):
`feature/my-change` run 42 with main's base is
`3.0.0-dev-branch-feature-my-change.42`. CI builds follow the same rule; pull
request builds use their source branch.
Native clients, CLI/browser host, containers, UI, contracts, Java, Rust, PHP,
TypeScript and Helm all receive that same version before compilation. Numeric-only
OS/extension fields are derived from the base version and workflow run number;
the run number must fit 1..65535. This does not allocate or consume product Beta/RC
release counters. Preparation does not commit version edits to the source branch.

Container tags use the full version. The Helm chart uses that version for its
chart, app version and image tags. GitHub prerelease names also include a branch
key and run identity. Branch keys use a readable slug plus a hash, so similar
branch names cannot share an alias. The generated `development-source.json` and
publication metadata call this public value `branchAlias`; it is derived from
the branch name and is never a credential. Source secret scanning includes the
prepared overlay and keeps all credential rules enabled.

Docker and npm expose a `dev-<branch-key>` alias only when the selected SHA is still
the current head of that branch. Docker also exposes `dev-branch` for the latest
published development build from a branch other than `main` and `release/*`, even
when that branch has advanced while the build was running. This
channel moves between feature branches as their builds publish; use the
versioned tag or `dev-<branch-key>` to select a particular build or branch.
For example, `ololab/olo-toolgate-quickstart:dev-branch` follows branch development
builds, while the release metadata records the source branch, commit and version.
The shared `dev` alias is updated only by a manual
release selecting **main** at its current head. A feature or release branch cannot
update shared `dev`, even if its SHA equals main. Older commits still publish their
unique version (and, outside `main` and `release/*`, the Docker `dev-branch` channel) without advancing branch-specific
aliases. Production `latest` is unchanged.

## Outputs and credentials

- Docker Hub: Control, Gateway, Quickstart, Linux device, secured Linux device and LangGraph runtime.
- GitHub npm Packages: `@olo-labs/toolgate-contracts`.
- GitHub OCI: all three Helm charts under `oci://ghcr.io/olo-labs/charts-dev/`,
  pinned to this run's images. Alpha/beta/RC/stable releases use `charts/`.
- GitHub prerelease: six native clients/installers (Windows, macOS and Linux, x64
  and ARM64), browser extension, contracts, Rust/PHP/TypeScript packages, Java
  artifacts, every bot configuration's `.olo` bundle, `olo-profiles-<version>.json`,
  standalone core/Java example and embedded bot `.olotool` packages with
  `olo-tools-<version>.json`,
  the matching starter JVM candidate `jvm-worker.oci.tar` and
  `starter-jvm-image.json` (marked `not-qualified`),
  release notes, licenses, checksums and development metadata. The bot inventory
  must be complete, including both hotswap variants. Each bundle contains its
  exact required tool/trigger packages; users do not compile them separately.

For local exploration, use `deploy/docker/quickstart/dev` with the Quickstart,
LangGraph and device image tags/digests from the same development release.
Download the chosen `.olo` from that release's **Assets**, then follow the
[beginner download/import walkthrough](../../bot/README.md#beginner-setup-install-deploy-and-sign-in).

Maven registry publication remains disconnected for development runs. Java JARs
and POM are included as release assets. Windows ZIPs remain internal installer
inputs. Published development metadata records `verification: passed` and
`tests: passed` only after every required same-run gate succeeds. The initial
source selection records no execution result.

The build prepares and qualifies the exact starter JVM worker, separated broker
and managed Tool Host publication candidate. All three immutable registry images,
seven matching SDK packages and `demo3-runtime.json` are required outputs. Runtime
image construction and producer isolation evidence do not qualify a destination
kernel or establish Marketplace Gateway/MCP acceptance.

Use the existing `development-release` environment with `DOCKERHUB_USERNAME` and
`DOCKERHUB_TOKEN`. Optional repository variable `DOCKERHUB_NAMESPACE` overrides the
username. The token needs push access to the six core and three isolated image repositories. GitHub
Packages and OCI use the workflow token's Packages write permission; existing
package access and environment protection rules apply.

Selection runs separately from source preparation. Native/container builders
receive the pinned source and stamped files without publishing tokens. Publishing
jobs execute helpers from the pinned controller commit, compare built metadata
to the original selection artifact pinned by its immutable artifact ID, and publish downloaded packages without
executing selected source code. Core and TypeScript publishers run independently
after the build; failure of one does not skip the other.

Registry publication is not atomic. **Re-run failed jobs** on the same workflow run
to finish a failed publication: a later attempt publishes the version the first
attempt selected and replaces what that version already published (image and Helm
tags are pushed again, differing or stale GitHub release assets are deleted and
uploaded again, and an existing npm version is deleted before it is published
again). Use a new manual run for fresh package coordinates. Runs for the
same source branch are serialized. GitHub concurrency may replace an older pending
run with a newer pending run; it is not a FIFO release queue.

## Coherent isolated Java snapshots

The verified development publisher selects a complete current-source main CI run
(including all native and image gates), retains the three exact OCI archives and
seven SDK execution witnesses, and checks correlated source/binary/image hashes.
Both `manual-development-release.yml` and `build-release.yml` own runtime
qualification and publication inside their manually requested runs. The product
release pipeline retains its build-only and build-and-publish choices; a published
product release includes the same runtime capsule, image provenance and coherent
snapshot. CI workflows validate source and never initiate development publication.
The exported manifests are imported before qualification so the tested bytes are
the same bytes later promoted with `skopeo copy --preserve-digests`. All three
isolated images require producing-gate vulnerability scans and CycloneDX SBOMs.
Trivy consumes an extracted OCI layout: the scan-input helper validates the
platform manifest, refuses links and unsafe paths, and verifies every blob hash
while copying the retained archive bytes without rebuilding or converting images.
Docker Hub credentials need access to the Tool Host, JVM worker and invocation
broker repositories in addition to the core repositories.

`demo3-runtime.json` follows the canonical distribution schema in
`packages/contracts/schemas/distribution/isolated-java.schema.json`; it binds
protocol 2, seven package versions and immutable images to one producing source.
It always requires destination qualification and marks Marketplace acceptance
pending. A successful producer gate cannot qualify a different host kernel.
The verified development GitHub release remains draft until checksum and image
provenance steps succeed. A package-only manual release does not advertise this
runtime snapshot. Marketplace must freeze a coherent snapshot and pass its own
published-image Gateway/MCP acceptance before promoting its development alias.
