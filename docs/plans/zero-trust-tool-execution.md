# Remaining execution-security work

Status: unfinished work for [issue #230](https://github.com/olo-labs/olo/issues/230).
This is a remaining-work plan, not a certification of the current runtime.
The current [security boundary](../security/zero-trust-boundaries.md),
[containment scope](../security/qualified-containment-matrix.md) and
[operator guides](../operations/README.md) describe implemented behavior.

## Scope and completion rule

Complete the remaining runtime guarantees and their deployment-bound acceptance.
Configuration and review must work through raw JSON and authenticated APIs before
any new UI work. UI authoring is deferred and is not a dependency of this plan.
Existing APIs must retain their current authorization boundaries.

Reuse current grants, ASK obligations, invocation permits, exact-consent stores,
reviewed intent mappings, effect generations, target claims and recovery interfaces.
Existing code and schemas are starting points, not evidence that a whole stage is
accepted. Do not replace these paths with a second authorization engine.

Authentication establishes caller identity or upstream credential possession;
authorization determines whether the current exact effect may proceed. Approval
adds an obligation to valid authority. None supplies a missing runtime grant.
An upstream OAuth token is not a ToolGate execution permit.

Complete stages in the order below. Dependencies identify the required inputs;
qualification must exercise the integrated path after all relevant stages land.
For #230 implementation, finish each scoped stage and its applicable verification,
then commit code, tests and current guides together and push to
`feature/zero_trust` before starting the next stage, unless the
user selects another delivery workflow. Keep execution results in PRs/CI artifacts.
Remove delivered tasks from this plan and move implemented behavior into the
owning guides; do not retain completed-stage tables or implementation diaries.

## Stage 2: Raw JSON configuration and reviewed activation

Dependencies: the [execution contract requirements](../security/enterprise-access-control.md#execution-contract-requirements).

Work:

- Extend the current configuration review/import-export path for parameter rules
  and authentication profiles. Provide JSON validation, revision-guarded submission,
  review, activation, retrieval and redacted export through authenticated APIs.
- Validate an entire change before activation. Reject invalid references,
  cross-tenant references, unsupported credential methods, stale revisions and
  ambiguous rules without partially changing effective configuration.
- Reuse current management permissions and required independent review. Bind
  activated policy, extraction mappings, tool/package/profile and credential-profile
  revisions into the effective configuration. Never accept client review stamps.
- Store only secret references in configuration; secret provisioning and value
  access remain separate, authorized operations. Publish copyable JSON/API examples
  in the owning operator guide when the contracts become executable.
- Return a redacted decision explanation showing matched rule IDs, active revision,
  approval obligations and refusal reason. A validation or preview result must
  never mint a permit, consume consent or contact a business target.

Acceptance:

- An operator can configure, review, activate, inspect and revoke a policy/profile
  using JSON and APIs alone. No browser action is required for runtime acceptance.
- Unauthorized, self-reviewed where prohibited, stale and cross-tenant mutations
  are refused. Concurrent activation has one consistent effective revision.
- Invalid input leaves prior configuration intact. Import/export and error/audit
  paths disclose no secret values. Both databases pass persistence/restart cases.

## Stage 3: Typed parameter predicates and conditional ASK

Dependencies: Stage 2.

Work:

- Add bounded predicates over authenticated original invocation arguments using
  reviewed JSON pointers. Initially support typed equality, membership, integer
  comparisons, existence and bounded `all`/`any`/`not` composition. Do not allow
  executable expressions, arbitrary scripts, regex evaluation or network lookups.
- Specify exact integer ranges, string comparison, null/missing semantics, array
  handling, escaping and maximum expression depth/count. Monetary comparisons use
  integer minor units and an explicitly checked currency; no implicit coercion,
  floating-point money or currency conversion.
- Separate request validation from rule matching: malformed/missing required
  security fields deny the request, rather than silently skip an ASK/BLOCK rule.
  Unknown/evaluation errors deny even inside negation or alternative branches.
- Distinguish caller arguments from authenticated context. A parameter named
  tenant, actor, posture, approval or provenance cannot create a trusted fact.
  Bind admission evaluation to the original arguments and reviewed extraction.
- Preserve complete grant tuples and ceilings. Apply policy narrowing afterward:
  BLOCK wins, every matching ASK obligation accumulates, and ALLOW never creates
  missing access or clears another rule's ASK/BLOCK. Preserve mandatory financial
  and destructive exact-consent requirements regardless of configurable thresholds.
- Re-evaluate relevant current authority/configuration before permit reservation,
  consumption and protected effects. A changed relevant revision invalidates
  pending approval and requires fresh evaluation; it never upgrades old consent.

Acceptance:

- Prove an amount threshold at below/equal/above boundaries, explicit currency
  mismatch, recipient membership, nested fields, and production-delete conditions.
- Prove refusal for duplicate JSON keys, invalid pointers, wrong types, overflow,
  missing/null required values, oversized expressions and attempted identity
  injection. An invalid field cannot bypass approval through `not` or `any`.
- Multiple matching ASK rules retain all obligations; BLOCK prevails in every
  rule order. Without a grant, even an approved matching ASK remains denied.
- Real target observations prove changed arguments and changed mappings cannot
  dispatch under old evaluation or approval. Existing resource/grant checks remain
  enforced; the current maximum-amount grant limit is not converted into an ASK.

### Proposed JSON authoring examples

These documents illustrate intended behavior, not a currently accepted API format.
Implementation must follow the reviewed field placement in the existing canonical contracts;
Stage 2 must replace these examples with schema-validated operator fixtures. Tenant
and reviewer identity come from authenticated Control context, never these bodies.

```json
{
  "id": "large-inr-payment-review",
  "toolId": "payments.transfer",
  "action": "execute",
  "requiredArguments": [
    {"pointer": "/amountMinorUnits", "type": "INTEGER", "minimum": 0},
    {"pointer": "/currency", "type": "STRING", "enum": ["INR"]},
    {"pointer": "/recipientId", "type": "STRING"}
  ],
  "when": {
    "all": [
      {"pointer": "/currency", "operator": "EQ", "value": "INR"},
      {"pointer": "/amountMinorUnits", "operator": "GT", "value": 1000000}
    ]
  },
  "decision": "ASK",
  "approval": {
    "reviewerTeamIds": ["finance-reviewers"],
    "requiredApprovals": 2,
    "requireIndependentReview": true,
    "maxAgeSeconds": 300,
    "stepUpProfileId": "finance-strong-auth"
  }
}
```

This adds review above INR 10,000; it does not authorize lower amounts, override
an amount ceiling, or remove mandatory financial exact consent. Approval validity
never extends the operation/credential deadline or the much shorter permit window.

```json
{
  "id": "production-delete-review",
  "toolId": "records.manage",
  "action": "execute",
  "requiredArguments": [
    {"pointer": "/operation", "type": "STRING"},
    {"pointer": "/environment", "type": "STRING"}
  ],
  "when": {
    "all": [
      {"pointer": "/operation", "operator": "EQ", "value": "delete"},
      {"pointer": "/environment", "operator": "EQ", "value": "production"}
    ]
  },
  "decision": "ASK",
  "approval": {
    "reviewerTeamIds": ["production-operators"],
    "requiredApprovals": 1,
    "requireIndependentReview": true,
    "maxAgeSeconds": 120
  }
}
```

The reviewed route mapping must bind these arguments to the actual environment
and operation. A caller's environment label alone cannot classify the destination.

## Stage 4: Exact-effect consent and stronger approval

Dependencies: Stage 3.

Work:

- Complete the existing exact-preview/consent lifecycle through authenticated
  APIs: create/read preview, decide, revoke, reserve and consume bounded effect
  slots. Reconstruct previews in Control from original arguments and reviewed
  mappings; do not trust worker-rendered summaries or proposed request bodies.
- Bind consent to tenant, actor/delegation, run/operation, tool/package/profile,
  exact destination/method/body/semantic headers, effect slots/counts, policy
  revision and the earliest applicable deadline. Show immutable digest and exact
  values in JSON; mask credentials without losing business-effect fidelity.
- Implement policy-selected reviewer teams, distinct-reviewer quorum and step-up
  profiles with current IdP authentication evidence, maximum authentication age
  and challenge binding. Preserve the existing audited Super Admin exception
  only in its documented scope; it cannot supply missing runtime authority or
  waive separately required exact consent, quorum or step-up evidence.
- Recheck current reviewer authority and requester authority at relevant transitions.
  Define conflict/idempotency behavior and atomic invalidation for changed inputs,
  mappings, policy, membership, identity, deployment, expiry and revocation.

Acceptance:

- JSON-only flow completes independent review and exact consent; operation ASK
  approval alone cannot spend an exact-effect slot. Concurrent consumers have at
  most the approved number of winners, across replicas and restarts.
- Duplicate reviewer votes cannot satisfy quorum. Forged/stale step-up evidence,
  revoked reviewers, changed recipients/amounts/targets and expired approvals
  result in zero business effects. Validate both database dialects.
- Revocation racing dispatch preserves the original invocation and correct
  denied/cancelled/unknown state. No approval failure triggers automatic resend.

## Stage 5: Broker-owned tool authentication

Dependencies: Stage 4.

Work:

- Implement reviewed JSON authentication profiles bound to tenant, tool/route,
  target origin, credential owner and execution profile. Start by qualifying
  API-key and Basic injection, OAuth2 client credentials and RFC 8693 token
  exchange, reusing existing descriptor/vault/connection contracts. Declare
  supported user-connection providers explicitly. Reject unimplemented methods,
  including unrestricted CUSTOM behavior; enum presence is not runtime support.
- Keep secrets/tokens and transport-owned headers in broker custody. Resolve only
  authorized secret references; refuse caller-selected references, arbitrary
  credential destinations, worker-supplied authentication headers and ambiguous
  repeated headers. Do not inject credentials before validating current authority
  and the exact reviewed destination.
- Pin issuer/token endpoints, permitted audiences/resources/scopes, client auth
  method and trusted TLS configuration. Disable redirects, enforce egress/SSRF
  checks and validate responses using established OAuth/JOSE libraries. Token
  exchange may narrow current delegated scope but cannot amplify it.
- Scope token caches by tenant, subject/delegation, client/profile revision,
  audience/resource and scopes; bound lifetime and clock skew. Define rotation,
  revocation, outage, concurrent renewal and broker-restart behavior. Never treat
  a cached token as proof of current ToolGate permission.
- Qualify connection consent/refresh/revocation for each supported provider. Any
  interactive provider consent precedes execution; workers cannot initiate an
  unreviewed credential flow. Authentication acquisition/refresh never retries an
  uncertain business effect or extends an execution permit.

Acceptance:

- Each declared auth method reaches a real TLS test target/identity service with
  the correct identity and minimum scope. Target-native ACLs still apply.
- Wrong tenant/subject/audience/scope/issuer, malicious token endpoint, revoked
  secret/connection, stale profile and token-service outage produce no business
  effect. Prove no cross-tenant cache reuse or token retention beyond its bound.
- Worker memory/environment/files, logs, errors, exported JSON and audit contain
  no credentials. A worker cannot extract or redirect injected authority.
- Revoking ToolGate access blocks a call even with an unexpired upstream token.
  Report residual credential lifetime honestly for unfenced targets.

Proposed profile shape, subject to the reviewed execution contract requirements:

```json
{
  "id": "payments-service-auth",
  "toolId": "payments.transfer",
  "routeId": "transfer",
  "targetOrigin": "https://payments.example.invalid",
  "method": "OAUTH2_CLIENT_CREDENTIALS",
  "credentialOwner": "TENANT_SERVICE",
  "clientId": "toolgate-payments",
  "clientSecretRef": "secret://payments/client-secret",
  "tokenEndpoint": "https://identity.example.invalid/oauth/token",
  "audience": "payments-api",
  "scopes": ["transfers.create"]
}
```

The broker may use this profile only after current Control authorization. JSON
cannot embed a secret value or let the worker select a different token endpoint.

## Stage 6: Sender-constrained run identity, delegation and posture

Dependencies: Stage 5.

Work:

- Bind agent-run credentials to an authenticated sender key and run using an
  established supported proof-of-possession method. Enforce proof freshness,
  replay protection, audience, tenant, session/run lifetime and key custody.
- Implement narrowing delegation with verified issuer/recipient, bounded chain
  depth, scope intersection, deadlines and revocation propagation. Neither
  ownership nor management roles supplies workload authority.
- Authenticate posture evidence from explicitly trusted verifiers. Define
  freshness, renewal and failure policy; recheck posture on admission, lease
  renewal and other protected transitions. Package-supplied posture is untrusted.

Acceptance:

- A stolen credential without its sender key cannot invoke or renew. Wrong run,
  audience, tenant, key, stale proof and replay are refused at real boundaries.
- Every delegation hop narrows scope/time; scope amplification, cycles, excessive
  depth, revoked ancestors and expired delegations fail closed.
- Stale/forged posture and verifier outages prevent protected work within the
  declared bound. Enrollment or connection approval cannot bypass these checks.

## Stage 7: Authenticated provenance and application intent

Dependencies: Stage 6.

Work:

- Establish authenticated context for Gateway-to-Control identity/delegation and
  inbound dispatch. Bind sender, tenant, destination, run, sequence/nonce,
  arguments digest and deadline; handle duplicates without re-execution.
- Authenticate provenance used by policy. Distinguish trusted backend assertions
  from user text, agent claims, event payloads and upstream responses.
- Complete application-signed frontend intent verification using established
  signature libraries and pinned issuer/key policy. Bind intended effect and
  current human session; scope replay and expiry. An application signature is
  evidence of intent, not runtime permission or a human approval substitute.

Acceptance:

- Forged Gateway identity, event-supplied tenant/device, substituted actor,
  wrong recipient, changed arguments, replay and delayed dispatch produce no
  protected effect. Reconnection cannot resurrect expired dispatch authority.
- Real application/backend-to-Control tests reject stale sessions, altered or
  revoked intents and untrusted provenance. A valid signature with missing grants
  remains denied. Compromised-Gateway residual risks are documented explicitly.

## Stage 8: Independent target enforcement and operation aggregation

Dependencies: Stage 7.

Work:

- Complete end-to-end qualification of existing generic target and OLO adapters
  against current Control, broker and actual targets. Cover SHARED_SQL and
  SQL_WITH_EXTERNAL_ACTION, multi-replica ownership and accepted transport facts.
- Prove exact-effect verification, current online consumption, commit deadlines,
  immutable claim bindings, fencing generations and least-privilege target roles.
- Complete operation aggregation across every attempt, effect slot, dispatch and
  target outcome. Conflicting receipts fence the operation; one successful child
  cannot hide an unknown, denied or still-running sibling.
- Exercise current-schema recovery, receipt/outbox delivery and reconciliation
  without business replay. Keep generic HTTP observations, target-confirmed
  outcomes and fenced outcomes distinct, including native/MCP scope limits.

Acceptance:

- Real target rows/effect counters prove duplicate refusal and stale-owner denial
  through concurrent claims, paused owners, crashes before/after consume/apply,
  lost replies and restart, on both supported databases.
- Revocation before target consumption denies mutation; in-flight external
  uncertainty stays unknown. APPLYING cannot be reclaimed as not-started.
- Multi-attempt/multi-effect cases produce correct aggregate outcomes and visible
  grades. No timeout, absent receipt or executor success grants replay authority.

## Stage 9: Distributed revocation, kill and failure bounds

Dependencies: Stage 8.

Work:

- Complete authenticated kill/dispatch delivery and existing lease enforcement
  across declared connected, intermittent and partitioned classes. Set explicit
  behavior for delayed, reordered, repeated and lost messages.
- Exercise authority/target outages, stale and paused owners, supervisor/broker
  crashes, failover, clock skew, reconnect and configuration/identity revocation
  during token issuance, review, reservation, consume, send and commit.
- Measure time from durable revocation to denial/termination with independent
  target witnesses. Separate stopping future sends, stopping local computation,
  fencing commits and revoking an already-delivered upstream credential.

Acceptance:

- All reviewed numeric bounds pass for each claimed class and deployment. Reports
  retain measurement method, skew assumptions and worst observed bounds.
- Partitions cannot create offline ALLOW; stale/paused owners cannot commit at
  fenced targets. Unfenced credentials/effects retain explicit residual exposure.
- Restart/reconnect cannot reset generations, spent authority or revocation;
  target witnesses prove denial rather than relying on healthy heartbeats.

## Stage 10: External audit anchors and independent verification

Dependencies: Stage 9.

Work:

- Finish customer object-lock and transparency-log sinks, retention settings,
  tenant isolation, deployment credentials, delivery failure policy and monitoring.
- Add independent offline `toolgate audit verify` with pinned external trust
  material and retained keyring/rotation/revocation history. Verify chain
  continuity, signed heads, external anchors and evidence export completeness.
- Define output/exit codes for verified anchored history, unanchored suffix,
  missing evidence, invalid evidence and revoked trust. Anchor lag must be visible
  and must block claims that require a newer verified anchor.

Acceptance:

- Independent verification detects edits, deletion/truncation relative to an
  expected external anchor, splicing, tenant substitution and invalid/revoked
  signatures. A suffix without a trusted expected head is not called complete.
- Rotation and compromised-key revocation behave as documented; unavailable
  sinks and partial exports cannot produce a fully verified result.
- Execute against actual configured object-lock/log services and deployment
  wiring. Do not claim protection against arbitrary Control/signing-key compromise.

## Stage 11: Containment and deployment qualification

Dependencies: Stage 10.

Work:

- Run the complete security/target/containment matrices for every declared
  runtime/OS/image/architecture in the reviewed qualification scope, using matching shipped artifacts.
  Extend missing adapters/cases; explicitly refuse unsupported tiers/transports.
- Qualify deployment identity/CA, signing and vault custody, least-privilege DB
  roles, runtime isolation, broker-only I/O, egress and restart supervision.
- Complete published-artifact/deployment acceptance where Java or other supported
  tiers are claimed. A local image probe or available tag is insufficient.
- Exercise backup/restore within the current schema, including authority floors,
  spent permits, target claims and key inventory, without resurrecting access.

Acceptance:

- Actual malicious-worker probes show denied ambient credentials, network,
  filesystem and authority-channel access on each claimed contained tier.
- Exact release images and deployment settings pass crash/restart, custody,
  cross-tenant and recovery checks. Native trusted code is never labeled contained
  merely because file access or enrollment checks pass.
- Every unsupported combination fails admission. Evidence is bound to source,
  artifact digests, architecture and deployment configuration.

## Stage 12: Mandatory release evidence and final end-to-end acceptance

Dependencies: Stages 2-11 and all applicable target/deployment evidence.

Work:

- Implement executable adapters for every required security/integration case and
  per-claim assertion. Integrate a mandatory release acceptance gate separately
  from the existing diagnostic scorecard.
- Require current source/artifact/deployment fingerprints, named test witnesses,
  complete case coverage and immutable retained evidence. Missing, skipped,
  failed, stale or tampered evidence must block release acceptance.
- Execute the flagship flow entirely through raw JSON/API configuration: establish
  scoped identity/delegation, configure tool authentication and parameter ASK,
  activate reviewed mappings, submit an operation, satisfy exact consent/quorum/
  step-up, authenticate through the broker, and confirm the actual target effect.
- Repeat with threshold boundaries, argument/recipient changes, missing grants,
  secret/identity/policy revocation, replay, partition, crash and unknown outcome.
  Include multiple effects and attempts, restart and independent audit verification.
- Obtain external security review of the declared scope. Resolve findings or
  explicitly exclude affected capabilities and rerun impacted acceptance before
  release. Publish honest operator limits and incident/reconciliation runbooks.

Acceptance:

- All required C1-C8 cases and claim assertions pass for the declared release
  scope; no authored metadata, mock-only assertion or diagnostic green status
  substitutes for target/deployment execution.
- CI demonstrably refuses release when one required witness is removed, stale,
  skipped, failed or modified. Evidence from another revision/deployment is refused.
- The flagship permitted case proves the exact intended effect and every negative
  case proves denial or accurately retained uncertainty. Authentication, approval,
  runtime grants and target authority remain independently enforced.
- Current architecture/operator guides state the accepted boundaries, measured
  bounds, supported auth methods and residual risks. New UI work may follow as
  a separate delivery using these same JSON contracts and backend checks.

## Verification required with implementation stages

Follow [component verification](../testing/README.md) and component READMEs.
For each stage, execute relevant unit, API, integration and actual denied-effect
tests; persistence changes require SQLite and PostgreSQL, and trust-boundary
changes require real service/target observations. Report missing tools and every
unexecuted acceptance item; they do not count as passing.

- Contracts: `python tools/contracts/generate.py --check`,
  `python tools/contracts/fixtures.py --check` and contract regression tests.
- Java: `gradlew.bat javaCheck` on Windows or `./gradlew javaCheck` elsewhere,
  plus relevant enterprise/database/target acceptance producers.
- Rust: `cargo test --workspace --locked`, plus broker/runtime boundary gates.
- End-to-end: applicable enterprise, containment, target and deployment producers
  linked from the testing guide; full repository gate `python tools/check.py`.
- Documentation: `make docs` or its documented Python checks.
- Diagnostics: `python tools/security/scorecard.py --execute`; its intentionally
  incomplete result is not release acceptance. Stage 12 must add the complete gate.

Keep generated evidence under ignored build output and in CI/release artifacts.
Do not run examples from this plan as though they were current supported schemas.
Use only fresh current schemas and matching artifacts; no migration, conversion,
legacy aliases, compatibility constructors or implicit data deletion is in scope.
