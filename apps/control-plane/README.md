# Control Plane

Java 21 / Quarkus service owning tenant configuration, current authorization,
review, permit signing, device registry, deployments, durable invocation state and
audit. It serves the console and never executes arbitrary tool code in its process.

Production uses PostgreSQL with separate migration/runtime roles and externally
provisioned identity/custody. Quickstart supplies a separate composition with local
login and SQLite by default. The domain/application boundary uses store/codec ports;
HTTP, verified identity and persistence adapters provide the runtime integrations.

First initialization applies the complete V1 schema once (PostgreSQL Flyway or
Quickstart SQLite). Pre-release database histories are unsupported; initialize a
new empty database or data directory. See the [database initialization guide](../../docs/architecture/compatibility.md).

Run `python tools/control/check.py` for module verification and
`python tools/control/container.py` for the production-image checks.

The Control runtime image patches the pinned Ubuntu 24.04 base and requires
`libc-bin`, `libc6` and `locales` at `2.39-0ubuntu8.13` or later. Quickstart
inherits this runtime layer. Rebuild Control and its composed images after a
package fix, then run their image scans and container checks; validating the
base layer alone does not qualify the composed application.

The independent Noble build stage also requires patched glibc (`libc6` and
`libc-bin`) and shadow (`login` and `passwd`) before installing build tools,
using the same runtime minimum versions.

The Quarkus platform owns the OpenTelemetry API, SDK and exporter versions as an
aligned set. `gradlew.bat :control-plane:verifyOpenTelemetryAlignment` (or
`./gradlew` on Unix) checks that boundary; do not override individual OpenTelemetry
artifacts to address an advisory. The trace propagation regressions are in
`OpenTelemetrySecurityTest`. Streaming connection cleanup releases user and global
capacity even when a disconnected client's SSE sink fails to close.

The published-contract build uses `gradle-artifact.lockfile`, separately from the
source-project build's `gradle.lockfile`. Platform changes must regenerate and
verify both dependency closures; a successful source build alone does not qualify
the published-artifact path. Use the publication proof in the shared Java gate.

- [Configuration](../../docs/control-plane/configuration.md)
- [API](../../docs/api/control-plane-api.md)
- [Administration and approvals](../../docs/control-plane/README.md)
- [Upgrade and recovery](../../docs/architecture/compatibility.md)
- [Managed package deployment](../../docs/client/package-deployment.md)
- [Designated-client tool builder](../../docs/client/tool-builder.md)
- [Server Tool Host](../tool-host/README.md)
