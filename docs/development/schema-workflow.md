# Schema and Shared Contract Workflow

## Purpose

Keep every ToolGate component aligned on one canonical cross-language contract set.

## Source of Truth

```text
packages/contracts/
  schemas/
  openapi/
  events/
```

## Bindings

Generated/publishable packages:

```text
packages/contracts/rust
packages/contracts/java
packages/contracts/typescript
packages/contracts/php
```

## Workflow

```mermaid
flowchart TD
    accTitle: Schema and shared contract workflow
    accDescr: Edit the canonical contract, generate bindings, format, compile every language package, run the current-format and obsolete-input rejection tests, and let CI verify there is no generated drift.
    edit["Edit canonical contract"] --> generate["Generate bindings"]
    generate --> format["Format"]
    format --> compile["Compile every language package"]
    compile --> tests["Current-format and obsolete-input rejection tests"]
    tests --> ci["CI verifies no generated drift"]
```

Generated bindings should be checked in. From the repository root, regenerate them and then confirm
the checked-in files still match the canonical schemas:

```sh
python tools/contracts/generate.py
python tools/contracts/generate.py --check
```

`--check` compares the rendered output with the files on disk and fails on drift, including stale
generated files that have no canonical source. It only reports: it does not regenerate files.

## Dependency Rule

Within the monorepo use workspace/local package resolution.

After repository separation use published SemVer packages.

Do not change application import names during the split.

See:

- [Shared contracts](../../packages/contracts/README.md)
- [Release operator guide](how-to-release.md)

## Published package identities

| Language | Package |
|---|---|
| Rust | `olo-toolgate-contracts` |
| Java | `io.github.olo-labs:toolgate-contracts` |
| TypeScript | `@olo-labs/toolgate-contracts` |
| PHP | `olo-labs/toolgate-contracts` |

Use the checked-in schema and generator subset, not a parallel handwritten wire
model. Product versions come from `version.json`; wire-schema versions identify
contracts, not deployment compatibility windows. Keep canonical schemas, generated
bindings, fixtures and language round-trip checks in the same change.
