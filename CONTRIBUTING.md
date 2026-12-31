# Contributing to OLO ToolGate

New here? Start with [one small contribution](docs/contributors/good-first-contributions.md).
Choose documentation, a Python tool, a Java tool or a text-only bot and follow
the fork-to-PR walkthrough. You do not need to understand the entire platform
to fix one issue. For component work, continue with the
[development guide](docs/development/README.md),
[component map](docs/architecture/component-map.md), and component README.

Prefer a no-code contribution? [Become an OLO tester](docs/testing/become-an-olo-tester.md).
Install with one Docker command, choose one available page-testing ticket and
submit screenshots with the feedback template. Installation and GitHub submission
do not require a local repository checkout; source-development setup below is a
separate path.

## Set up and choose work

```sh
git clone https://github.com/olo-labs/olo.git
cd olo
```

Choose the [dev container or native setup](docs/development/README.md) and follow
the verification commands there.
The dev container starts the local source-built stack automatically. On a native
setup, `make dev` starts it; `make stop` retains its data.
Use [good first contributions](docs/contributors/good-first-contributions.md)
or open GitHub issues to choose a focused task.
Discuss large changes in an issue before implementation.

## Design and implementation

- Keep authorization, administration and execution responsibilities within the
  [documented boundaries](ARCHITECTURE.md). Review the design in an issue before changing trust, cryptography, package
  formats, persistence or public contracts; update the owning current architecture guide.
- Put cross-component contracts in `packages/contracts/schemas/` and OpenAPI in
  `packages/contracts/openapi/`. Regenerate bindings through the
  [schema workflow](docs/development/schema-workflow.md).
- Follow the existing component style. Keep changes focused and independently reviewable.
- Preserve [security invariants](docs/security/security-invariants.md). Policy
  errors, unavailable authority, malformed input and invalid signatures must not grant access.
- Keep credentials, private data and local machine state out of examples and logs.

## Before a pull request

- Contributor [fragments](.changes/README.md) are optional and credit actual people.
  Do not add OpenAI, Codex, ChatGPT or other AI-assistant identities as contributors,
  owners or reviewers, and do not invent human attribution for AI-assisted work.
  Describe user-visible changes in `CHANGELOG.md` when appropriate.
- Leave tracked `RELEASE-NOTES.md` files unchanged in pull requests. The release
  process generates current release notes from the versions, changelog and optional
  human-contributor fragments. The PR policy check enforces this boundary.
- Run the relevant [verification commands](docs/testing/README.md), including
  `python tools/check.py` for the full repository check. Java changes also use
  `./gradlew javaCheck` (`gradlew.bat javaCheck` on Windows).
- Add or update tests for changed behavior; cover integration and actual denied
  effects when crossing a trust boundary.
- Update generated contracts and document compatibility or migration impact.
- Update the user/operator guide in the same change. Use the
  [documentation guide](docs/contributors/documentation-guide.md).
- Explain what changed, why, and which checks passed. Identify checks not run.

For security review, examine malformed input, dependency outages, permission
expansion, credential disclosure and signature bypass. An approval or healthy
device must never substitute for current runtime permission.

## Community

Use descriptive commit subjects such as `gateway: reject stale authority` or
`docs: explain device enrollment`. Follow the [Code of Conduct](CODE_OF_CONDUCT.md).
See [Support](SUPPORT.md) for help and [Security](SECURITY.md) for vulnerability reports.
