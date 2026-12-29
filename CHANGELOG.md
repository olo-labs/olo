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

See [current security scope](https://github.com/olo-labs/olo-toolgate/blob/main/docs/security/zero-trust-boundaries.md) and
[release preparation](https://github.com/olo-labs/olo-toolgate/blob/main/docs/development/how-to-release.md) before deployment.
These notes do not claim complete production or roadmap qualification.
