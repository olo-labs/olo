<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# TypeScript authoring preview

This workspace implements declarations, static source validation and generation-1
semantic descriptors. It is private and is not published to npm. Runtime execution,
MCP transports, testing harnesses, governed packaging, the Tool Host launcher and
CLI starters remain tracked in [#242](https://github.com/olo-labs/olo/issues/242)
and the [remaining implementation plan](../../docs/plans/sdk-typescript.md).

Use Node 22 or newer and the repository's pinned TypeScript 5.9.3, esbuild 0.28.2
and Zod 4.6.7. From the repository root:

```sh
npm ci --ignore-scripts
npm run sdk:check
node tool-sdk/typescript-sdk/sdk/bin/toolgate-ts.cjs check tool-sdk/typescript-sdk/sdk/test/fixtures/orders
node tool-sdk/typescript-sdk/sdk/bin/toolgate-ts.cjs describe tool-sdk/typescript-sdk/sdk/test/fixtures/orders
```

`check` validates declarations and writes `.toolgate/descriptors.json` in the
project. `describe` prints the descriptor document, including tool and descriptor
set digests. Both require `package.json` with a SemVer `version` and
`"toolgate": { "descriptorGeneration": 1 }`, and scan exported declarations in
`src/`. The fixtures above are complete example projects. For a project outside
this workspace, build the SDK first and install it from the local `sdk/` directory
alongside the pinned TypeScript and esbuild dependencies; no registry installation
is advertised by this preview.

The [TypeScript API mapping](../spec/authoring/typescript.md) defines declarations.
An input uses `z.object(...)`, with `.describe(...)` on every property; grouped
`variables` produce the same descriptor. Explicit Zod output schemas are supported.
Otherwise the builder infers object and map return schemas, including nested
arrays, primitives, binary values and named recursive types using `$defs`.
As in Java and Python, top-level primitives and arrays require an object envelope.
Ambiguous or unsupported inferred types require an explicit output schema. `ToolResult` return types intentionally omit an output schema.
ESM and CommonJS exports share the same classes and declaration identities.
CommonJS source projects use `const` declarations and export those constants
through `exports.name = constant` or `module.exports = { constant }`.

Declarations must use literal attributes and exported module constants. Validation
rejects unsupported Zod constructs and descriptor generations, duplicate variables,
undeclared routes, ambiguous route shortcuts, and literal reads of undeclared or
incorrectly typed values. Authorization resource templates, client device-file
permissions, broker-only vault references and reconciliation declarations follow
the current Java/Python rules. TypeScript narrows getters to declared names; JavaScript
also receives the source checks. Dynamic value names cannot be proved statically.
The analyser is developer feedback and does not enforce a security boundary.

Build commands import and execute project module initialization in a child Node
process with the invoking user's filesystem, environment and network access. Run
these commands only against trusted source. They do not invoke tool handlers or
validate runtime authorization, broker isolation, effect safety or MCP behavior.
`.toolgate/` is ignored build output; the generated preview module is only for
descriptor inspection and refuses runtime startup with exit code 78. `dev`, `pack`
and `package` are unsupported commands. `check` rejects tracked
`toolgate.dev.json`; keep secrets out of project modules and console output.

SDK and contract version constants are synchronized by
`python tools/contracts/version.py` from the central version files. Shared
foundation UI verification and the full repository check run `npm run sdk:check`.
The SDK tests reproduce the canonical descriptor vectors byte for byte; that
checks descriptor conformance only. Full execution and governance conformance
remain acceptance requirements for #242.

The converter accepts the pinned Zod 4 schema representation only. Use `z.int32()`
for `INT` and `z.int()` (or `z.number().int()`) for `LONG`; `z.number()` is `NUMBER`.
These descriptors carry the same bounds as the schemas' validators and the shared
Java/Python contract. Zod 3 schemas are rejected, including schemas imported from
`zod/v3`. Unsupported refinements and catchalls remain build errors.
