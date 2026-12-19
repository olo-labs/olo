# Control Plane configuration and operations

The required external inputs are PostgreSQL and an identity provider issuing RS256
access tokens. There is no built-in password database, default account or generated
production credential. Directory users describe the organization; they do not create
identity-provider users or change their token roles. Disable/revoke IdP accounts in
the IdP. Control evaluates current directory authority on every protected operation.
Signed publication/adoption is metadata, not an offline authorization path.
See [publication and adoption](policy-bundles.md).

| Environment variable | Meaning |
|---|---|
| `QUARKUS_DATASOURCE_JDBC_URL` | PostgreSQL JDBC URL; production requires `sslmode=verify-full` and a trusted CA |
| `QUARKUS_DATASOURCE_USERNAME`, `QUARKUS_DATASOURCE_PASSWORD` | Dedicated runtime login, member of `toolgate_control_runtime` |
| `QUARKUS_FLYWAY_USERNAME`, `QUARKUS_FLYWAY_PASSWORD` | Separate schema owner/migration login |
| `MP_JWT_VERIFY_PUBLICKEY_LOCATION` | Local mounted PEM RSA public key, at least 2048 bits; no signing key |
| `MP_JWT_VERIFY_ISSUER` | Exact HTTPS identity-provider issuer |
| `MP_JWT_VERIFY_AUDIENCES` | Dedicated administrative access-token audience |
| `TOOLGATE_CONTROL_MAX_RECORDS` | Active records across all kinds per tenant, 1–512; default 512 |
| `TOOLGATE_CONTROL_MAX_CONFIG_BYTES` | Serialized record bytes per tenant, 1024–1048576; default 1 MiB |
| `TOOLGATE_CONTROL_RECOVERY_QUALIFIED_EXECUTORS` | Empty by default; explicitly qualified authenticated device/pool/OCI-image pins for bounded broker-only recovery; see [operation recovery](operation-recovery.md) |
| `TOOLGATE_CONTROL_DEVELOPMENT_MODE` | Default false; explicit isolated local tests may use PostgreSQL without TLS |
| `QUARKUS_HTTP_PORT`, `QUARKUS_MANAGEMENT_PORT` | Defaults 8082 and 9092 |
| `TOOLGATE_CONTROL_TRACE_EXPORT_ENABLED` | Default false; enable sanitized outbound traces at runtime |
| `QUARKUS_OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` | Explicit trusted collector URL; use HTTPS in production |
| `QUARKUS_OTEL_EXPORTER_OTLP_TRACES_PROTOCOL` | `grpc` (default) or `http/protobuf` |
| `TOOLGATE_CONTROL_MARKETPLACE_*` | Optional OLO Orgs Marketplace import; see [Marketplace integration](marketplace-integration.md) |

Human tokens require verified issuer, subject, tenant and bounded issue/expiry
claims. Human identity intake resolves an enabled directory User; portal and
review permissions come from current Team/Management Role membership. IdP group
names alone cannot grant directory administration. Dedicated machine endpoints
retain their explicit service-role authentication and cannot become human admins.
Use [roles](../security/user-roles.md) and the canonical OpenAPI for each endpoint.
Rotate verification keys through a coordinated IdP/key-mount rollout.

Only 8082 belongs behind a trusted HTTPS ingress/proxy. Keep 9092 private to probes
and authorized monitoring. Proxy header forwarding and CORS are disabled. Do not
expose either internal cleartext listener directly to an untrusted network.
`/q/health/live`, `/q/health/ready` and `/q/metrics` run on 9092. Database loss makes
readiness fail and APIs return `DEPENDENCY_UNAVAILABLE`, without leaking SQL errors.
Logs contain fixed status/failure code, safe application call site, server request ID and trace ID; request bodies, identities,
tokens, paths and query strings are excluded. W3C `traceparent` propagates through
Quarkus/OpenTelemetry. Audit request IDs correlate with response headers and logs.
Before any configured span exporter receives data, an SDK customizer reduces spans
to trace IDs, timing, status, a fixed name, HTTP method/status and server request ID.
Raw URLs, paths, query strings, events, links, exception descriptions and trace-state
values are removed. SDK unit and real OTLP protobuf receiver tests verify this boundary.
The image builds the `cdi` exporter; runtime export remains disabled unless explicitly
enabled. Exporter selection is a build-time setting in
[Quarkus OpenTelemetry](https://quarkus.io/guides/opentelemetry/).
The platform BOM supplies the aligned API/SDK/exporter set; verify alignment with
`:control-plane:verifyOpenTelemetryAlignment` when changing the Quarkus version.

Requests are limited to 2 MiB, headers to 16 KiB, data nesting to 32, and pages to
100 entries. Each replica has a 16-connection pool with a 3-second acquisition
deadline. SQL and tenant-lock deadlines are 5 and 3 seconds, with a 10-second
driver socket deadline. Shutdown drains for 20 seconds; the chart allows 30 seconds.
Restrict ingress connections/rates at the organization edge. These are administrative
APIs, not the Gateway authorization hot path.

Startup refuses missing auth inputs, weak keys, identical migration/runtime logins
and runtime permission to change audit entries or create schema. Provision the
NOLOGIN role `toolgate_control_runtime` before migrations. The migrator owns the
dedicated database and `public` schema; the runtime login inherits the migration
grants only. Production migrators do not need `CREATEDB`; the isolated test helper
uses it to create fresh databases for clean-install/upgrade proofs. Supply credentials
via a secret manager/Kubernetes Secret, never the chart values or repository.

Use [deployment and upgrades](../architecture/compatibility.md) for HA, migration and recovery. For a 503,
check database connectivity/TLS, NetworkPolicy DB/DNS peers, pool pressure and
readiness. For a 401, check issuer/audience/key, token claims and clock synchronization.
For a 409, refresh revisions and validate references, retired IDs and tenant quotas.
Do not bypass these checks to make a deployment ready.

See [current ASK approval behavior](approvals.md) and the [security model](../security/enterprise-access-control.md) before configuring reviewer authority.

## Signed audit anchors

Each tenant's Control audit rows form a hash chain ([Control Plane configuration and operations](configuration.md)).
To sign and externally anchor chain heads ([Control Plane configuration and operations](configuration.md)), set
`toolgate.control.audit-anchor.enabled=true` with:

| Setting | Value |
|---|---|
| `toolgate.control.audit-anchor.private-key-path` | Protected PKCS#8 RSA 3072/4096-bit key used only for anchors. |
| `toolgate.control.audit-anchor.key-id` | Its id; it must be the single `ACTIVE` key of the keyring. |
| `toolgate.control.audit-anchor.keyring-path` | Pinned `AUDIT_ANCHOR` public keyring with key states and validity windows. |
| `toolgate.control.audit-anchor.sink-directory` | Existing append-only directory on a separately administered mount. |
| `toolgate.control.audit-anchor.interval-seconds` | Anchoring period, 10–86400 (default 300). |

Startup fails closed when anchoring is enabled and the key is missing, weak, not the pinned active
key, or shares a modulus with any other Control custody domain. Rotate by publishing a keyring that
marks the old key `RETIRED` with `retiredAtUnixMs` and adds the new `ACTIVE` key, then switch the
private key and id. Mark a compromised key `REVOKED`. Keep every keyring version with the anchors.
Helm chart wiring for these settings is not yet provided.

## Optional shared cache

For optional external Redis/Valkey directory caching, including environment variables,
Docker mounts, Helm Secret references and network policy, see
[shared cache configuration](../deployment/shared-cache.md). It defaults to local
caching and always checks the database before reusing entries.

## Client check-in

Source: [Platform requirements §17.1 and §17.2](../contracts/platform-requirements.md). The current environment-owned settings are below.

Control returns the next check-in interval as `nextIntervalMs` in every check-in reply;
there is no other unit or negotiation. The endpoint client and Tool Host accept any
value from 500 ms to 1 hour and reject anything else. The
client opens its WebSocket only after a poll delivers a job.

### Five settings, not one

| Setting | Purpose |
|---|---|
| Heartbeat interval | Liveness, inventory and status reports |
| Job notification transport | How a device learns a job exists: WebSocket push (preferred) or fallback poll |
| Job pickup timeout | How long a queued job may wait for its device before it expires, or is re-queued if idempotent |
| Execution deadline | Per tool, from the manifest, capped by the platform ceilings |
| Offline threshold | When a device counts as unavailable |

A WebSocket disconnect is not device unavailability. A dropped socket puts the device
in `DEGRADED` for a grace period, with fallback polling. Non-idempotent leased jobs
must never be rescheduled to another device because of a socket drop; they go to
`OUTCOME_UNKNOWN` at lease expiry. Only queued, not-yet-leased jobs may move, and only
if the binding allows it.

### Check-in configuration

Set these values consistently for the matching current client and Control release.

| Environment variable | Meaning | Quickstart | Enterprise default |
|---|---|---|---|
| `TOOLGATE_CONTROL_CLIENT_CHECKIN_MS` | Value sent as `nextIntervalMs`; must be 500 to 3600000 | 2000 | 2000 |
| `TOOLGATE_CONTROL_CLIENT_CHECKIN_JITTER_PCT` | Random spread added to each interval, in percent | 0 | 20 |
| `TOOLGATE_CONTROL_CLIENT_OFFLINE_AFTER_MS` | Time without a check-in before a device counts as offline | 120000 | max(120000, 6 × check-in) |

An idle device learns of a job at its next check-in, so the check-in
value is the job pickup latency.

Each reply picks an interval at random within check-in ± jitter. A check-in that
arrives sooner than half the shortest such interval is rejected with 409 as a request
burst (1000 ms at the Quickstart default, 800 ms at the enterprise default). A device
with no check-in for the offline threshold gets no local tools in discovery and no
new client tool jobs.

**Validation rule.** Check-in plus its maximum jitter plus a 5 second execution margin
must not exceed the 30 second synchronous call deadline, and the offline threshold
must exceed the longest interval. Otherwise Control refuses to start with a named
configuration error, rather than run with a value that makes synchronous client tools
time out. Longer client work must use durable tasks.

**Where it is set.** Helm values `control.clientCheckIn.checkInMs`,
`control.clientCheckIn.jitterPct` and `control.clientCheckIn.offlineAfterMs` (0 means
the derived default); the chart refuses to render values that break the rule above.
Quickstart sets the Quickstart column in its compose files and supervisor. With none
of the variables set, Control uses the enterprise defaults. These are
environment-owned values: they cannot be changed through the settings API or
configuration import. `GET /api/control/v1/settings` returns them as `clientCheckIn`
with `source` (`DEFAULT` or `ENVIRONMENT`), and the console shows them read-only under
Configuration > Device (see [Configuration menu](configuration-menu.md)).

Persistent socket notification and additional heartbeat/fallback controls are
[unfinished device work](../plans/device-notifications.md), not current settings.
