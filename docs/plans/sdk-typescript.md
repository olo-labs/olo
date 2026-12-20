<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Remaining TypeScript SDK implementation

The [authoring preview](../../tool-sdk/typescript-sdk/README.md) implements the
[TypeScript declaration mapping](../../tool-sdk/spec/authoring/typescript.md).
[#242](https://github.com/olo-labs/olo/issues/242) remains open until the execution
and governance boundary is qualified.

## Remaining work

- Implement standalone stdio and Streamable HTTP runtimes, request state, tasks,
  identity verification, cancellation and deadlines against the current MCP adapters.
- Implement typed configuration access, redaction, route and TCP clients, business
  key reservations and safe unknown outcomes against the current authoring contracts.
- Implement governed v2 protocol execution with current authority, brokered effects
  and secret handling. Integrate the existing Tool Host and device interfaces.
- Add the testing harness, example runner, reproducible governed artifact build,
  CLI starter and Tool Host launcher. Keep release metadata centrally synchronized.
- Publish installation and operating requirements only after the supported
  execution boundary is verified.

## Acceptance criteria

- Execute the shared declaration, package, execution and governance conformance corpus.
- Execute an end-to-end governed TypeScript tool example, including denied effects,
  secret redaction, cancellation and uncertain outcomes without automatic replay.
- Compare mode-equivalence outputs, error codes, route calls and descriptor digests.
- Document verified Node and platform support and every unexecuted qualification.
