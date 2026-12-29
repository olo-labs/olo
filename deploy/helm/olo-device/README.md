<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# OLO Linux device pool

`olo-device` installs an independent pool of Linux devices connected to an existing
OLO Control/Gateway installation. Install it separately, in another namespace or
cluster, or opt into the `devices` dependency of the `olo` chart. Each device must
enroll and receive its own current approval and runtime grants.

## Prerequisites and configuration

Use Kubernetes 1.32 or newer, Linux nodes allowing privileged container engines,
a default or selected ReadWriteOnce StorageClass and trusted HTTPS connectivity
to the existing Control discovery/enrollment origin. No cloud API or node driver
is installed. The private Docker engine is privileged and shares the node kernel;
use a dedicated approved node pool. A tier refusing privileged pods cannot host
this device chart. There is no mounted node Docker socket or open TCP engine API.

Provide existing Secrets in the device release namespace:

| Value | Required content |
|---|---|
| `caSecret` | `ca.crt`, trusting the configured discovery/enrollment origin |
| `executionSecret` | `execution.json`, containing the current device `execution` and `deployment` contracts |

The execution document references `/usr/bin/docker`, the pod-local endpoint
`unix:///var/run/docker.sock` and `/var/lib/olo-toolgate/runtimes`. Configure the
confined files area and approved **public** release/organization keys. It must not
carry a pre-enrolled private device identity. Use the existing
[runtime configuration](../../../docs/client/local-runtimes.md) and
[signed package deployment](../../../docs/client/package-deployment.md) contracts.
The protected loader rejects symlinks, so this Secret file is bind-mounted with
`subPath`; restart pods explicitly after changing it.

```yaml
replicaCount: 2
gatewayUrls: [https://control.example.com]
caSecret: olo-device-ca
executionSecret: olo-device-execution
storage:
  size: 20Gi
  storageClassName: '' # Use the cluster default; no provider-specific name assumed.
```

Configure `networkPolicy.controlTo`, `gatewayTo`, `registryTo`, `artifactTo` and
`dnsTo` for the actual endpoints. Empty peer lists deny external egress when the
cluster plugin enforces NetworkPolicy. Default HTTPS egress uses port 443; custom
ports require a reviewed additional NetworkPolicy. Use `nodeSelector`,
`tolerations` and `affinity` for the approved pool. Private runtime images require
administrator-controlled preloading into **each** private engine; Control's push
credentials are not exported to devices.

After chart publication:

```sh
helm upgrade --install linux-devices oci://ghcr.io/olo-labs/charts/olo-device \
  --version VERSION --namespace olo-devices --create-namespace \
  -f device-values.yaml
```

## Identity, scaling and recovery

The default pool has two StatefulSet ordinals. Each has its own retained PVC for
the protected configuration, generated device key, journals, files and engine
storage. New ordinals generate/enroll separately. Scaling down retains their
claims; scaling back up reuses the same ordinal's identity. Never clone a claim
or attach one identity to two active devices. Revoke a device before retiring
its claim. StorageClass reclaim policy and backup custody remain operator-owned.

Updates use `OnDelete`: drain and explicitly restart each ordinal after a chart or
image change. Pending enrollment does not block creation of other ordinals.
Readiness requires the native client's current ready state, not just a running
engine. Missing approval, revoked grants and uncertain effects retain the current
denial/reconciliation behavior; restarting never authorizes an effect replay.

Assign signed packages to the intended device IDs/groups in ToolGate Admin and
wait for actual applied/self-test evidence. Configure the trigger source, publish
the reviewed workflow/dispatch binding and verify its admitted LangGraph run.
Files are per-device, not automatically copied across ordinals. Independent
engines/volumes do not establish registered-device or end-to-end qualification.
