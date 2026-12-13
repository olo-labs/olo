# Trust boundaries

Public Helm chart release signatures establish artifact provenance, not runtime
grants. The protected production publisher binds each qualified chart archive
to its public OCI manifest digest and uses GitHub Actions OIDC with Cosign.
Consumer verification pins the exact release workflow/ref, publisher commit,
issuer, source commit and chart digest. Version tags become visible only after
all three chart signatures verify anonymously; release finalization repeats the
checks. Registry errors or missing/incorrect signatures fail publication.
The publisher identity is separate from Control's effect authority and tenant
package signing. See [chart distribution and trust](../deployment/helm-catalogs.md#repository-badges-and-publisher-status)
and [the review](https://github.com/olo-labs/olo/issues/630).

## Current authority

Control evaluates current group grants, policy obligations, identities and resource
constraints. It issues short-lived permits; Gateway holds no effect-signing key
and cannot fall back to offline ALLOW. A permit requires online single-use
consumption and the applicable current checks at the executor.

## Device and package trust

Device identity comes from a verified TLS peer or composition-owned credential,
never a caller-supplied header or tool argument. Owner/device enablement and
installed-client connection approval remain required independently of tool grants.

A signed organization assignment identifies an approved package and target.
It does not authorize every tool invocation. Uploaded code stays outside Control;
builder tests execute only on an explicitly designated enrolled endpoint with
a bounded signed lease. See [tool authoring](../client/tool-builder.md).

## Execution isolation

Managed endpoint OCI runtimes enforce the limits described in
[local runtimes](../client/local-runtimes.md). Configured
[Python OCI Tool Host pools](../operations/rootless-tool-host.md) have qualified
rootless worker isolation. Native Java/Python execution has permit checks,
a clean environment and a broker but remains uncontained. Broker OS/network
identity separation is outstanding. Do not infer confinement from a route
declaration, language or successful development-stack test alone.
See [Tool Host limitations](../../apps/tool-host/README.md#not-yet).

## Administrative authority

Scoped management uses independent review. Super Admin has an audited
[review exception and tenant-wide human entitlement](../security/user-roles.md)
resolved by Control from live directory membership. It cannot override another
tenant's boundary, independent service/effect authority or retired identity.

## Planned distribution boundary

Marketplace signing is planned provenance for immutable community releases.
It will remain separate from organization deployment signing and runtime
authorization. See [Marketplace scope](../marketplace/README.md).


## Zero Trust Execution threat boundary

Adopt the [A1–A9 matrix and C1–C8 requirements](../security/zero-trust-boundaries.md)
with the [live qualification scope](../security/zero-trust-boundaries.md).
Control/identity roots/kernel/runtime are trusted. Gateway is not an authority;
its documented OLO identity-context residual still matters. A compromised
supervisor can ignore leases and keep unfenced credentials. Qualified fenced OLO
writes order authorization at target consumption; revocation after consumption
does not undo the effect. Generalized per-effect authorization, exact consent,
tamper-evident anchors and production revocation SLOs remain outstanding.
