# Enterprise access control

Control evaluates current tenant identity, group grants, execution bindings,
policy and request facts. Live tenant Super Admin membership supplies
Control-derived human runtime entitlements. Ordinary administrator access,
authentication, ownership, installation and other group membership do not supply
missing runtime permission.

## Entities and groups

| Entity | Group | Runtime meaning |
|---|---|---|
| User | Team | Human grants apply through enabled membership |
| Agent | Agent Group | Capability ceilings, service authority and delegated scope apply through the group |
| Tool | Tool Group | Each tool has its primary group and required execution binding |
| Device | Device Group | Bounds the registered executors on which the tool may run |

Protected default groups prevent orphaned entities; they grant no execution.
Tenant references and memberships must stay within their tenant. Creating or
enabling an identity does not authorize a call.

## Permission model

A grant retains a complete tuple: tool-group scope, device-group scope, action,
resource and conditions, together with its human/actor/service purpose. Do not
flatten unrelated memberships into an accidental allow. Agent ownership is not
delegation. Only the current tenant Super Admin classification carries human
runtime authority; a workload never inherits that human entitlement.

Tool Group to Device Group bindings constrain where a tool may execute. The
actual caller, agent, tool and executor remain verified request facts; an event
body, browser selection or caller-supplied device ID cannot choose another identity.

Policies narrow a valid grant. ALLOW does not create missing access, ASK adds
approval obligations, and BLOCK wins. Tool discovery is not proof that a later
execution remains authorized.

See [canonical contracts](../../packages/contracts/README.md) for exact fields
and [initial configuration](../../config/initial/README.md) for protected defaults.

## Device and invocation checks

An installed client needs its enrolled key, current owner/device enablement and
connection approval. Enablement and approval have independent revisions and
lifecycles. Approval expiry or suspension preserves identity but stops protected
work; permanent revocation does not become a retryable enrollment shortcut.

Gateway authenticates the caller and obtains Control's current decision. The
registered executor verifies and consumes Control-issued authority. Signing
keys, permitted effects, argument/target binding, deadlines and replay rules
belong to that execution contract. An unavailable authority fails closed.

The owner-bound client relay is not permission for arbitrary cross-owner/shared
device execution. Use [device controls](../control-plane/device-registry.md) and
[execution security scope](zero-trust-boundaries.md) for the applicable boundaries.

## Administration and review

Human and agent management uses explicit feature permissions and current
backend enforcement. The console shows the data and impact available to the
authenticated user; it is not the authority for a security decision.

Configuration mutations use revision guards and the applicable reviewed change
workflow. Independent review applies where required. The documented Super Admin
self-review exception is audited and does not supply runtime grants or bypass
executor consent/permit checks. See [user roles](user-roles.md),
[console permissions](console-permissions.md) and [configuration review](../control-plane/import-export.md).

## Approval, evidence and recovery

An approval is scoped to the actual operation and valid review context. It must
not authorize changed arguments, another tenant/actor/target or an expired run.
Unknown outcomes stay unknown until the required independent evidence exists.
Never infer safe replay from a timeout, empty journal or executor success alone.

Use [ASK and effect consent](../control-plane/approvals.md),
[operation outcomes](../control-plane/operation-finalization.md) and
[proof-bound recovery](../control-plane/operation-recovery.md).
Outcome grades distinguish observations, target confirmation and fencing.

## Operate and verify

Start with a narrow low-risk grant and verify allowed and denied effects. Change
one dimension at a time: enabled identity, membership, device approval, tool
binding, action/resource, policy, expiry and tenant. Cross-tenant requests and
scope composition across unrelated grants must be denied.

Check revocation before subsequent work, stale mutation conflicts, replay and
argument/target substitution, result visibility and secret-free audit. Run the
[security verification gates](../testing/README.md) on both database dialects
where persistence is involved. A local success is not full distributed or
production qualification.

Use matching current artifacts and fresh schemas. Unsupported stores are
rejected intact; there is no migration/backfill or legacy permission fallback.
Further identity, posture and deployment qualification belong in the
[remaining execution-security plan](../plans/zero-trust-tool-execution.md).

## Execution contract requirements

The [JSON configuration guide](../control-plane/execution-security-json.md)
describes accepted policy/binding fields and the fail-closed runtime support gate.

These requirements govern implementation under [issue #230](https://github.com/olo-labs/olo/issues/230#issuecomment-8117083334). They describe required boundaries, not completed runtime capabilities. Use the [remaining plan](../plans/zero-trust-tool-execution.md) and actual deployment qualification for availability.

| Boundary | Required contract decision | Owning component |
|---|---|---|
| Configuration | Extend current reviewed directory/import-export mutations; complete validation before atomic revision-guarded activation; retain existing management review rules | Control configuration |
| Policy matching | Add optional typed argument requirements/predicates to `ControlPolicy` in `control.schema.json`; preserve existing `EnterpriseScope` grant ceilings; no new grant source | Control evaluator and contracts |
| Facts | Evaluate original admitted argument JSON alongside authenticated `EnterpriseEvaluation`; never copy identity/posture/provenance from parameters | Control runtime and adapters |
| Consent | Extend existing exact-consent/approval contracts for distinct reviewer quorum and step-up requirements; retain separate invocation ASK and per-effect slot consumption | Control operations and identity |
| Tool authentication | Extend current descriptor/service-profile/credential-reference contracts for reviewed broker credential profiles; tenant/subject/target-scoped resolution, never worker-owned bearer tokens | Tool Host broker and Control vault |
| Dispatch/provenance | Extend current authenticated dispatch and intent contracts; bind authenticated peer, tenant, run, audience, digest and replay window | Gateway, Control and application adapters |
| Persistence | Add current-schema fields/tables to fresh initialization only, with equivalent SQLite/PostgreSQL constraints and current-schema recovery tests | Control and target persistence |
| Evidence | Requirement JSON remains an internal, untrusted planning input; execution adapters and release acceptance own evidence validation and cannot accept planning labels | Security verification and release |

Parameter predicate requirements:

The [JSON execution-security guide](../control-plane/execution-security-json.md)
defines the current parameter evaluator and its refusal semantics. Admission
evaluates original arguments after grants and scope checks. Private immutable
`control_parameter_facts` rows bind results to tenant, operation, original
argument digest, policy ID and rule digest. They contain no raw argument values,
are not accepted through public evaluation/import APIs, and cannot create a
grant. Current policy and authority are checked again at runtime transitions;
missing or changed rule evidence denies. Fresh initialization creates this
tenant-fenced, capacity-accounted table; obsolete stores are refused intact.

- Bound each expression to 128 nodes, depth 8, 32 alternatives per composition
  and 64 KiB encoded predicate data within the existing directory size limit.
  Bound literal membership sets to 64 scalar values; no wildcard traversal.
- Initially permit STRING, BOOLEAN and INTEGER operands, with integer absolute
  values at most 9007199254740991. Strings compare exact Unicode code points;
  do not normalize business values before consent/request binding.
- JSON pointers use RFC 6901 escaping. Require explicit array indices; reject
  invalid/out-of-range indices when a required field is read. An existence test
  may observe absence, but does not relax a tool's required argument validation.
- Evaluate required argument shape/type/currency constraints before rule matching.
  Missing or invalid required security data and evaluation failures deny the
  invocation globally, including within negation and alternative branches.
- Reuse established refusal/error envelopes; expose stable bounded reason codes
  and rule IDs, without logging argument values or secret-bearing parameters.
- Keep integer money thresholds currency-specific. A caller-supplied environment
  must map to the reviewed actual target; it cannot select a credential profile.

Approval requirements:

The [authenticated review workflow](../control-plane/approvals.md#authenticated-json-review)
describes the Control API and deadlines. The stable v1 request fingerprint
binds the actor/delegation, operation, resources and tool/package to the
invocation. The v2 argument digest hashes canonical original JSON without
Unicode normalization. The preview digest covers the entire sealed preview,
including resolved effects and frozen requirements. The service profile digest
uses descriptor canonicalization. Control separately hashes the reviewed step-up
profile for private evidence. These digests serve different purposes.

Control checks the present deployment and immutable preview at review and
execution. PostgreSQL applies forced tenant isolation to challenges and proofs.
SQLite uses a local trusted store with tenant-qualified access. Both dialects
guard single-use consumption and immutable proof records. Only verified ingress
supplies authentication facts. Database constraints protect record consistency
within the trusted Control writer boundary.


- Require a positive, bounded quorum of distinct currently eligible reviewers.
  Freeze the preview/digest and policy obligation set; an approval decision binds
  that exact revision and cannot extend the original operation/credential deadline.
- Step-up profiles select trusted IdP authentication requirements and maximum age;
  validate challenge/session binding using authenticated IdP facts, not raw JSON
  flags such as `mfa: true`. No new cryptographic primitive is required.
- Invalidate consent on relevant policy/mapping/profile/grant/identity changes.
  Recheck current reviewer eligibility and runtime authority before slot reserve
  and protected effect consume. Preserve the existing audited exceptions only
  in their existing scope; do not invent a new administrative bypass.

Tool authentication requirements:

- Initial methods to qualify are API_KEY, BASIC, OAUTH2_CLIENT_CREDENTIALS and
  TOKEN_EXCHANGE; each requires actual target/identity-service execution. CONNECTION
  providers require named provider qualification, and CUSTOM remains refused.
- Resolve credentials from authorized references after current effect authorization;
  bind exact HTTPS origin, token endpoint, owner/subject, audience/resource,
  permitted scopes and profile revision. Forbid worker-authored credentials,
  redirect following, arbitrary token endpoints and ambient worker secret access.
- Secret changes rotate or revoke credential/profile versions without silently
  extending cached authority. Cached upstream credentials never bypass current
  Control grants, exact consent, send gates or target-native authentication/ACLs.

Qualification requirements:

- Begin with the initial profile and timing targets in the linked requirements
  guide. They are acceptance limits, not measured guarantees. Preserve
  Java published-artifact qualification and other declared tiers as separate
  outstanding work rather than infer support from the initial Python profile.
- The flagship is a JSON-configured INR payment with scoped run identity, broker
  OAuth, threshold ASK, independent quorum, step-up, exact target consent, a
  target-owned receipt and independently verified anchored audit. Negative runs
  cover altered arguments, revoked authority, replay, partition and crash.
- Both database dialects, current-schema recovery, exact shipped artifacts and
  independent target witnesses are mandatory wherever applicable. Planning JSON
  cannot mark producers executed, register commands or create acceptance evidence.
