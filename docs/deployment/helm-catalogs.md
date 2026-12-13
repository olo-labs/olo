<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Helm distribution and cloud catalogs

The charts use Helm v3 application packages and OCI distribution:

| Chart | Purpose | OCI coordinate |
|---|---|---|
| `olo-toolgate` | Gateway and optional Control | `oci://ghcr.io/olo-labs/charts/olo-toolgate` |
| `olo` | Control/Gateway, LangGraph workers and trigger listener; devices optional and off by default | `oci://ghcr.io/olo-labs/charts/olo` |
| `olo-device` | Independent persistent Linux device pool | `oci://ghcr.io/olo-labs/charts/olo-device` |

Artifact Hub listings:
[OLO](https://artifacthub.io/packages/helm/olo/olo),
[ToolGate](https://artifacthub.io/packages/helm/olo-toolgate/olo-toolgate) and
[Device](https://artifacthub.io/packages/helm/olo-device/olo-device).
Use the installation guide packaged with the selected chart version and prepare
its external prerequisites before installing.

These are the public alpha/beta/RC/stable release paths. Development versions
(`-dev.<n>` and `-dev-branch-<branch>.<n>`) use `charts-dev/` instead of `charts/`
for all three charts. Register only the public release paths in Artifact Hub.
Container repositories remain shared, with exact channel-specific tags or
immutable digests. Chart publication metadata records the selected OCI path;
consumers should pin an explicit version. Existing published artifacts are not
moved or deleted by this routing change.

Packages contain a README, license/notices, a strict `values.schema.json` with
field titles/help, example values and optional Rancher `questions.yaml` and
`app-readme.md` presentation files. `Chart.yaml` provides maintainers, keywords,
icon, source/support/documentation links and Artifact Hub image/license/category
metadata. Image inventories and prerelease flags are derived from the packaged
version and registry, rather than stale source tags. No verified-publisher,
signature or provider certification badge is claimed without actual registration
and evidence. `python tools/release/catalog.py --check` checks generated help/forms.

## Provider-neutral installation

The default `olo` workloads need no host paths, privileged pods, node engine
socket, cloud credentials, cloud SDK or bundled storage/ingress operator. They
use non-root identities, resource requests/limits, readiness probes, disabled
service-account token mounts and standard Kubernetes Services/Ingress/NetworkPolicy/PDB/HPA resources.
Configure an existing ingress class, TLS Secrets and external PostgreSQL with
verified TLS. Optional Redis/Valkey is external. A StorageClass is needed only for
device pools or an explicitly selected persistent native-graph volume; blank
class names select the cluster default. A cloud controller/CSI driver must already
exist where the selected resources require one.

For direct Control TLS/mTLS, `olo.controlService.enabled=true` optionally creates
a standard TCP LoadBalancer Service on 443, targeting Control's TLS listener.
It does not terminate TLS or expose the management port. Supply the DNS/certificate,
appropriate source ranges and `core.control.networkPolicy.runtimeFrom` peers.
Provider-specific load-balancer annotations/class are optional user values; the
chart does not guess a provider or create cloud IAM permissions. Gateway uses the
configured standard TLS ingress, including its one read-only readiness route.

Configure existing Secret references in the setup form. Arrays such as trusted
hosts, tenant key projections, model origins and explicit network peers remain
typed in the schema and can be entered through the catalog's advanced YAML editor.
Forms do not mint credentials, create runtime grants or approve devices.
Model deployment IDs, ordered priority and vault references belong in ToolGate
Admin, not provider deployment forms.

`olo-device` requires privileged engine admission and Linux nodes. Install that
chart on a suitable pool/cluster or use separately managed devices; do not weaken
the default OLO workload policy to make every cloud/serverless tier accept engines.
Kubernetes API requirements and structural validation are not evidence of EKS,
AKS, GKE or any marketplace's runtime qualification. Perform the target-cluster
package/trigger acceptance described in the chart guides.

## Register once, then publish versions

Artifact Hub extracts chart metadata/README/license and indexes new versions
after registration. OCI repositories require **one registration per chart**:
register each coordinate above, with its actual public access and ownership.
For verified-publisher ownership, publish the real Artifact Hub-issued repository
ID and public owner metadata as the OCI `artifacthub.io` artifact; never invent an
ID, owner email or verification result. See the
[Artifact Hub OCI contract](https://artifacthub.io/docs/topics/repositories/helm-charts/).
The **Publish Artifact Hub repository metadata** workflow on main accepts the
chart name, its issued repository UUID, public owner details and an already
published version. It verifies an anonymous chart pull before publishing the
ownership metadata. Manual runs require the `main` branch,
`TOOLGATE_CI_ENABLED=true` and the `production-release` environment's protections.
They do not require an `RC:` PR title: ownership metadata publication is separate
from release-candidate admission. Run it separately for each registered chart; it does not
create a marketplace account, chart version or ownership approval.

### Repository badges and publisher status

The README's Shields.io badges use Artifact Hub's live repository endpoints.
Each badge displays the repository name and links to its packages. Adding this
Markdown does not request or establish any publisher or signing status:

```markdown
[![Artifact Hub: OLO](https://img.shields.io/endpoint?url=https%3A%2F%2Fartifacthub.io%2Fbadge%2Frepository%2Folo)](https://artifacthub.io/packages/search?repo=olo)
```

Use the corresponding repository name for `olo-toolgate` or `olo-device` in both
URLs when embedding their badges elsewhere.

| Indicator | Requirement and limit |
|---|---|
| Repository badge | Public registration and a working badge endpoint; links to catalog metadata. |
| Verified Publisher | Publish the issued repository ID in the OCI `artifacthub.io` metadata artifact, then confirm Artifact Hub has applied the status. Proves repository control. |
| Official | First obtain Verified Publisher, publish company-owned software under its Artifact Hub organization, provide a package README, and submit the upstream Official-status request. Artifact Hub maintainers decide whether to grant it; it is not a quality review. |
| Signed | Publish a chart signature supported by Artifact Hub and document how consumers verify the signer and exact chart digest. The current ownership-metadata publisher does not sign charts. GitHub build attestations and an `artifacthub.io` artifact do not establish this badge. |
| Security report | Artifact Hub scans the chart's declared container images with Trivy. Ratings depend on findings in those images; they do not qualify runtime authorization or deployment security. |

For publisher status, follow the
[repository requirements and Official request template](https://artifacthub.io/docs/topics/repositories/).
Transfer company-owned registrations to the Artifact Hub organization before
applying for Official status; the GitHub publisher name alone does not establish
organization ownership in Artifact Hub. Registration IDs belong to the existing
registrations and remain the inputs to the metadata workflow after a transfer.

For OCI repositories, Artifact Hub currently checks whether the chart-version
list changed before reading repository metadata. A metadata-only publication
may therefore leave verification pending even as the displayed polling countdown
restarts. Check the actual last-processed timestamp and status. If ownership
metadata remains unapplied, request reprocessing from the Artifact Hub maintainers
or confirm it is applied after the next real chart release. Preserve immutable
release bytes and existing registrations. See the
[OCI tracker digest calculation](https://github.com/artifacthub/hub/blob/master/internal/repo/manager.go)
and [tracker processing order](https://github.com/artifacthub/hub/blob/master/internal/tracker/tracker.go).

Chart signing requires the trust-design review described in
[Contributing](../../CONTRIBUTING.md#design-and-implementation) before changing
the release pipeline. The reviewed design must define signer identity, protected
publication permissions, immutable digest selection, consumer verification and
failure behavior. Confirm Artifact Hub detects the published signature before
claiming its Signed status. Image vulnerability remediation requires scanning the
replacement image digests and publishing a qualified release; changing badge text
or disabling scanning does not resolve findings. See
[Artifact Hub security reports](https://artifacthub.io/docs/topics/security_report/).

Rancher recognizes `questions.yaml`/`app-readme.md` in its catalog workflow. Add
the chart repository using the target Rancher version's supported OCI/Helm catalog
configuration; packaging those files alone does not register it. See
[Rancher chart guidance](https://ranchermanager.docs.rancher.com/how-to-guides/new-user-guides/helm-charts-in-rancher/create-apps).
Other marketplaces may require their own account, submission manifest, licensing
review or provider-specific qualification. There is no universal annotation that
automatically enrolls a chart in every cloud marketplace. Use the packaged schema,
README and standard OCI artifacts as the reusable integration inputs.
