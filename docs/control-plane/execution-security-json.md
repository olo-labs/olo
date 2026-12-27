# Configure execution security with JSON

Control accepts parameter rules on `ControlPolicy.parameterRules` and credential
profiles on `ControlExecutionBinding.authenticationProfiles`. These fields use
the existing authenticated APIs, configuration review, revision guards and
import/export. No UI is required.

## Runtime availability

Configuration activation does not establish runtime support. Current authorization evaluation
reports `ENFORCEMENT_UNAVAILABLE` for an otherwise applicable parameter policy,
or for a tool named by a credential profile on its execution binding. This stops
an executor from silently ignoring a new approval/authentication requirement; affected invocations are denied.
Validation, review and dry-run import acquire no credentials and contact no target.

Parameter matching and broker authentication require further implementation and
qualification before these configured calls can execute. Policies/bindings
without these fields retain their existing checks. Use the [security boundary](../security/zero-trust-boundaries.md)
and [remaining work](../plans/zero-trust-tool-execution.md) for the wider scope.

## Parameter policy

After provisioning the referenced groups and a valid runtime grant, submit a
complete policy to `POST /api/control/v1/policies` with authenticated tenant
context and an `Idempotency-Key`:

```json
{
  "id": "large-payment-review",
  "name": "Review INR payments over 10000",
  "enabled": true,
  "revision": 1,
  "decision": "ASK",
  "scope": {
    "toolGroups": {"ids": ["finance-tools"], "all": false},
    "deviceGroups": {"ids": ["finance-devices"], "all": false},
    "actions": ["execute"],
    "allActions": false,
    "resources": [{"kind": "CUSTOM", "locator": "", "match": "ANY"}],
    "conditions": {
      "notBeforeUnixMs": 0, "expiresAtUnixMs": 0,
      "networkCidrs": [], "devicePosture": [], "regions": [], "hoursUtc": [],
      "requireOnline": true, "highRisk": true
    }
  },
  "teams": {"ids": [], "all": true},
  "agentGroups": {"ids": [], "all": true},
  "approverTeams": {"ids": ["finance-reviewers"], "all": false},
  "parameterRules": {
    "requirements": [
      {"pointer": "/currency", "type": "STRING", "allowedValues": ["INR"]},
      {"pointer": "/amountMinorUnits", "type": "INTEGER", "minimum": 0}
    ],
    "predicate": {
      "operator": "GT", "pointer": "/amountMinorUnits",
      "type": "INTEGER", "value": 1000000
    }
  }
}
```

This stores a threshold in integer minor units; it does not grant permission,
implement quorum/step-up or waive financial exact consent. Every tool within
the selected group/action/resource scope must use the reviewed argument shape.
Argument fields cannot replace authenticated tenant/actor facts.

Types are STRING, BOOLEAN and INTEGER. Integers stay within
+/-9007199254740991. `minimum` applies only to integer requirements.
`allowedValues` is a nonempty set of at most 64 literals of the declared type;
missing/null required arguments are not valid values.

Predicates support typed EQ/IN, integer GT/GTE/LT/LTE and EXISTS. ALL/ANY contain
a nonempty `children` array; NOT has exactly one child. Compositions carry no
pointer/type/comparison values. EXISTS carries only operator/pointer; IN uses
`values`, other comparisons use `value`. RFC 6901 pointers start with `/` and do
not expand wildcards. Unknown fields/operators, mixed types, ambiguous shapes,
duplicate requirements/literals, more than 128 nodes, depth over 8, more than 32
children or more than 64 KiB of encoded rules are refused before storage.

## Credential profiles

GET the current `/api/control/v1/bindings/{id}`. Add the following field to that
complete record, keeping its revision, then PUT it to the same endpoint with
`If-Match` and an `Idempotency-Key`:

```json
{
  "authenticationProfiles": [
    {
      "id": "payments-service-auth",
      "toolId": "payments/transfer",
      "routeId": "transfer",
      "targetOrigin": "https://payments.example.invalid",
      "method": "OAUTH2_CLIENT_CREDENTIALS",
      "credentialOwner": "TENANT_SERVICE",
      "secretName": "payments-client-secret",
      "clientId": "toolgate-payments",
      "tokenEndpoint": "https://identity.example.invalid/oauth/token",
      "audience": "payments-api",
      "scopes": ["transfers.create"]
    }
  ]
}
```

This is a field fragment, not a complete PUT body. Provision the secret separately
under the authenticated tenant and exactly the binding's tool/device groups.
Configuration contains only its name. The tool must belong to the binding's tool
group. Profile IDs and tool/route pairs must be unique, with at most 64 profiles.
References to secrets in another tenant or group tuple are refused.

The configuration vocabulary is API_KEY, BASIC, OAUTH2_CLIENT_CREDENTIALS and
TOKEN_EXCHANGE; it does not imply broker execution support. CONNECTION/CUSTOM are
rejected. API_KEY requires a lowercase non-reserved header and no OAuth fields or
scopes. BASIC accepts no header/OAuth fields/scopes. OAuth requires client ID,
HTTPS token endpoint, audience and nonempty scopes. Ownership is TENANT_SERVICE.

Origins must be HTTPS without paths, credentials, queries or fragments. Token
endpoints must be HTTPS without credentials, queries, fragments or normalized
path traversal. Transport, host, cookie, proxy and ToolGate authority headers
cannot be API-key headers. These are configuration checks; actual DNS/egress,
reviewed route binding, token validation and broker custody remain runtime work.

## Review, activation and backup

Existing scoped management permissions, review thresholds and the documented
Super Admin exception apply. A 202 response is a draft, not activation. Inspect
it at `GET /api/control/v1/configuration-changes/{id}` and POST transitions to
`/api/control/v1/configuration-changes/{id}/transition`:

```json
{"expectedRevision": 1, "action": "SUBMIT"}
```

Use the current change revision and a new idempotency key per logical transition.
Eligible independent reviewers APPROVE/DENY; the requester uses APPLY after
approval. Re-read after every transition. Stale directory/authority revisions,
duplicate votes and ineligible reviewers fail. Competing activations cannot both
apply the same original revision. See [API contracts](../../packages/contracts/openapi/control-v1.yaml)
and [configuration operations](import-export.md) for complete permissions/headers.

To revoke, update the policy's enabled flag or remove the profile from the full
binding through the same reviewed path. Old approvals/permits do not freeze
authority. Exports include rules/references, never vault values or ciphertext.
Before importing elsewhere, provision the destination tenant's own scoped secret
references. Invalid effective imports fail atomically; dry runs do not activate
or retrieve credentials. Use current contracts and fresh stores only.
