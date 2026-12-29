# Changelog

## 1.0.0-dev.1

- Add distinct reviewer quorums and signed IdP step-up challenges to ASK
  policies. Require separate exact-effect consent for protected mapped requests.
  Recheck current authority and proof deadlines before execution and preserve
  uncertain outcomes on revocation. Use the authenticated JSON review APIs.

- Enforce typed JSON parameter policies against original invocation arguments,
  accumulating conditional ASK obligations and refusing malformed security fields.
  Bind private predicate results to exact arguments and rules across approval,
  restart and execution checks; changed rules cannot reuse old consent.

- Add reviewed JSON parameter-rule and tool credential-profile configuration with
  bounded typed validation, scoped vault references and atomic activation. Calls
  requiring unqualified enforcement are refused. See the
  [configuration guide](https://github.com/olo-labs/olo/blob/main/docs/control-plane/execution-security-json.md).
- Repair the UI lockfile to use patched parse5 8.1.1 and its entities 9 dependency,
  retaining the current Vite 8.4.4 pin.

- Patch composed images with Go 1.27.5, x/net 0.64.0, Docker CLI 29.10.2
  and fixed Ubuntu login/passwd packages; keep vulnerability scans blocking.

- Update Vite to 8.4.4 and the TypeScript authoring SDK to patched Zod 4.6.7.
  Accept only current Zod schemas, with explicit INT/LONG constructors and
  unchanged canonical Java/Python descriptor vectors.

- Add a private TypeScript authoring preview with declarations, static validation
  and generation-1 descriptors matching the shared vectors. Runtime execution,
  governed packaging and full SDK conformance remain tracked in #242.

- Update the Admin UI Vite dependency to 8.4.4 to resolve its blocking npm
  vulnerability finding.

- Add a .NET 10 authoring preview with attributes, analyzers, typed accessors and
  generation-1 descriptors aligned with Java/Python, plus verified local NuGet
  consumption. Runtime execution and full SDK qualification remain in #243.

- Sign the qualified public OLO, ToolGate and Device Helm OCI manifest digests
  with GitHub Actions OIDC. Verify exact signer/source identities before exposing
  version tags and again before release finalization; retain the signature
  receipt with the release assets. Live Artifact Hub badge confirmation requires
  a signed release to be indexed.

- Publish development Helm charts under `charts-dev/`, keeping alpha/beta/RC/stable
  charts under `charts/` for public catalogs. Container paths keep exact version tags.

- Add the separate `olo` Helm chart, composing Gateway/Control with scalable
  LangGraph workers, a trigger admission listener and persistent Linux device
  ordinals with private container engines. Keep model-router network/trust
  settings in Helm and model selection priority in ToolGate Admin. Package and
  publish the OLO chart separately from the existing `olo-toolgate` chart;
  target-cluster package/trigger execution qualification remains required.

- Reduce Maven Central traffic through sequential Java dependency work, an
  initial declared-classpath preparation pass and verified cache checkpoints.
  Reuse built Core MCP packages in native runtime tests and apply bounded 429
  backoff while preserving compiler/test failures and all qualification gates.

- Retain compiled production profiles, binaries, packages and smoke fixtures
  through explicit build, package and verification stages. Reuse exact image
  archives for every runtime gate and publication; reject missing artifacts
  instead of rebuilding during verification. Qualify development chart registry
  settings before publication. Use supported Compose run options and remove
  the LangChain agent's build configuration during verification.

- Keep the published-contract application dependency lock aligned with the
  current Quarkus platform. Compare Builder package bytes against the matching
  isolated SDK distribution rather than Control's framework dependency closure.

- Bound unverified Tool Host refusal metadata by the existing 32 KiB permit
  limit before base64 decoding or JSON parsing, preserving in-budget correlation
  and signature/current-authority checks before admission.
- Decode captured verification output as UTF-8 so Windows security scans can
  read dependency metadata containing non-ASCII author names and diagnostics.
  Read published Maven POM HTTPS namespaces without waiving license evidence.

- Patch the maintained TypeScript SDK lock to cross-spawn 7.1.2 for
  CVE-2026-137199 and run real Windows batch argument regression tests in CI.
- Upgrade the aligned Quarkus platform to 4.0.1 with OpenTelemetry 1.67.0 for
  CVE-2026-118259; preserve trace propagation and release bounded SSE capacity
  when disconnected clients fail to close. Set an explicit TLS 1.2 minimum in
  the workflow demo provider and HTTPS test fixtures.

- Harden the local WorkflowStack console proxy's request framing, loopback-origin
  and response-header validation. Keep operator cookies out of forwarded requests
  regardless of header casing while preserving Control authentication and cookies.
  Reject partial or ambiguous mutations before dispatch and never retry a failed send.

- Apply administrator-mounted current tool execution and release trust before
  regular device startup through either Gateway connection path. Reject
  ambiguous configuration and unsupported unpaired Tool Host journals while
  preserving device identity and uncertain outcomes.

- Add eight business starter bots to the standard setup menu and profile release
  assets, with governed PDF/image intake, deterministic document/checklist and
  decimal reconciliation tools, separate agent analysis/review, pinned samples,
  tuning guides and saved-result evaluation. Add current-SDK RAG/memory
  `.olotool` modules. Full workflow qualification and live release publication
  remain gated on actual integration acceptance.

- Add opt-in Java 21 OCI workers with independent immutable image pins, a live
  JVM isolation probe and the existing separated broker/cleanup boundary. Allow
  Java package builders to bind the worker image before signing, and permit
  Control scope capture only for matching independently qualified Java declarations.
  Marketplace Demo 3 publication and end-to-end acceptance remain outstanding.
- Add a candidate managed Tool Host container and an opt-in Quickstart public
  bootstrap export for Compose, keeping local native execution disabled in that
  mode and preserving independent enrollment approval and runtime qualification.

- Stage main-line contributor credits in `.changes/main`, move them into new
  major release branches, and carry parent credits into minor child branches.
  Preserve main and historical records, and seed 2.0 with all unreleased 1.0 credits.

- Add automatic next-major and minor child release branches, plus a patch-only
  preparation option scoped to the selected release branch. Preserve the chosen
  result on retries and propose protected patch updates through a PR.

- Let selected-bot setup observe a refreshed device enrollment code when model
  preparation outlives a pending review. Preserve the pinned device/key and
  single-shot approval; never retry denied or uncertain approval writes.

- Add five standard bot use cases (six configurations, including publication A/B)
  with active QLoRA/Ollama, lightweight Ollama and OpenRouter premium routing,
  plus a shared-Control/PostgreSQL
  Docker development wrapper with separate tenant ports, execution pools and
  destination-local custody. Startup can import an exported bot independently
  into either tenant. Graph preparation binds each tenant reader to its own
  HTTPS Control origin; obsolete single-origin reader configuration is refused.

- Add optional multi-bot Quickstart setup with a blank default, private credential
  reuse, per-bot configurators and readiness-gated activation of standard demos.
- Give current tenant Super Admins tenant-wide human runtime authority and run
  observation while retaining tenant isolation, policy and independent execution checks.

- Require complete bot release inventories and publish standalone core, Java
  example and bot-embedded tool/trigger archives in development and production
  releases. Add release-download walkthroughs and a shared guide for adapting
  bots with monitoring while keeping execution grants and secrets installation-owned.

- Add tenant-bound password login for external workflow callers, explicit human
  execution/resource grants, resumable structural events and verified signed HTTPS
  callbacks. Include Postman/receiver examples and an all-bot permission matrix.
- Provide the published-image community Quickstart with separate Quickstart,
  LangGraph runtime and Device services; keep local models and monitoring optional.
- Author, import, review and publish portable bots with referenced agents, model
  routing and exact tool/trigger packages. Preserve installation credentials and
  pinned existing runs when changing a bot.
- Govern MCP tools with current Control authorization, group grants, reviewed
  configuration, execution permits and tenant-scoped evidence.
- Support enrolled devices, managed-file trigger examples and signed package
  deployment within their declared execution boundaries.
- Expose workflow progress, audit/outcome views and optional collector integrations;
  distinguish observations from target confirmation and fencing.
- Preserve WorkflowStack storage on stop and use the explicit destroy command
  for removal. Consolidate password-free evaluation into QuickStart's login option.
- Organize current user, developer, operator and architecture guides around the
  fresh release. Keep only unfinished work in docs/plans, with two root README
  slideshows and separate media, performance and monitoring references.

See [current security scope](https://github.com/olo-labs/olo/blob/main/docs/security/zero-trust-boundaries.md) and
[release preparation](https://github.com/olo-labs/olo/blob/main/docs/development/how-to-release.md) before deployment.
These notes do not claim complete production or roadmap qualification.
