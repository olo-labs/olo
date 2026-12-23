<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Remaining .NET SDK implementation

The [.NET authoring preview](../../tool-sdk/dotnet-sdk/README.md) implements the
[.NET attribute mapping](../../tool-sdk/spec/authoring/dotnet.md).
[#243](https://github.com/olo-labs/olo/issues/243) remains open until execution and
governance qualification is complete.

## Remaining work

- Implement standalone stdio/Streamable HTTP, tasks, request state, verified identity,
  cancellation and deadlines against the current MCP adapter contracts.
- Implement declared configuration access, redaction, route/TCP clients, business-key
  reservations and safe handling of unknown outcomes without automatic replay.
- Implement governed v2 execution with current authority, brokered effects and
  secret handling, using existing Tool Host/device interfaces.
- Add the runtime testing harness, example runner, deterministic tool artifact
  packaging, CLI starter and Tool Host launcher.
- Qualify registry publication, dependency/licensing requirements and supported
  platforms before claiming full SDK support.

## Acceptance criteria

- Execute the shared package, execution and governance conformance corpus.
- Execute an end-to-end governed .NET tool example, including denied effects,
  cancellation, secret redaction, authority loss and uncertain outcomes.
- Prove mode equivalence for descriptor digests, outputs, errors and route calls.
- Publish verified installation/operating requirements and unexecuted acceptance.
