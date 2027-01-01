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

Alongside the generated bindings, keep the structural contract fixtures and the language round-trip
inventories in step with the schemas. From the repository root, update them and then confirm the
checked-in files still match the canonical schemas:

```sh
python tools/contracts/fixtures.py
python tools/contracts/fixtures.py --check
```

`fixtures.py` maintains structural corpus coverage and the round-trip inventories used by the
language packages; its `--check` mode compares the rendered output with the files on disk and fails
on drift, without writing any files. It only fills in missing structural fixtures and regenerates
the round-trip inventories: the v2 valid corpus at `tests/fixtures/contracts/v2/valid.json` is
hand-written and stays under the owning testing guidance in
[docs/testing/README.md](../testing/README.md). It neither generates every fixture nor proves
runtime permission.

`--check` confirms that the checked-in files match what the script renders; it does not validate a
fixture against the schema it is meant to satisfy. A v1 fixture already present for a definition
that still exists is kept as it is, so a definition that gained a required field passes both
commands while its fixture is stale, and a v1 fixture whose definition no longer exists is dropped.
Run the contract regression tests to check fixture validity:
`python -m unittest discover -s tests/contracts -v` ([docs/testing/README.md](../testing/README.md)).

## Runtime validation

Rust validation prepares one offline registry of the embedded canonical schemas,
then compiles each known model on first use. Each model has a single shared cache
entry, including compilation failures. Unknown names neither allocate entries nor
select external references. A worker's first frame therefore does not compile
unrelated package and administration models inside its invocation deadline.
The full valid/invalid corpus still checks every model; lazy compilation changes
startup work, not the schemas or accepted wire formats.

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
