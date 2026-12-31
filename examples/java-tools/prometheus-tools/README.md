<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Prometheus diagnostics

This [Java SDK example](../README.md) uses three read-only endpoints of the
[Prometheus HTTP API v1](https://prometheus.io/docs/prometheus/latest/querying/api/).
Each invocation makes at most one GET. It cannot change alert rules, send
alerts or execute caller-supplied PromQL.

| MCP tool | Input | Output |
| --- | --- | --- |
| `prometheus.metrics.instant` | `queryName`, optional ISO 8601 `at`, optional `limit` and `cursor` | Vector items (labels, numeric epoch seconds, string sample value), warnings, truncation and continuation |
| `prometheus.metrics.range` | `queryName`, ISO 8601 `start` and `end`, optional `stepSeconds` (default 60), `limit` and `cursor` | Matrix items (labels and timestamp/value samples), warnings, truncation and continuation |
| `prometheus.alerts.list` | Optional `limit` and `cursor` | Approved active alerts (name, state, optional activeAt, labels and optional summary), truncation and continuation |

All evaluation times require an explicit UTC offset when supplied. If the
instant time is omitted, the tool uses its current instant and carries that
time in the continuation. Sample timestamps are epoch seconds, including
fractions. Sample values stay strings, including `NaN`, `+Inf` and `-Inf`.
The first version supports float samples in vector and matrix responses.
Scalar, string and results containing native histogram samples return an error. A missing
alert timestamp or summary remains absent.

## Configure Prometheus

Use a dedicated identity with access only to the read endpoints below on the
approved controller or its authenticated proxy. Prometheus itself does not
provide per-query authorization; restrict exposed data and tenant access at
the proxy/provider as appropriate. Never give this identity administration,
rule-management or lifecycle access. Deploy these values outside tool arguments.

| Setting | Kind | Value |
| --- | --- | --- |
| `PrometheusApiHost` | Destination | HTTPS hostname of a root-mounted Prometheus API or proxy, e.g. `metrics.example.org` |
| `NamedQueries` | Global (object) | Map of exact names to fixed PromQL expressions. Up to 100 names; each used expression must be nonempty and at most 8192 UTF-8 bytes. Empty denies queries. |
| `AllowedAlertNames` | Global (string) | Comma-separated exact alert names, e.g. `OrdersHighErrorRate`. Empty denies alerts before a request. |
| `MaxSeries` | Global (int) | 1–100, default 100. Used for preflight range budget and maximum returned series. |
| `PrometheusAuthorization` | Secret | Complete provider-required Authorization value, such as `Bearer <token>` or `Basic <base64>`, provisioned by an administrator for all three routes |

Choose fixed named expressions that return only intended data and have been
reviewed for query cost, label exposure and tenancy. Names are 1–128 ASCII
letters, digits, underscores, dots, colons or hyphens. The tool never concatenates
caller input with PromQL. Use credential custody and broker injection; do not
embed a live credential in a development file. When rotating or renewing a
credential, provision the new complete value, verify access, and revoke the
old value at the provider. This example assumes an authenticated installation
and does not require a live account for its tests.

The API is targeted at the documented v1 routes; no specific Prometheus
release or authenticated proxy has been certified. The API responses are
untrusted data. Authorization-shaped Basic/Bearer values in labels, warnings,
summaries and provider error details are masked before results are exposed.
Metrics and annotations may still contain sensitive information, including
bare tokens; restrict the account and grants accordingly.

## Limits, pagination and errors

All three routes have a 10-second timeout, 32 KiB request cap, 256 KiB
response cap and a 30-second invocation deadline. Metric queries ask
Prometheus for a timeout of 8 seconds. The inclusive range cannot exceed
24 hours. Both endpoints are truncated to milliseconds after validating the
original order and window; the effective range is used for the request, sample
bounds, point budget and cursor scope. Steps must be 1–86400 seconds. Before
any request, the tool checks
that `(floor(windowSeconds / stepSeconds) + 1) * MaxSeries <= 10000`.
A provider response above the configured series ceiling, above the requested
point count for a series, or above 10000 total samples fails explicitly with
`RESULT_LIMIT`. A response above the byte cap fails through the SDK.
The administrator should also enforce query-cost and concurrency limits
on Prometheus itself.

Default page size is 20 series or alerts, maximum 50. All samples of each
returned series stay together and the maximum query budget applies to the
whole response before paging. A valid shortened result has `truncated=true`
and an opaque cursor. Pass it to the same tool with the same query, time
(if previously provided), range and step. The page size may change.
Prometheus does not provide remote pagination for these routes. Each page
re-reads the bounded response, repeats access checks and verifies its
curated item snapshot. Alerts are sorted deterministically by their curated
fields before pagination, so provider reordering alone does not invalidate an
alert cursor. If curated items change (or metric series are reordered) between
calls, the continuation is refused with `INVALID_ARGUMENT`; restart from the
first page. A cursor identifies an offset, never grants access.

The tool accepts only approved names and filters alerts by their
`labels.alertname` before exposing them. Unapproved resources produce
`RESOURCE_NOT_ALLOWED` before lookup. A provider 404 maps to `NOT_FOUND`.
Other non-success HTTP statuses and connection/timeout errors retain SDK
upstream errors. A successful HTTP response with Prometheus `status:error`
returns `PROMETHEUS_ERROR` with bounded provider type/detail when present.
Malformed JSON, wrong result types and invalid response fields return
`INVALID_RESPONSE`. Empty successful results remain empty. Warnings on
metric successes are preserved as bounded strings, including on pages.
Oversized metadata or unsupported sample shapes fail explicitly.

## Build and test

From the repository root with JDK 21 and the repository Rust toolchain:

```sh
./gradlew --configure-on-demand publishJavaSdkLocally
cargo install --path tool-sdk/cli --locked
export ORG_GRADLE_PROJECT_toolgateSdkRepo="$PWD/build/sdk-repo"
cd examples/java-tools/prometheus-tools
./gradlew check toolgatePackage
pkg=build/toolgate/prometheus-tools-0.1.0.olotool
toolgate validate "$pkg"
toolgate verify "$pkg"
unzip -o "$pkg" artifacts/tool.jar -d build/standalone
```

The code targets Java 17. The check prepares the ignored `toolgate.dev.json`
from the fictional example only when missing. The recorded exchanges and
SDK examples run offline, without a live vendor account. The build does not
start any HTTP fixture.

## Standalone smoke test

Serve the fictional response bodies from `src/main/resources/exchanges/`
on the loopback port 18090. Map `/api/v1/query` to `instant.json`,
`/api/v1/query_range` to `range.json`, and `/api/v1/alerts` to
`alerts.json`. Require the fictional Authorization value from the example
settings and compare the recorded queries. Also return a synthetic HTTP 403
for a test instance of a provider denial.

Start `./gradlew -q --console=plain toolgateDev` in the module directory.
Repeat with the extracted jar and the following stdio client configuration
(replace both paths with absolute paths):

```json
{
  "mcpServers": {
    "prometheus": {
      "command": "java",
      "args": ["-jar", "/absolute/path/to/build/standalone/artifacts/tool.jar"],
      "env": {
        "TOOLGATE_MODE": "development",
        "TOOLGATE_DEV_JSON": "/absolute/path/to/toolgate.dev.example.json"
      }
    }
  }
}
```

In the current SDK, discover with MCP `server/discover` (protocol
2026-07-28), then call `tools/list`. Check these fictional tool calls:

- `prometheus.metrics.instant` with
  `{"queryName":"orders-error-rate","at":"2026-10-13T10:00:00Z"}`
  returns the sample `"0.125"` for `job=orders-demo`, at timestamp
  1791885600, with the fixture warning.
- `prometheus.metrics.range` with the same name and start, and end
  `2026-10-13T10:01:00Z`, returns the sample strings `NaN` and `+Inf`.
- `prometheus.alerts.list` returns only `OrdersHighErrorRate`.
- Try an unapproved query name and an over-budget range; verify zero outbound
  requests. Check that a fixture HTTP 403 is an error, not a success.

## Governed use

Follow the [deployment guide](../../../TOOL-SDK-GUIDE.md#13-run-it-under-toolgate).
Upload the verified archive to Server packages and deploy that same digest
to a Java-capable Tool Host. Configure the destination, named queries,
series ceiling, alert allowlist and secret in deployment custody; enable
the deployment and allow its digest. Grant the test group only
`examples.prometheus/metrics.instant`, `examples.prometheus/metrics.range`
and `examples.prometheus/alerts.list` as required. Discover the granted
tools and call them against an approved test controller. Verify the query
and alert state against the provider, test an unknown query with no network
request, and remove a grant to confirm the client can no longer call it.
The production destination and credential must never be supplied by the caller.
