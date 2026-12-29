# Deployment

OLO is released for production use. See [production and security status](../../README.md#production-and-security-status)
for release selection, deployment requirements and current limitations.

- [Quickstart walkthrough](../getting-started/one-minute-quickstart.md): local evaluation.
- [Quickstart configuration and recovery](quickstart.md).
- [Docker Compose](../../deploy/compose/README.md): existing deployment helpers.
- [Optional shared cache](shared-cache.md): external Redis/Valkey for Docker Compose and Helm.
- [Deployment profiles](profiles.md): pinned, configuration-driven package provisioning.
- [Production preparation](production.md): separate services, external state and custody.
- [Device installation](device.md) and [secured devices](secured-device.md).

Marketplace hosting is not provided by these deployment helpers; see the
[Marketplace guide](../marketplace/README.md) for current scope.
