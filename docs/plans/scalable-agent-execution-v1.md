<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# OLO horizontally scalable agent execution — V1 plan

Status: proposed architecture for review and implementation qualification.
V1 is this plan's design version, not a release or a statement of implemented
capability. Capacity figures are examples and proposed targets, not benchmarks.
The source implementation has not been audited against this proposal.

## Goal and scope

Scale client admission, tool execution, workflow workers, device-event ingestion
and Control APIs independently while preserving current runtime authority,
durable workflow recovery and tenant isolation. Automated execution must continue
without the optional Admin plane when no human action is required.

This plan owns the proposed scaling topology and its acceptance criteria. Reuse
the current [component boundaries](../architecture/component-map.md),
[workflow contracts](../architecture/workflows.md),
[trigger contracts](../architecture/triggers.md) and
[security invariants](../security/security-invariants.md). Coordinate remaining
work with the [workflow](workflows.md), [trigger](triggers.md) and
[execution security](zero-trust-tool-execution.md) plans rather than introducing
parallel implementations. Runner denotes the logical workflow-execution role;
mapping it to the current runtime is an implementation-review task.

Review authority, persistence and public-contract changes before implementation.
Use current contracts and fresh initialization schemas; this plan does not add
old-format support, database conversion or upgrade paths. Recovery within the
current schema remains required.

## Proposed deployment boundaries

![V1 cluster deployment: Admin, Gateway, Execution, Control and shared services](assets/scalable-agent-execution-v1.png)

The large blocks separate responsibilities and independently deployable pools.
They do not require separate physical clusters. Containers may be scheduled
across worker nodes; node placement, failure domains and autoscaling policies
still require qualification. Actor means a logical responsibility, not a required
actor-framework runtime. Container counts in the image are illustrative.

| Plane | Proposed deployments | Communication and ownership |
|---|---|---|
| Admin, optional | Admin ingress, UI/service replicas | Humans configure and approve through Control APIs; no direct Control database access |
| Gateway | External Gateway, Internal Tool Gateway, event consumers | Client authentication/routing, governed tool invocation and all NATS device communication |
| Execution | Runner replicas and workflow dispatch through Kafka | Consume work, claim durable execution through Control, invoke tools through Internal Gateway |
| Control | Stateless API replicas, Control-owned relay replicas, private state | Current authority, grants, permits, leases, workflow/human state and transactional outbox |
| Shared device/configuration services | NATS/JetStream and standalone configuration Redis | Durable device transport and active configuration versions |

Kafka and PostgreSQL are stateful infrastructure even when drawn inside their
logical ownership planes. Replicating application containers does not replicate
their authoritative state or remove shared database and Redis limits.

### Logical communication diagram

This Mermaid view complements the approved deployment image with explicit
communication edges. Load balancing and service discovery are represented by
the pool endpoints rather than separate boxes.

```mermaid
flowchart TB
    Clients[AI agents / applications / MCP clients] --> External[External Gateway pool]
    Humans[Administrators / approvers] --> Admin[Optional Admin pool]
    Admin --> Control[Control API pool]
    External --> Control
    Runner[Runner pool] --> Internal[Internal Tool Gateway pool]
    Runner --> Control
    Internal --> Control
    Control --> Pool[PgBouncer transaction pool]
    Pool --> DB[(Control PostgreSQL / transactional outbox)]
    DB --> Relay[Control-owned sharded relay pool]
    Relay --> Kafka[(Kafka cluster)]
    Kafka --> Runner
    External --> NATS[(NATS / JetStream cluster)]
    Internal --> NATS
    Devices[Cloud / on-premises / edge devices] <--> NATS
    NATS --> Events[Gateway event-consumer pool]
    Events --> Control
    External -. Active-version GET .-> Redis[(Standalone configuration Redis)]
    Internal -. Active-version GET .-> Redis
    Control -. Version publication .-> Redis
```

### Core invariants

- Control exclusively owns Control PostgreSQL. Its relay workers are inside
  that ownership boundary. Gateway, Runner and Admin use Control APIs, never
  direct access to Control tables.
- Control is mandatory for runtime authority. Admin is outside the automated
  execution path. Human approval never substitutes for a current runtime grant.
- Gateway owns device commands, results and triggers over NATS/JetStream.
- Kafka distributes durable workflow work. Runner invokes tools through the
  Internal Gateway pool and persists transitions through Control.
- Configuration Redis stays standalone. No Redis Cluster or Sentinel support is
  assumed. V1 proposes direct JetStream trigger admission, with no additional
  trigger Redis buffer in this topology.
- Local compiled policies avoid fetching full configuration on every invocation;
  they do not remove the required active-version check or authoritative checks.
- Retries preserve denied and unknown outcomes. Uncertain protected effects must
  not be automatically replayed without supported idempotency or reconciliation.

## Independent scaling and isolation

| Component | Scale or capacity signal | Required bound |
|---|---|---|
| External Gateway | External QPS, latency, concurrency | Separate ingress, tenant quotas and reserved external capacity |
| Internal Tool Gateway | Tool QPS and in-flight operations | Separate service, concurrency budget and connection pools |
| Gateway event consumers | JetStream backlog and oldest-event age | Bounded fetch, acknowledgements and downstream admission |
| Control | API latency, transactions and pool saturation | Short transactions, per-tenant fairness and bounded database connections |
| Runner | Kafka lag, ready work and worker utilization | Bounded queues and async I/O; polling must continue under backpressure |
| Control relays | Per-shard lag, skew and recovery backlog | Fixed logical shards, bounded batches and fenced ownership |
| Admin | Human/admin traffic | No dependency for automated work without human action |
| PostgreSQL | Durable commit latency, WAL, locks, vacuum and I/O | Finite primary write capacity and an explicit HA/recovery topology |
| Kafka | Partition lag, throughput and retention | Consumer-group parallelism bounded by partitions |
| NATS/JetStream | Connections, pending ACKs, bytes and event age | Retention, quotas, reconnection and outage budgets |
| Configuration Redis | GET latency, QPS, CPU and network | Standalone capacity, restart recovery and fail-closed freshness |

Authenticate Runner callbacks with workload identity and tenant-scoped grants.
Internal ingress must enforce the same security requirements as external
ingress. A separately deployed event-consumer pool remains Gateway-owned; if
deployment separation is unsupported, qualify a bounded worker group inside
Gateway before claiming independent scaling.

## Control and PostgreSQL write path

Application replicas are stateless. Durable workflow state, grants, effect
permits, leases, human tasks and outbox intent reside in Control PostgreSQL.
Lease claims and state transitions use atomic conditional updates and fencing
tokens. Expired owners cannot commit stale transitions. Never hold a database
transaction across device, provider, network or human waits.

Persist outbox intent atomically with the transition that requires dispatch.
Consumers deduplicate with stable event IDs. Pooling reduces connection
overhead; it does not increase primary WAL capacity or eliminate lock contention.

Evaluate tenant-hash partitioning for high-churn execution/lease data and time
partitioning for historical retention. Partitioning is conditional on the actual
schema and measured workload, not an assumed throughput improvement. Batch
eligible non-effectful transitions and coalesce heartbeats while preserving each
lease's validity and fencing. Tune selective indexes, autovacuum and short
transactions; measure WAL, fsync, dead tuples and locks. Required authorization
and durable effect checks cannot be removed to meet throughput targets.

### Transaction pooling

Use PgBouncer `pool_mode = transaction`. Sum backend pools across all pooler
instances, users and databases against one PostgreSQL connection budget. For
example, a limit of 200 with 40 reserved leaves at most 160 backend connections.

Do not use session advisory locks or other session-dependent state. Do not
depend on a persistent LISTEN connection through the transaction pool. SQL
`PREPARE` is unsuitable; protocol-level prepared statements require verified
driver/PgBouncer configuration and compatibility. Audit Java connection
initialization and ORM behavior against the deployed versions.

### Sharded append-only outbox

Choose a fixed logical shard count in the fresh schema:
`shard_id = stable_hash(workflow_id) % SHARD_COUNT`. Document the stable hash.
Relay replica count is independent of shard count; ownership of a shard must not
overlap. Workflow IDs remain Kafka keys and events carry `event_id`, `tenant_id`,
`workflow_id`, `workflow_sequence`, `outbox_shard_id`, `outbox_sequence` and
`relay_fencing_token`.

The following SQL illustrates ownership/checkpoint records; it is not a delivered
schema or executable implementation contract:

```sql
CREATE TABLE outbox_shard_leases (
  shard_id integer PRIMARY KEY,
  owner_id text,
  fencing_token bigint NOT NULL DEFAULT 0,
  expires_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE outbox_relay_checkpoints (
  shard_id integer PRIMARY KEY,
  last_published_seq bigint NOT NULL DEFAULT 0,
  fencing_token bigint NOT NULL DEFAULT 0,
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- Pre-create shard rows. Acquire in a short transaction.
UPDATE outbox_shard_leases
SET owner_id = $1,
    fencing_token = fencing_token + 1,
    expires_at = now() + interval '30 seconds'
WHERE shard_id = $2 AND expires_at <= now()
RETURNING fencing_token, expires_at;
```

Renew only while owner, token and validity match. Use database time, short
transactions and bounded lock/statement waits. Define the expiry check after
ownership-row locking so stale transaction timestamps cannot revive an expired
owner. An expired worker reacquires a new token. Validate current ownership in
every checkpoint transaction, locking the lease row to serialize with transfers.

Publish bounded batches without holding database locks across Kafka calls.
Advance the checkpoint only through a contiguous successfully published prefix,
with monotonic progress and current fencing. With Kafka transactions, a record's
send acknowledgement is insufficient: **confirm Kafka transaction commit before
advancing the PostgreSQL checkpoint**. An uncertain Kafka commit or a crash
between Kafka commit and checkpoint causes replay using stable event IDs.
There is no normal per-event publication UPDATE.

Ordinary PostgreSQL sequences are not commit ordered. A high committed sequence
must never skip a lower uncommitted event. Proposed baseline: allocate per-shard
sequence ranges with a transactional counter row locked until commit, inserting
the outbox rows in the same transaction. Rollback also rolls back allocation.
Acquire multiple counters in deterministic order. This deliberately serializes
allocation within a shard and must be benchmarked. Commit-ordered CDC would
require a separate design review.

Prefer stable shard-specific Kafka transactional producer IDs and
`read_committed` consumers to fence old producers at the broker. Database fencing
alone cannot stop an old network publish. Qualify the producer-ownership
lifecycle, transaction aborts and zombie publishers. Do not discard every event
with an older relay token: earlier valid committed events may still be in Kafka.
Control validates event identity, dependencies and current authoritative state.
Recover missing predecessors before advancing dependent steps; independent graph
branches must not be accidentally serialized by a simplistic sequence rule.

Use time partitions, optionally subpartitioned by shard, for retention. Seal
partitions against late inserts. Drop a partition only after all its events are
below their shard-safe checkpoints and replay/retention obligations have expired.
Validate uniqueness and indexes against PostgreSQL partitioning constraints.
Changing logical shards or Kafka partition counts requires a reviewed ordering
design; do not change them during a qualified run without that decision.

## Configuration freshness and execution authority

Preserve `activeVersionCheck: every-api-call` for external and internal Gateway
calls. Each required check performs a small GET of `tenant:active_version`.
Matching versions select local compiled policy; mismatches refresh configuration
before evaluation. Missing versions, unavailable checks or failed refreshes deny
snapshot-dependent execution. Fan-out invalidation only accelerates refresh.

Snapshot-only decisions are conditional on a proven publication/revocation
contract. A successful Redis GET does not prove that its version reflects the
latest PostgreSQL commit. Test the case where Control commits a revocation and
crashes before publishing the new version, and the case where Redis restarts
with an older persisted value. Define publication ordering, concurrent writers,
startup reconciliation and the authorization linearization point.

Until that contract is qualified, revocation-sensitive execution uses authoritative
Control validation. Only explicitly classified low-risk, idempotent reads may
become snapshot-eligible when versioning covers every relevant permission.
Sensitive reads and dynamic grants require authoritative validation. Snapshot
eligibility does not remove mandatory workflow state transitions.

Mutating, destructive and credential-bearing tools require a scoped Control
effect permit or synchronous authorization at the execution boundary. Permits
bind tenant, principal, tool, device, argument digest, grant version, execution
ID, expiry and effect scope. Short lifetimes alone do not provide immediate
revocation. Where required, the executor checks current revocation/fencing at
the effect boundary. Define already-started effect semantics; irreversible
effects cannot be assumed cancellable.

Configuration Redis is an availability dependency wherever failed freshness
checks deny execution. Qualify TLS/network latency, refresh bursts, persistence,
rebuild/restart reconciliation and recovery time as well as GET throughput.

## Kafka handoff and durable workflow recovery

```mermaid
sequenceDiagram
    participant K as Kafka
    participant R as Runner consumer
    participant C as Control
    participant W as Bounded worker
    participant G as Internal Gateway
    K->>R: Work item with stable event ID
    R->>C: Claim durable work with fencing
    C-->>R: Durable claim committed
    R->>K: Commit eligible contiguous offset
    R->>W: Schedule work
    alt Human input required
        W->>C: Persist waiting state and task, release lease
    else Tool or device work
        W->>G: Invoke with stable execution ID and authority
        G-->>W: Result or durable pending reference
        W->>C: Persist result or pending state
    end
    Note over C,K: Control recovers eligible unfinished work through its outbox
```

Commit Kafka offsets only after durable handoff. Concurrent consumers commit
only the contiguous successfully handed-off offset range. Bound queues, pause
and resume consumption, and keep polling while under backpressure. A Runner
crash after offset commit requires Control to recover expired claims and
redispatch eligible unfinished work through the outbox.

Human ASK persists a waiting state and task, releases worker/lease capacity,
and resumes through a new durable event after valid input. Long device calls
use durable pending state and correlated results where supported; otherwise
bound asynchronous I/O concurrency. Kafka partition order alone does not enforce
step dependencies after asynchronous handoff; Control does.

Specify durable timers and recovery for human waits, device deadlines, delayed
retries and cancellation. Define winners for approval/cancellation races,
late results after timeout/cancellation and duplicate result reports. Persist
correlation IDs independently of Runner memory.

For each tool/device executor, declare durable idempotency, supported
reconciliation, or an uncertain outcome requiring intervention. An execution ID
alone does not prevent a repeated effect if the device executed and crashed
before recording/reporting completion. Do not automatically retry an uncertain
effect on executors that cannot enforce the required guarantee.

## Device communication and trigger admission

Gateway owns NATS communication. Shared durable pull consumers fetch bounded
result/trigger batches and acknowledge only after an idempotent durable Control
handoff. Stable trigger and result IDs survive producer and consumer restarts.
Qualify device command durability and duplicate-safe execution separately.

Use randomized exponential reconnect backoff, per-device/tenant quotas, bounded
concurrency, acknowledgement limits, retry limits and fair scheduling. Consumer
groups alone do not establish tenant fairness. Define dead-letter, poison-event
handling and reconciliation without dropping required work or bypassing authority.

During downstream outages, pause fetching and enforce producer admission limits.
Stream age/byte limits can discard required events even while consumers pause.
Choose retention/discard policies, retry behavior and a maximum supported outage
with explicit backlog budgets; never claim unlimited retention with bounded
storage. Test overload, reconnect storms, Gateway crashes and Control outages.

Direct JetStream-to-Control admission through Gateway is the V1 proposal, pending
validation against current trigger/dispatcher semantics. A Control-owned NATS
consumer would change the ownership boundary and requires separate review.

## Optional Admin behavior

Admin replicas handle configuration, approvals and human input through Control
APIs. Remove all Admin replicas during acceptance: automated execution with no
human dependency must continue. ASK and approval-required work remains durably
pending until valid input returns; absence of Admin must never bypass authority.

## Capacity model and qualification targets

Let `W` be admitted workflows/s, `E` other external calls/s, `S` average tool
calls per workflow, and `P` the fraction requiring an authoritative grant read.
Assume one tool call per workflow step for the following example:

- Gateway requests/s: `E + W + W*S`, excluding retries and additional APIs.
- Logical write transactions/s: `W*(1 + 2*S)` for admission, claims and results.
- Grant reads/s: `W*S*P`.
- Outbox events/s: `W*(1 + S)` under the assumed event model.

| Metric | Example: W=100, E=200, S=20, P=1 | 2x arrival burst |
|---|---:|---:|
| External Gateway QPS | 300 | 600 |
| Internal tool QPS | 2,000 | 4,000 |
| Minimum configuration GET/s | 2,300 | 4,600 |
| Workflow admissions/s | 100 | 200 |
| Lease claims/s | 2,000 | 4,000 |
| Result commits/s | 2,000 | 4,000 |
| Base logical write transactions/s | 4,100 | 8,200 |
| Grant reads/s | 2,000 | 4,000 |
| Combined logical operations/s | 6,100 | 12,200 |
| Outbox events/s | 2,100 | 4,200 |
| Ideal checkpoint transactions/s, batches of 100 | 21 | 42 |
| Base writes plus ideal checkpoints/s | 4,121 | 8,242 |

These are logical estimates, not SQL statement counts or measured disk IOPS.
Permit writes, relay claims, heartbeat renewals, timers, audit, retries, index
changes and other transitions are excluded. Outbox inserts and counter updates
occur inside their owning transaction where required. Actual checkpoint rate is
the sum across shards and depends on timers and batch occupancy. The ideal 99%
reduction is in publication-update count, not total database IOPS.

| Logical outbox shards | Mean events/s per shard | At 2x burst |
|---|---:|---:|
| 4 | 525 | 1,050 |
| 8 | 262.5 | 525 |
| 16 | 131.25 | 262.5 |
| 32 | 65.625 | 131.25 |

Measure peak shard skew rather than sizing from means. At 4,200 events/s across
16 evenly loaded counters, one event per transaction implies about 3.8 ms of
counter-lock occupancy per event at theoretical saturation, with no headroom.
This is an illustration of serialization pressure, not an observed limit.

At 2,100 events/s the outbox receives 181.44 million events/day. At an assumed
1 KB/event that is approximately 181 GB/day of payload before indexes, WAL,
backups or replicas. Size retention, cleanup, replay and outage recovery as part
of the first benchmark. Keep large tool payloads out of hot state where the
reviewed storage contract allows bounded references.

Size concurrency independently of QPS. For example, 2,000 tool calls/s with a
five-second average duration implies approximately 10,000 in-flight calls in
steady state. Durable pending state releases workers but still requires bounded
correlation storage, deadlines and device quotas.

## Remaining implementation stages and acceptance gates

### Stage 1 — Review contracts and authority

- [ ] Map each logical pool to actual components, APIs and deployment ownership.
- [ ] Review fresh schemas, event identity, dependency ordering, lease fencing,
  scoped effects, durable timers and recovery contracts.
- [ ] Specify PostgreSQL/Redis publication and restart reconciliation, revocation
  linearization, in-flight effects and snapshot-eligible tool boundaries.
- [ ] Declare executor idempotency/reconciliation capabilities and preserve
  uncertain outcomes without implicit replay.
- [ ] Confirm direct JetStream admission against current trigger semantics.

Acceptance: reviewed contracts describe allowed/denied/unknown outcomes, durable
handoff, tenant isolation and every ownership boundary before implementation.

### Stage 2 — Prove one durable end-to-end workflow

- [ ] Implement and qualify admission → outbox → Kafka → Runner → Internal
  Gateway → device/tool → Gateway result handoff → Control transition.
- [ ] Persist human/device pending states, correlation, deadlines and cancellation.
- [ ] Qualify duplicate reports, delayed results and every crash/ACK window.
- [ ] Confirm polling continues during slow tools, device waits and human ASK.

Acceptance: no lost committed work or stale state mutation; protected effects
obey declared idempotency guarantees; uncertain effects remain explicitly unknown.

### Stage 3 — Implement and benchmark the PostgreSQL write path

- [ ] Qualify transaction pooling, driver initialization and prepared-statement use.
- [ ] Implement transactional counters, fenced shard ownership, gap-safe reads,
  Kafka transaction commit handling and contiguous checkpoints.
- [ ] Implement sealed-partition retention and safe cleanup.
- [ ] Benchmark the actual admission/lease/permit/outbox/counter/checkpoint schema.

Proposed microbenchmark targets: 10,000 sustained write TPS and 20,000 stress
TPS, with transaction mix and duration stated explicitly. Test batch sizes
50–500, 16–64 logical shards, partial batches and tenant/shard skew. Targets
must be revised if measured resource/latency budgets require it.

Acceptance: measure durable commit p99, WAL/fsync, lock waits, pool queueing,
vacuum, disk headroom and replication lag when applicable. Demonstrate the
intended transaction mix with sufficient operating headroom before claiming
capacity. Generic database benchmark TPS cannot substitute for this workload.

### Stage 4 — Deploy independent pools and bounded device ingestion

- [ ] Separate external/internal ingress, concurrency, rate limits and connection
  pools; qualify workload identities and tenant-scoped Runner callbacks.
- [ ] Deploy Gateway event consumers independently, or qualify the bounded
  embedded alternative and state its scaling limit.
- [ ] Qualify shared durable pull consumers, retention, producer admission,
  reconnects, fair scheduling, dead-letter handling and outage recovery.
- [ ] Set application replica policies and stateful failure-domain placement.

Acceptance: internal bursts and event backlogs do not starve external traffic;
all pools remain bounded and tenant isolation survives overload and restarts.

### Stage 5 — Qualify the complete stack

- [ ] Run steady load and 2x bursts; vary 10–50 tool calls per workflow, tool
  durations, human waits, device backlogs and policy refresh bursts.
- [ ] Measure p95/p99 latency, error rate, oldest-event age, CPU, memory, locks,
  disk growth, backlog drain rate and recovery time across all components.
- [ ] Exercise the failure matrix below, including restart with stale Redis data.
- [ ] Run without Admin, then restore it and resume pending human work safely.
- [ ] Establish measured SLOs, headroom, retention and maximum outage budgets.

Acceptance: publish commands, source/image identities, environment and observed
results in PRs/CI artifacts. No enterprise-scale or HA claim until the applicable
failure, recovery and operating limits have been demonstrated.

### Required failure matrix

| Failure/race | Required result |
|---|---|
| Delayed lower-sequence transaction commit or rollback | No committed outbox event skipped by the checkpoint |
| Relay crash before publish, after send ACK or after Kafka commit | No lost committed intent; replay deduplicates safely |
| Kafka transaction abort or uncertain commit response | Checkpoint does not advance past uncommitted publication |
| Lease expires during publish; checkpoint ownership race | No stale checkpoint or workflow state mutation |
| Zombie producer and shard reassignment | Broker fencing and authoritative dependency checks hold |
| Partition cleanup with pending events or late inserts | Required events remain available; sealed partitions reject late writes |
| Runner crash after durable handoff and offset commit | Expired eligible work recovered through the outbox |
| Device executes but fails before reporting completion | Durable idempotency or reconciliation; unsupported uncertain effects stay unknown |
| Approval, timeout, cancellation and late-result races | One valid authoritative transition; no resurrection or implicit effect replay |
| Revocation before Redis publication or during execution | Defined linearization and fail-closed authority; stale versions cannot silently grant |
| Redis outage or restart with old data | Snapshot-dependent execution denied until freshness is established |
| NATS outage, reconnect storm or Control downstream outage | Bounded resources, durable admission and explicit retention limits |
| Admin unavailable | Automated eligible work continues; human-dependent work remains pending |
| PgBouncer/driver transaction-pool incompatibility | Detect unsupported behavior; no session-state dependency in qualified path |

## Review decisions still required

- Exact Control APIs, Runner mapping, lease recovery, durable timers and fencing.
- Actual outbox schema, transactional counter contention and Kafka producer lifecycle.
- Configuration publication/revocation protocol and executor effect guarantees.
- Independent event-consumer deployment and direct JetStream admission semantics.
- PostgreSQL HA, pooler budgets, broker topology, ordering and failure domains.
- Retention, replay, backlog recovery, latency SLOs and measured sustainable capacity.

The design is feasible as a staged proposal. PostgreSQL and standalone Redis
remain finite shared limits; more application replicas alone do not establish
correct recovery, immediate revocation or additional write capacity.

## Reference semantics

- [PgBouncer pooling feature compatibility](https://www.pgbouncer.org/features.html).
- [Kafka delivery and transaction semantics](https://kafka.apache.org/41/design/design/).
- [JetStream pull consumers](https://docs.nats.io/learn/jetstream/pull-consumers) and
  [retention policies](https://docs.nats.io/learn/jetstream/retention-policies).
- [Redis persistence and restart durability](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).

Verify deployed product and driver versions during implementation; these
references explain component semantics, not OLO production qualification.
