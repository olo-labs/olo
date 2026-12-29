<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# .NET authoring preview

This preview provides authoring attributes, context and error types, generation-1
descriptors, typed accessors, and Roslyn declaration/call analyzers. It follows the
current Java/Python authoring rules. Standalone and governed execution, transports,
runtime test helpers, tool artifact packaging, CLI starters and Tool Host launchers
remain in [#243](https://github.com/olo-labs/olo/issues/243) and the
[remaining implementation plan](../../docs/plans/sdk-dotnet.md).

Use the .NET 10 LTS SDK pinned in the repository `global.json` (10.0.405, allowing
serviced patches in that feature band); the API and tests target `net10.0`. C# 12 is the authoring
language level. The compiler plugin targets `netstandard2.0`, which is its compiler
host format and does not claim support for older tool runtimes. Package dependencies
are exact pins in `Directory.Packages.props`, with committed NuGet lockfiles. The
SDK package version comes from the repository `VERSION` file.

From the repository root:

```sh
python tools/dotnet/check.py
```

The checker runs a locked restore, tests, a transitive dependency vulnerability
audit and a local NuGet package build. It restores a fresh consumer from that
package in an isolated cache and checks descriptor/accessor generation, rejection
of missing generation settings and wrong getters, and refusal of runtime packaging.
Set `TOOLGATE_DOTNET` to an absolute `dotnet` executable path if it is not on PATH.
Generated evidence stays under ignored `build/dotnet-authoring/`.

For manual use, build a local feed:

```sh
dotnet restore tool-sdk/dotnet-sdk/OloLabs.ToolGate.Sdk.sln --locked-mode
dotnet pack tool-sdk/dotnet-sdk/src/OloLabs.ToolGate.Sdk/OloLabs.ToolGate.Sdk.csproj -c Release -o build/dotnet-feed
```

Reference `OloLabs.ToolGate.Sdk` at the current repository version from this local
feed, keeping nuget.org available for its pinned dependencies. Registry publication
is not part of this preview. In a library project targeting `net10.0`, set
`<ToolGateDescriptorGeneration>1</ToolGateDescriptorGeneration>`. The package carries
the generator/analyzer and exposes the generation property to Roslyn; it has no
default. Follow the [.NET API mapping](../spec/authoring/dotnet.md) for declarations.

The generator embeds canonical descriptors and their digests in the generated
package class and generates typed value accessors. Attributes include reconciliation
for side effects, per-call authorization/resource templates and client device-file
permission declarations. Broker-only auth vault references do not implicitly become
worker secret variables. Unknown enum values and invalid declarations fail the build.
The shared descriptor vectors check byte equality with the Java/Python corpus;
they do not establish execution or governance conformance.

The SDK and its compiler plugin execute with the developer's build privileges. Use
trusted source and dependencies. Analyzer checks are developer feedback and cannot
enforce network isolation or runtime authority. Context/network APIs are interfaces
for future runtime work. Control still owns authorization; declaration metadata does
not grant permission. `<ToolGatePackage>true</ToolGatePackage>` fails explicitly,
because no standalone or governed runtime is implemented here.
