# ToolGate Tool SDK

Build tools that can run standalone over MCP or be packaged for governed execution.
The Java authoring API, descriptor processor, runtime, build integrations and CLI
are implemented. Java server tools also run through the Tool Host and Gateway;
host isolation and reliable result retry still have unfinished scope.
The Python SDK implements the same authoring, runtime, testing and packaging path;
see [Python SDK](python-sdk/README.md). The private [TypeScript authoring preview](typescript-sdk/README.md) implements declarations, validation and descriptors; runtime and governed execution remain in [#242](https://github.com/olo-labs/olo/issues/242). The [.NET authoring preview](dotnet-sdk/README.md) implements attributes, analyzers and descriptors; execution and full conformance remain in [#243](https://github.com/olo-labs/olo/issues/243).

| Task | Guide |
|---|---|
| Build your first tool | [Tool SDK guide](../TOOL-SDK-GUIDE.md) |
| Java API, runtime and tests | [Java SDK](java-sdk/README.md) |
| Initialize, validate and package | [CLI](cli/README.md) |
| Run server tools | [Tool Host](../apps/tool-host/README.md) |
| Understand the authoring contract | [Specification](spec/README.md) |
| Check required behavior | [Conformance](conformance/README.md) |

Conformance requirements refer to [platform requirement IDs](../docs/contracts/platform-requirements.md)
and the component specifications. Requirements are distinct from passing runtime evidence.
