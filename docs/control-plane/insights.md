# Operator Insights

Operator Insights shows installation operators how tools are used and how they behave across every tenant: call
volume, outcomes, latency, retries, admission denials, and the history of any one invocation. It is not shown to
callers. Tenant administrators with tenant-wide `audit.read` can use the narrower Admin Analytics page described below. Design: [Operator Insights](insights.md).

Insights records metadata only. Tool arguments, outputs, secrets and fencing tokens are never stored.

## Modes

One setting, the same for Control and every Gateway:

| `TOOLGATE_INSIGHTS_MODE` | Effect |
| --- | --- |
| `NONE` (default) | Nothing is written. No Insights table is touched and the projector does not run. |
| `BASIC` | Each state-changing ledger transition writes one fact row in the same transaction. Control projects facts into summaries and aggregates; Gateways send admission counters. |
| `DETAILED` | As `BASIC`, plus span trees for failed, slow and sampled calls ([Spans](#spans-detailed)). |

Invalid values stop startup. Platform tracing (`toolgate.control.trace-export-enabled`) is unaffected by the mode.

**Cost on the execution path.** In `BASIC`/`DETAILED` every state-changing transition does one extra `UPDATE` (the
per-invocation fact sequence) and one `INSERT` (the fact) inside its transaction. Like the audit row, a failure of
that write fails the transition, which retries normally. Everything else (projection, retention, queries, counter
delivery) runs in the background and can never fail or delay a call.

## Control settings

| Property (environment) | Default | Meaning |
| --- | --- | --- |
| `toolgate.control.insights.mode` (`TOOLGATE_INSIGHTS_MODE`) | `NONE` | Collection mode |
| `toolgate.control.insights.fact-retention-days` (`TOOLGATE_INSIGHTS_FACT_RETENTION_DAYS`) | 7 | How long transition facts of finished invocations are kept (0–30, at most summary retention) |
| `toolgate.control.insights.summary-retention-days` (`TOOLGATE_INSIGHTS_SUMMARY_RETENTION_DAYS`) | 30 | Invocation and attempt summaries (1–90) |
| `toolgate.control.insights.max-summary-rows` (`TOOLGATE_INSIGHTS_MAX_SUMMARY_ROWS`) | 2,000,000 | Per-tenant summary quota |
| `toolgate.control.insights.minute-retention-hours` | 48 | Minute aggregates |
| `toolgate.control.insights.hour-retention-days` | 90 | Hour aggregates and admission counters |
| `toolgate.control.insights.day-retention-days` | 396 | Day aggregates |
| `toolgate.control.insights.interval-ms` | 2000 | Projector cadence |
| `toolgate.control.insights.spans.sample-ratio` (`TOOLGATE_INSIGHTS_SPAN_SAMPLE_RATIO`) | 0.1 | DETAILED: share of normal calls whose spans are kept (0–1) |
| `toolgate.control.insights.spans.slow-ms` (`TOOLGATE_INSIGHTS_SPAN_SLOW_MS`) | 5000 | DETAILED: calls at least this slow end to end are always kept |
| `toolgate.control.insights.spans.buffer-mib` (`TOOLGATE_INSIGHTS_SPAN_BUFFER_MIB`) | 64 | DETAILED: memory for undecided spans, per Control replica |
| `toolgate.control.insights.spans.retention-hours` (`TOOLGATE_INSIGHTS_SPAN_RETENTION_HOURS`) | 72 | DETAILED: how long kept spans are stored |
| `toolgate.control.insights.otlp.endpoint` (`TOOLGATE_INSIGHTS_OTLP_ENDPOINT`) | empty | OTLP/HTTP base URL for export; empty disables it ([Export](#export)) |
| `toolgate.control.insights.otlp.service-name` (`TOOLGATE_INSIGHTS_OTLP_SERVICE_NAME`) | `olo-toolgate` | `service.name` of exported data |
| `toolgate.control.insights.otlp.environment` (`TOOLGATE_INSIGHTS_OTLP_ENVIRONMENT`) | empty | `deployment.environment.name` of exported data |

Insights rows do not count toward a tenant's storage capacity, so they can never make a tenant's own writes fail.
Retention and the quota bound them instead.

## Gateway settings

Set `TOOLGATE_INSIGHTS_MODE` on each Gateway, or `"insights": {"mode": "BASIC", "gatewayId": "gw-eu-1"}` in its
configuration file. `gatewayId` names the Gateway in gap reports; it defaults to the host name.

The Gateway counts requests it answers without starting an execution: `UNAUTHENTICATED` (401), `POLICY_DENIED`
(403), `RATE_LIMITED` (429), `INVALID_REQUEST` (400) and `APPROVAL_REQUIRED`. It sends closed minutes to Control every
10 seconds as numbered batches, and a final batch on graceful shutdown. Counters are **best-effort**:

- memory is bounded (4,096 counters, 64 undelivered batches); anything dropped is reported as `droppedRequests`;
- a skipped sequence, or a Gateway process that stops without its final batch, appears in the status as a source gap
  (at most ten seconds of that Gateway's denials can be missing).

## The operator API

Control serves the Insights API on its own HTTPS listener, off unless configured. It is separate from tenant
ingress (8082) and the probe port (9092), and accepts only clients presenting a certificate from the operator CA. No
tenant credential is accepted.

| Property (environment) | Meaning |
| --- | --- |
| `toolgate.control.insights.operator.port` (`TOOLGATE_INSIGHTS_OPERATOR_PORT`) | Listener port; unset disables the listener |
| `toolgate.control.insights.operator.host` (`TOOLGATE_INSIGHTS_OPERATOR_HOST`) | Bind address, default `127.0.0.1` |
| `toolgate.control.insights.operator.certificate-path` | Server certificate (PEM) |
| `toolgate.control.insights.operator.private-key-path` | Server private key (PEM) |
| `toolgate.control.insights.operator.client-ca-path` | Operator CA (PEM); only certificates it signed are accepted |

Keep the operator CA private key offline and issue one short-lived client certificate per operator. Every request is
logged to the `toolgate.audit.insights` category with the certificate subject, method, path, tenant filter and status;
search values are never logged. Self-hosted installations configure the listener the same way for their own operators.

| Request | Returns |
| --- | --- |
| `GET /insights/v1/status` | `InsightsStatus`: mode, projector backlog, tenants over quota, source gaps |
| `GET /insights/v1/series?granularity=MINUTE\|HOUR\|DAY&from=&to=[&groupBy=TOOL\|CLIENT][&tenant=][&tool=\|&client=]` | `InsightsSeries`: per-bucket calls, durations and histograms by outcome, plus admission counts |
| `GET /insights/v1/invocations?from=&to=&tenant=[&tool=][&client=][&outcome=][&after=][&limit=]` | `InsightsInvocationPage`, newest first |
| `GET /insights/v1/invocations?from=&to=&search=ID` | Search across tenants by invocation, execution, tool-call, session or agent-run ID |
| `GET /insights/v1/invocations/{tenant}/{id}` | `InsightsInvocationDetail`: summary, attempts and, while facts are kept, transitions |
| `GET /insights/v1/sessions?tenant=&from=&to=[&after=][&limit=]` | `InsightsSessionPage`: the tenant's sessions with calls in the range, most recent activity first, and how many calls declared no session |
| `GET /insights/v1/sessions/timeline?tenant=&session=` | `InsightsSessionTimeline`: the session's calls and the calls nested under them |
| `POST /insights/v1/rebuild` (`InsightsRebuildRequest`) | Recomputes a tenant's aggregates for up to 31 days from its summaries; `dryRun` only compares |

Schemas: [insights.schema.json](../../packages/contracts/schemas/v2/insights.schema.json). Series cover at most 2,000
buckets. Percentiles come from merged histograms, never from averaged percentiles; compute p95 only with 20 or more
samples and p99 with 100 or more.

## The Insights page

Open `https://<operator-host>:<port>/` in a browser that holds an operator client certificate; the listener redirects
to the page. The page and its assets are served only by the operator listener. The tenant console never serves it,
and its data requests go to the same origin, so the certificate authenticates them too.

- **Status** comes first. With `NONE` the page explains how to enable Insights and requests nothing else. If the
  status cannot be read it offers a retry, rather than showing an empty dataset.
- **Overview:** logical calls, success rate (succeeded ÷ (succeeded + failed), with the counts), failures with
  partial and unknown outcomes, p50/p95/p99 with the number of measured calls, and admission denials. The page warns
  when admission counters have gaps.
- **Calls by outcome** and **Execution duration**: hourly or per-minute UTC buckets chosen from the range, hover
  details, and a table view for each chart. Buckets past retention are marked expired, never drawn as zero, and a
  bucket with too few samples has no percentile point.
- **Busiest tools:** select one to filter the page by it.
- **Invocations:** browse a tenant's calls by outcome, or find a call in any tenant by its invocation, execution,
  tool-call, session or agent-run ID. The detail window shows identity and correlation (with copy buttons; declared
  IDs are marked as unverified), timing, every attempt with its execution ID, the span waterfall (DETAILED), and the
  ledger transitions while they are retained. When a call has no spans, the window says why: not collected, still
  being decided, not in the sample, dropped under memory pressure, or past span retention.
- **Sessions:** with a tenant filter, the tenant's sessions in the range with their calls, outcomes, agent runs and
  tools, and how many calls declared no session. Opening a session shows its timeline (see [Sessions](#sessions)).

## Sessions

A session is the `sessionId` a caller declares on its calls ([Operator Insights](insights.md)). It groups an agent's work across many
requests. It is not the MCP transport session (`Mcp-Session-Id`), and it is never verified.

A caller can also declare that a call is nested under an earlier one, for example a sub-agent's calls under the call
that started it:

- `_meta` key `io.ololabs.toolgate/parentInvocationId`, or the header `Toolgate-Parent-Invocation-Id`;
- the value is the parent's invocation ID, which every tool result names in `_meta` as
  `io.ololabs.toolgate/invocationId`.

Control keeps a parent only when it is another invocation of the same tenant that still exists in the ledger. Anything
else is dropped, never rejected, so a wrong or foreign ID cannot fail a call or link into another tenant. Like other
declared IDs, a parent never affects authentication, routing, policy or approval.

The session timeline shows every retained call with that session ID, plus calls that declared one of them as parent,
down to eight levels, so nested work appears even when it did not repeat the session ID. It holds at most 1,000 calls
and says when more exist. Each call is a bar from acceptance to its terminal time:

- overlapping bars are calls that ran in parallel; the header gives the most calls running at once;
- indentation is declared nesting;
- a call still running is striped and reaches the session's last recorded activity.

The sessions list counts calls by acceptance time in the selected range. Calls that declared no session are counted
separately, so the coverage gap is visible. Sessions are built from call summaries, so they follow summary retention.

## Spans (DETAILED)

In `DETAILED` each component reports timing spans for a call to Control. A span holds only identifiers, timing, a
status, and where relevant a route ID, HTTP status or allowlisted error code. It never holds arguments, results, URLs,
headers or free text.

| Span | Reported by | Covers |
| --- | --- | --- |
| Gateway request | Gateway | The MCP request, end to end |
| Gateway authorize | Gateway | Authorization with Control |
| Gateway dispatch | Gateway | Waiting for the Tool Host or client device |
| Host execute | Tool Host | One attempt; the span the tool receives as its trace parent |
| Route call | Tool Host | One brokered route call (route ID, status, timing) |
| Client execute | Client device | One relayed run on a device |

The Gateway asks executors for spans by setting `collectSpans` on the dispatch, and Control sets it on relayed device
tasks. Executors send spans after the run, in the background. A failure to send never changes a result.

Control authenticates every sender. The Gateway posts with its Gateway credential. A Tool Host or device posts with
its own device certificate, and only for invocations it was assigned. Control refuses span names that do not belong
to the sender. It removes an execution ID that does not match the current attempt, and it overwrites `source` with
the authenticated sender.

**Tail sampling.** Control buffers each call's spans in memory until the call finishes, then decides once, the same
way on every replica:

- kept: the call `FAILED`, was `PARTIAL` or `OUTCOME_UNKNOWN`, was `CANCELLED` after an attempt started, or took at
  least `slow-ms` end to end;
- otherwise kept when a hash of the invocation ID falls below `sample-ratio`, so retries and replicas agree.

A call still running past `slow-ms` is kept early. Its later spans are stored as they arrive, and all of them are
exported when it finishes. A call that never finishes is closed as kept after ten minutes. When the buffer is full,
streamed spans waiting for export are given up first (they stay stored). Then the oldest undecided calls are decided
early by the hash alone, and calls that lose are marked `DROPPED`. A span that arrives after its call was decided is
decided again by the same rule. Kept spans are stored for `retention-hours`.

## Export

When `TOOLGATE_INSIGHTS_OTLP_ENDPOINT` is set, Control sends kept spans and per-minute metrics as OTLP/HTTP JSON,
normally to an OpenTelemetry Collector that forwards to Datadog, New Relic or both. Ready-made Collector configs,
metric and span names, and starting queries are in [`deploy/insights/collector`](../../deploy/insights/collector/README.md).

- Execution spans are named `execute_tool {tool}` with `gen_ai.tool.name` and `gen_ai.tool.call.id`, following the
  OpenTelemetry GenAI conventions.
- Metrics are `toolgate.insights.calls`, `toolgate.insights.duration` (histogram) and `toolgate.insights.admissions`,
  all delta. A tenant's minute is claimed under its lock before it is sent, so replicas never send it twice. A
  correction after export is not re-sent.
- Export is asynchronous and bounded: 20,000 queued spans, exponential backoff, oldest dropped first. It never
  delays a call or the projector.
- Exported data is cross-tenant operator data. Keep the Collector in Control's trust zone and do not expose its port.


- **Facts.** One immutable row per state change, numbered per invocation on the ledger row. Lease renewals write none.
- **Projector.** Every few seconds Control projects each tenant in that tenant's own write transaction, so two Control
  replicas never project one tenant at once. Facts are applied strictly in order; a missing number holds that
  invocation back and is counted. A checkpoint stores what each invocation contributes to the aggregates, so a later
  change (a retry, a reconciled `OUTCOME_UNKNOWN`) subtracts it exactly; nothing is counted twice.
- **Outcomes.** `PENDING_APPROVAL`, `IN_PROGRESS`, `SUCCEEDED`, `FAILED`, `PARTIAL`, `CANCELLED`, `EXPIRED` and
  `OUTCOME_UNKNOWN`, from the ledger state. Failures whose deadline had passed are `TIMEOUT`; other failures are
  `TOOL_ERROR`.
- **Attempts.** Each transition into `EXECUTING` starts an attempt, with the execution ID derived from that attempt's
  fencing token. A re-queue ends the attempt as failed.
- **Timing.** All times are Control commit times. Queue time runs from the first `QUEUED` to the first `EXECUTING`;
  execution time is the last attempt's; end-to-end runs from acceptance to the first terminal state.
- **Aggregates.** Calls and duration histograms per tool and per client (binding), at minute, hour and day. Buckets
  use the invocation's acceptance time, so a late outcome corrects the bucket it started in. A correction to a bucket
  past its retention is skipped.

## Retention, quota and rebuild

Every minute the projector also applies retention for each tenant. It deletes the facts and checkpoint of a finished
invocation together, after fact retention; summaries after summary retention; and aggregates per granularity. If a
tenant reaches the summary quota, new summaries of finished invocations stop until it falls below 90% of the quota.
Aggregates stay exact, because checkpoints are kept. Status reports the tenant as suspended.

`POST /insights/v1/rebuild` with `dryRun: true` compares the live aggregates with a recomputation from summaries and
reports how many cells differ. With `dryRun: false` it replaces the differing cells. It is refused for ranges older
than summary retention and for tenants currently over quota, because their summaries are incomplete.

## Performance microbenchmark

Run the opt-in microbenchmark from the repository root:

```sh
TOOLGATE_INSIGHTS_BENCHMARK=1 ./gradlew :control-plane:test --tests io.ololabs.toolgate.control.InsightsBenchmarkTest
```

In PowerShell, set `$env:TOOLGATE_INSIGHTS_BENCHMARK = '1'` first and replace
`./gradlew` with `.\gradlew.bat`. Without the opt-in, JUnit marks the benchmark as skipped
and produces no measurement, even when the Gradle task succeeds.

With `CONTROL_TEST_URL` unset, the benchmark runs on SQLite only. To include PostgreSQL,
use the disposable instance from the [isolated test database setup](../../tools/control/check.py)
or an equivalent instance you explicitly own. Set `CONTROL_TEST_URL` to a test JDBC URL such as
`jdbc:postgresql://127.0.0.1:<port>/control?sslmode=disable` and set `CONTROL_TEST_PASSWORD` locally.
The `control_migrator` role needs `CREATEDB` to create the temporary benchmark databases and run
the migrations. `control_app` uses the same test password and belongs to `toolgate_control_runtime`
for application access. The benchmark leaves its databases behind, so use a disposable instance
and never point it at production.

Generated reports go to `apps/control-plane/build/insights-benchmark/`
(`sqlite.json` and, when included, `postgresql.json`). Keep these reports out of Git.
The single-threaded transition timings compare `NONE` and `BASIC`. The report also includes
a separate span CPU measurement in `DETAILED`. These local measurements do not establish
`DETAILED` transition overhead or end-to-end p99 acceptance.

## Limits of this release

- An endpoint client that predates relayed trace context (it does not send `Toolgate-Client-Features:
  remote-task-context.v1`) runs relayed calls without trace or execution context and reports no client span. Insights
  does not yet mark these attempts.
- [Issue #214](https://github.com/olo-labs/olo/issues/214) tracks measurement of the Operator Insights
  overhead budgets on production-like hardware. Follow the [performance guidance](../operations/performance.md)
  and attach measured results to the qualification PR or its CI artifacts.

- Span decisions are kept per Control replica. A call whose spans reach two replicas may be kept on one and decided
  on the other; both apply the same rule, so they agree except under memory pressure.
- Sessions and parents are caller-declared. Insights shows them as declared and cannot detect a caller that reuses
  a session ID for unrelated work.
- A parent must be accepted before its child declares it; a parent ID that is not yet in the ledger is dropped.
- An execution ID is kept only on spans of the current attempt. Spans of an earlier attempt that arrive late lose it.
- The cause of a failure is inferred: a failure after the invocation's deadline is a timeout. `not_started`
  refusals are not yet distinguished from tool errors.
- `INPUT_REQUIRED` and `CANCEL_REQUESTED` do not change the ledger state, so they write no fact.
- Admission counters do not include kill-switch refusals separately.

## Tenant analytics in Admin

The Admin portal includes **Audit > Analytics** for administrators with tenant-wide
`audit.read` permission. It shows call counts, outcomes, execution latency, attributed
admission denials, and busiest tools for the last 24 hours, 7 days, or 30 days.
Collection must be enabled with `BASIC` or `DETAILED`; no operator certificate is
needed for this page.

`GET /api/control/v1/analytics?from=<unix-ms>&to=<unix-ms>` authenticates the existing
Admin bearer token and derives the tenant exclusively from that verified identity.
It rejects `tenant` and `tenantId` query parameters. Permissions are checked against
current tenant configuration on every request. The response contains `tenantId`,
collection `mode`, an aggregate `series`, and a tool-grouped `tools` series.
Ranges must end at or before the current time and span at most 31 days.

Only `control_insights_cells` and `control_insights_admissions` provide analytics
data. Both require `tenant_id`; every read uses an equality filter for the verified
tenant inside that tenant's database transaction, with PostgreSQL forced RLS as an
additional boundary. Missing, unknown, or other-tenant attribution cannot contribute.
Installation-wide metrics, operator status, cross-tenant search, and rebuild controls
are not exposed through this API. Empty results never fall back to global data.


Select a tool link in **Busiest tools** to drill into that tool's tenant-scoped
calls, outcomes and latency. Links use `#analytics?tool=<encoded-tool-id>` and
support browser back/forward. The detail view lists recent invocations, outcome,
execution duration and declared session, with paging and an **All tools** link.
The API accepts optional `tool` and `after` filters; both remain bound to the
verified tenant and the current `audit.read` permission. Unknown tools return
empty results; they never fall back to unfiltered or other-tenant data.
Tool-filtered views omit admission counts because the current series API does
not expose tool-filtered admission aggregates.
