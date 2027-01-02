<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# toolgate CLI

## Purpose

`toolgate` is the single packager behind every Tool SDK (platform-requirements.md §4), and the one command line a tool author needs in any language. Language SDKs turn annotations and types into semantic descriptors; this crate turns descriptors into canonical bytes and digests, builds and checks `.olotool` packages, creates tool projects from starters and drives their builds. It works offline: the canonical schemas come from the contracts crate and the starters are embedded.

`sign`, `upload`, `publish`, `import-openapi` and `add-mcp` arrive in later parts.

## Project commands

| Command | Does |
|---|---|
| `toolgate init <name> [--lang java\|python] [--build gradle\|maven\|python]` | Writes a new tool project from a [starter](starters/README.md) into `./<name>` (or `--dir`). `--id` sets the package id (default `example.<name>`), `--publisher` the publisher, `--sdk-version` the SDK version (default this CLI's), and `--sdk-repo` a repository URL or directory holding the SDK (default the local Maven repository) |
| `toolgate dev [dir]` | Builds the tools and serves them as an MCP server over stdio in development mode, with `toolgate.dev.json`. `--http host:port` serves Streamable HTTP on a loopback address instead |
| `toolgate dev --digests` | Starts the server, asks `server/discover`, and prints each `toolDescriptorDigest` and the `descriptorSetDigest` (runtime-modes.md §3) |
| `toolgate check [dir]` | Compiles, runs the unit tests and every `@Example` in test mode, and fails if `toolgate.dev.json` is tracked by git |
| `toolgate pack [dir] [-o file.olotool]` | Builds the package with the project's build, then validates it and prints its digests |
| `toolgate guide` | Prints the [community guide](../../TOOL-SDK-GUIDE.md) to building tools with the SDK |

`dir` defaults to the current directory. The CLI never compiles code: an adapter per language and build tool ([src/project.rs](src/project.rs)) finds the project by its marker file (`settings.gradle(.kts)`/`build.gradle(.kts)`, `pom.xml`, `pyproject.toml`, `toolgate.json`) and runs that build's own tasks (`toolgateDev`, `check`, `toolgatePackage` for Gradle; `toolgate:dev`, `test`, `package` for Maven; `python -m toolgate dev`, `check`, `pack` for Python; `toolgate-json-sdk dev`, `check`, `pack` for JSON), using `./gradlew` or `./mvnw` when the project has one. See the [Python SDK guide](../python-sdk/README.md) and [JSON SDK guide](../json-sdk/README.md) for the installation and authoring prerequisites those adapters need; `toolgate init` has starters only for Java (Gradle, Maven) and Python ([starters/README.md](starters/README.md)), so a `toolgate.json` project is authored per the JSON SDK guide rather than created by `init`. `--build gradle|maven|python|json` chooses when a directory matches more than one adapter, and anything after `--` goes to the build tool. The build calls back into this binary to pack (`TOOLGATE_CLI`).

For example, from a parent directory of an existing Gradle tool project at the
illustrative path `./orders`, change to the project directory first:

```sh
cd ./orders
toolgate check --build gradle -- --info
```

`--build gradle` is a `toolgate` option and belongs before `--`; `--info`
comes after `--` and is forwarded to Gradle after its usual check arguments.

## Package commands

| Command | Does |
|---|---|
| `toolgate pack <staging-dir> [-o file.olotool]` | Builds a package from a directory holding `toolgate-package.json`, and prints its digests (below) |
| `toolgate validate <file.olotool>` | The archive rules, then the manifest against `PackageManifest` v2, every `toolDescriptorDigest` and `triggerDescriptorDigest`, `descriptorSetDigest`, the `tools/` and `triggers/` files, artifact and runtime references, the ceilings, and the trigger rules of [Trigger architecture](../../docs/architecture/triggers.md): one export namespace for tools and triggers, client triggers on `CLIENT` executors only and with read-only device files, server triggers that use routes, TCP destinations or secrets on `SERVER` only, a POLL interval or a PUSH resync interval, `DROP_*` overflow only for loss-tolerant types with `SKIP_AND_RECORD`, and checkpoints above 16 KiB only with a snapshot capacity |
| `toolgate verify <file.olotool>` | The archive rules only, as every hop runs them (platform-requirements.md §7.6); prints `packageDigest` |
| `toolgate schema <file.olotool \| staging-dir> [--annotations file] [-o file]` | Writes the [tool schema](#tool-schema) (default `<file>.tool-schema.json`, or `tool-schema.json` in the staging directory) |
| `toolgate digest <descriptor.json>...` | `toolDescriptorDigest` of each descriptor, and their `descriptorSetDigest` |
| `toolgate canonical <descriptor.json>` | The canonical bytes (NFC, then RFC 8785) |
| `toolgate equivalent <a.json> <b.json>` | Compares two descriptors under rewrite list 1; exits 1 when they differ |

`toolgate validate <dir>` on a project directory runs `check`.

After packing the Python `hello` starter at version `0.1.0`, run both commands
from the starter directory against the same file.

```sh
toolgate verify build/toolgate/hello-0.1.0.olotool
toolgate validate build/toolgate/hello-0.1.0.olotool
```

`verify` checks the archive rules and prints its package digest.
`validate` also checks the manifest, descriptor digests and package references.

### Descriptor digests versus package digest

These digests identify different things. A `toolDescriptorDigest` identifies the canonical semantic content of one tool descriptor. A `descriptorSetDigest` identifies the sorted set of tool and trigger descriptor digests in a package. A `packageDigest` identifies the exact bytes of the package's `CHECKSUMS.sha256` file.

For example, changing a tool's description changes its semantic descriptor and therefore its `toolDescriptorDigest`. When the changed descriptor is packaged, its checksum entry changes, which changes the `packageDigest`. The values below are illustrative, not output from an actual build:

```text
toolDescriptorDigest = sha256:1111...aaaa
descriptorSetDigest  = sha256:2222...bbbb
packageDigest        = sha256:3333...cccc
```

Use `toolgate digest <descriptor.json>...` to calculate descriptor digests, and `toolgate verify <file.olotool>` to verify a package and print its package digest. See the [descriptor specification](../spec/descriptor/README.md) for the canonicalization and digest definitions.

Exit codes: 0 success, 1 rejected or invalid input (or a failed build), 2 usage.

For example, check an existing package without changing it and branch on the
CLI's exit status. In PowerShell:

```powershell
toolgate validate build/toolgate/hello-0.1.0.olotool
if ($LASTEXITCODE -ne 0) {
    Write-Error "Package validation failed (exit code $LASTEXITCODE)"
    exit $LASTEXITCODE
}
Write-Host "Package validation succeeded"
```

In POSIX shells:

```sh
toolgate validate build/toolgate/hello-0.1.0.olotool
status=$?
if [ "$status" -ne 0 ]; then
    printf 'Package validation failed (exit code %s)\n' "$status" >&2
    exit "$status"
fi
printf 'Package validation succeeded\n'
```

A nonzero exit code is a failure, not a successful validation. Run these
examples from the starter directory and use the actual package path produced
by your build.
To exercise the failure path, substitute a filename that does not exist, such as
`./missing-example.olotool`. Both shell examples then report the nonzero status.

## Packing

The staging directory holds `toolgate-package.json` and the artifacts it lists. `pack`:

1. computes `artifactDigest` and `sizeBytes` for each artifact, `toolDescriptorDigest` for each tool, `triggerDescriptorDigest` for each trigger export and `descriptorSetDigest` over both ([descriptor spec §3](../spec/descriptor/README.md)). A value already present must match, so a stale build fails instead of being overwritten;
2. writes `tools/<tool local name>.json` and `triggers/<trigger name>.json` with each canonical descriptor, and the manifest as canonical JSON plus a newline;
3. copies `marketplace/listing.json`, `marketplace/README.md`, `marketplace/CHANGELOG.md`, `marketplace/icon.png`, `tests/self-tests.json` and `sbom/cyclonedx.json` when present. Nothing else in the directory is packaged;
4. writes `CHECKSUMS.sha256` and a deterministic zip: entries sorted bytewise, stored, dated 1980-01-01, mode 0644;
5. validates its own output.

The same inputs give the same bytes in any directory or machine.

Suppose two builds export `example.hello/hello` with the same descriptor, but the second build contains a different executable. Its `toolDescriptorDigest` can stay `sha256:aaaa…` while its `packageDigest` changes from `sha256:bbbb…` to `sha256:cccc…`. These shortened values are illustrative. To inspect a real archive, run `toolgate validate build/toolgate/hello-0.1.0.olotool` from the Python starter. Compare the digest beside the tool ID with the line labeled `packageDigest`. The [descriptor specification](../spec/descriptor/README.md#1-scope) lists the fields that contribute to the tool digest.

## Tool schema

After packing, `pack` writes `<package>.tool-schema.json` beside the `.olotool` ([src/tool_schema.rs](src/tool_schema.rs)). It holds what a training pipeline needs to teach a model to call the tools: per tool, `toolId`, `name`, `mcpName`, `kind`, `title`, `description`, `useWhen`, `effect`, a flat `parameters` list (`name`, `type`, `description`, `required`, `default`, `enum`, `sensitive`, `constraints`), the full `inputSchema` and `outputSchema`, and `annotations`. Annotations are declared on the tools (`@Training`, `training(...)`, a `"training"` block; see [../spec/authoring/training.md](../spec/authoring/training.md)); the SDK build generates `training/annotations.json` in the staging directory, keyed by tool local name, and `pack` also writes it beside the `.olotool`. A key that names no tool is refused, and so is a file without the `generatedBy` mark or a `training/annotations.json` in a tool project: hints are never written by hand. The file is not packaged, so no digest changes.

For the Python starter generated with `toolgate init hello --lang python --id example.hello`,
pack the project and run `toolgate schema build/toolgate/hello-0.1.0.olotool`
from its directory. These fields are excerpted from the `hello` entry in the
generated `hello-0.1.0.tool-schema.json`:

| Field inside the tool entry | Generated value | Meaning |
|---|---|---|
| `toolId` | `"example.hello/hello"` | Full identifier of this handler. |
| `effect.safety` | `"UNKNOWN"` | The starter leaves its safety classification unspecified. |
| `inputSchema.properties.name.default` | `"World"` | The greeting uses this name when the caller omits it. |
| `outputSchema.required` | `["message"]` | A successful output must contain the greeting’s `message` field. |

## Archive rules

`verify` reads the central directory and checks it before inflating anything. It rejects:
- paths that are absolute, contain `..`, `.`, empty segments, a backslash or a colon, or are not NFC;
- names that are equal exactly, after NFC, or after case folding;
- symlinks, directories and other non-regular entries, and encrypted entries;
- zip64, multi-disk archives, and methods other than stored and deflate;
- bytes before, between or after the entries, and an archive comment;
- more than 4096 entries, an entry over 512 MiB, more than 1 GiB in total, or an entry over 1 MiB with a compression ratio above 100:1;
- a `CHECKSUMS.sha256` that is not canonical, a file it does not list (outside `signatures/`), a listed file that is missing, and a mismatched digest;
- a manifest artifact whose `artifactDigest` or `sizeBytes` differs from the packaged file.

`packageDigest` is `sha256:` plus the SHA-256 of the exact `CHECKSUMS.sha256` bytes, so adding signatures never changes it.

## Starters and adding a language

[starters/README.md](starters/README.md) describes the starter format. A new language adds a starter, its template variables and one adapter; everything else (digests, packing, validation, test mode's exchange format) is already shared.

## Conformance

`cargo test -p toolgate-cli` runs the packager's cases from [contract-descriptor](../conformance/contract-descriptor/): every package archive fixture, the descriptor vectors, the equivalence vectors, the package-digest, artifact-digest, reproducibility, excludes-deployment and includes-semantics cases, and the v2 schema fixtures. [tests/conformance.rs](tests/conformance.rs) lists which test runs which case. [tests/project.rs](tests/project.rs) covers `init` and the adapters; the Java end-to-end run ([java-sdk/e2e/run.sh](../java-sdk/e2e/run.sh)) builds what `init` writes with Gradle and Maven. A case that also targets an SDK or a platform component stays `authored` until those runners pass it too.
