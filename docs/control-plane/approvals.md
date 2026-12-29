# ASK approvals and execution permits

For raw JSON parameter rules and credential profiles, including current runtime
limits, see [execution security JSON](execution-security-json.md).

Control evaluates current authority, stores approval obligations and human
decisions, and signs execution permits. Gateway routes the request and result;
it does not sign permits or authorize from a policy snapshot.

## Operation flow

1. An authenticated request reaches Control through its runtime access API.
   The current group grants, target binding, device trust and resource rules must
   permit the operation; an ASK obligation cannot repair a missing grant.
2. Reviewers inspect the exact pending operation. Human review uses
   `/api/control/v1/approvals` and `/{id}/decision`, with the canonical decision
   body and `Idempotency-Key`.
3. Review authority comes from current enabled directory membership, Management
   Roles and the policy's reviewer Teams. Scoped reviewers cannot approve their
   own operation. Super Admin has the explicit audited
   [self-review exception](../security/user-roles.md).
4. Approval does not freeze permission. Control rechecks authority before permit
   reservation, online single-use consumption, protected effects and result access.
5. The executor verifies the exact permit binding and current execution gates.
   Expiry, revocation, changed arguments, stale authority and duplicate consumption
   fail closed. Unknown external outcomes require reconciliation, not blind retry.

Permits last at most ten seconds with zero grace. Device connection approval is
separate: an approved device still needs enabled identities, complete grants and
the exact operation approval. Unlimited connection approval never extends a permit.

An operation review also updates the original invocation in the same transaction:
denial ends a pending invocation as `FAILED`; revocation before dispatch ends it as
`CANCELLED`. Revocation after dispatch may have begun records `OUTCOME_UNKNOWN`,
because stopping authorization cannot prove an external effect did not happen.
The approval record retains the actual `DENIED` or `REVOKED` review reason. An exact
retry returns this original terminal invocation rather than a fresh approval wait.
Even a tool declaring downstream idempotency cannot automatically resend an unknown
invocation whose approval was revoked, expired or invalidated by an authority change.

## Authenticated JSON review

Use a verified human bearer token on the tenant's configured Control host.
All paths below are relative to `/api/control/v1`. Configure
[ASK requirements](execution-security-json.md#ask-approval-requirements)
through reviewed configuration changes.

1. Submit the original arguments with `POST /access/human/invocations` and an
   `Idempotency-Key` for the logical operation. A pending invocation returns
   HTTP 202. Use the invocation ID to locate its approval in `GET /approvals`.

   ```json
   {
     "bindingId": "payments",
     "deviceId": "payments-host",
     "request": {
       "toolId": "payments/transfer",
       "action": "transfer",
       "arguments": {"recipient": "account-42", "amountMinorUnits": 1000001, "currency": "INR"}
     }
   }
   ```

   Use the registered tool's argument schema and an authorized binding and device.
   Reusing the key with changed business arguments conflicts when the new request
   otherwise passes admission.

   Read `GET /approvals/{approvalId}` and, for a mapped effect requiring
   consent, `GET /access/invocations/{invocationId}/effect-consent`.
   Check the returned `revision`, frozen `requirements` and existing reviews.
   Every matching ASK obligation has its own quorum. Exact consent inherits
   the matching requirements and counts its own votes. With no ASK, mandatory
   consent uses the single `exact-consent` obligation.
2. Check the preview's operation, tool, package, profile, resources and slots.
   Inspect the resolved destination, method, path, query, semantic headers,
   body and permitted count. Control reconstructs these values from authenticated
   original arguments and reviewed mappings. Credential values stay private.
   Treat the preview as sensitive business data.
3. For each protected vote, POST to the relevant read path plus `/challenge`.
   Use the current revision and obligation. Each reviewer needs a separate
   challenge for each target and obligation. Check the returned `targetDigest`
   against the operation's prefixed request fingerprint or the exact consent's
   `previewDigest` as applicable. Keep the nonce out of logs.

   ```json
   {"expectedRevision":1,"obligationId":"ask"}
   ```

4. Send the returned nonce to the trusted IdP for fresh authentication.
   Use the resulting **signed access token** on the decision request. Control
   verifies signature, issuer, audience, tenant, subject and lifetime. The
   signed `sid` must stay stable across both requests. The token must echo
   `nonce`, carry integer `auth_time` in Unix seconds at or after the challenge
   issuance second, match one configured `acr` and contain every required
   `amr` value. The authentication time must be current and within the configured
   maximum age. A token refresh that preserves an earlier authentication time
   fails. A JSON flag such as `mfa: true` cannot establish authentication.
5. POST to `/approvals/{approvalId}/decision` with a unique `Idempotency-Key`.

   ```json
   {"expectedRevision":1,"obligationId":"ask","decision":"APPROVE","challengeId":"REPLACE_WITH_OPERATION_CHALLENGE_ID"}
   ```

6. Independently POST to `/access/invocations/{invocationId}/effect-consent/approve`.
   Copy the exact `previewDigest` from the read response and use the consent
   challenge ID. For an unprotected vote omit `challengeId` on either endpoint.

   ```json
   {"expectedRevision":1,"obligationId":"ask","previewDigest":"REPLACE_WITH_PREVIEW_DIGEST","challengeId":"REPLACE_WITH_CONSENT_CHALLENGE_ID"}
   ```

7. Re-read after every vote. A stale revision or duplicate vote conflicts.
   Reusing an operation idempotency key with the same request returns its
   recorded response subject to current checks, including the original proof
   for protected approvals. A changed request conflicts. Consent uses revision
   guards. A failed transaction rolls back challenge consumption, proof and vote
   together. Obtain a fresh challenge for a changed revision.

The challenge binds tenant, reviewer, signed session, target kind, ID, digest,
revision, obligation, profile and authorization epoch. Control stores nonce and
session digests and records single-use consumption and proof privately. The
challenge ends at the earliest target deadline, issuing token expiry or configured
TTL. The proof ends at the earliest challenge expiry, decision token expiry or
authentication age limit. The dispatch window also respects all applicable
approval, consent and caller credential deadlines.

Each obligation counts distinct currently eligible users. Super Admin's audited
review exception still requires every vote, step-up and separate consent.
Control rechecks reviewer roles, teams, identity bindings, requester authority,
policy, deployment and proof freshness at execution gates. Changed authority
can invalidate consent. Read `INVALIDATED`, `EXPIRED` and `REVOKED` as refusals.
A permit or successful vote cannot supply a missing grant or another effect slot.

Use `DENY` or `REVOKE` on the operation decision endpoint, or POST the consent
revision, obligation and preview digest to `/effect-consent/revoke` under the
same invocation. These actions require current reviewer authority and omit
`challengeId`. Revocation before dispatch cancels the original invocation.
Once dispatch may have begun, Control retains `OUTCOME_UNKNOWN` for reconciliation.

Provider behavior must be verified with the actual deployment. A provider that
omits signed session or nonce claims, changes the session during reauthentication
or supplies only a Boolean MFA assertion cannot complete protected reviews.
Control approval tests cover local authorization and send gates. Broker-owned
authentication and shipped target qualification remain separate work.

## Diagnose an approval failure

Inspect the invocation, pending obligations, current reviewer authority, revision,
expiry and correlation ID. Re-read after a revision conflict. Confirm that the
requester, Agent, Tool and executor retain the same allowed relationship; an old
approval cannot survive a relevant revocation. Keep secrets and raw credentials
out of logs and support reports.

For fields and endpoints use the [Control OpenAPI](../../packages/contracts/openapi/control-v1.yaml)
and [access model](../security/enterprise-access-control.md). For operational state,
recovery and test requirements use [enterprise operations](../enterprise-access-control/operations.md)
and [testing](../testing/README.md).
