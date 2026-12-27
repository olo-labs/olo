// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
import type * as V1 from "../index.js";
/** Verified delegation chain entry; never caller-asserted. */
export interface ActorHop {
  readonly agentId: string;
  readonly workloadBindingId: string;
}
export type AdmissionKind = "ADMITTED" | "REFUSED";
/** Tool Host to Gateway, sent before any sandbox starts. */
export interface AdmissionResponse {
  readonly kind: AdmissionKind;
  readonly invocationId: string;
  readonly fencingToken?: string;
  readonly reason?: RefusalReason;
}
export type ApiChange = "NONE" | "PATCH" | "MINOR" | "MAJOR";
/** Short-lived signed user/tenant access token. Obtain a new token through password login after expiry. */
export interface ApplicationAccessToken {
  readonly accessToken: string;
  readonly tokenType: string;
  readonly expiresIn: number;
}
/** Durable structural notification. RESULT announces an available result; read the separately authorized result endpoint for private output. */
export interface ApplicationEvent {
  readonly eventId: string;
  readonly tenantId: string;
  readonly sourceType: ApplicationEventSource;
  readonly sourceId: string;
  readonly sequence: number;
  readonly kind: ApplicationEventKind;
  readonly createdAtUnixMs: number;
  readonly data: Record<string, unknown>;
}
export type ApplicationEventKind = "PROGRESS" | "RESULT" | "TRIGGER_STATUS";
/** Bounded durable source events in sequence order. Cursors are scoped to one authorized source. */
export interface ApplicationEventPage {
  readonly items: ReadonlyArray<ApplicationEvent>;
  readonly nextCursor: number;
}
export type ApplicationEventSource = "WORKFLOW" | "TRIGGER";
/** V1 existing-user password login. Tenant is required in Toolgate-Tenant-ID; OAuth is not required. */
export interface ApplicationPasswordLoginRequest {
  readonly username: string;
  readonly password: string;
}
/** Structural status for one readable trigger assignment, without configuration or source event payloads. */
export interface ApplicationTriggerStatus {
  readonly assignmentId: string;
  readonly status: TriggerAssignmentStatus;
}
/** Caller-owned registration metadata; no signing key or user token is exposed. */
export interface ApplicationWebhook {
  readonly id: string;
  readonly sourceType: ApplicationEventSource;
  readonly sourceId: string;
  readonly eventKinds: ReadonlyArray<ApplicationEventKind>;
  readonly callbackUrl: string;
  readonly expiresAtUnixMs: number;
  readonly state: ApplicationWebhookState;
  readonly nextCursor: number;
  readonly attempts: number;
}
/** Signed destination-ownership challenge. Return HMAC-SHA256(secret, verify.subscriptionId.challenge) using the supplied subscription ID and challenge as proof. */
export interface ApplicationWebhookChallenge {
  readonly type: string;
  readonly subscriptionId: string;
  readonly challenge: string;
}
/** Caller-owned HTTPS notification subscription. Source ID is a run ID or trigger assignment name. Verification and current source permissions are required before delivery. */
export interface ApplicationWebhookCreate {
  readonly sourceType: ApplicationEventSource;
  readonly sourceId: string;
  readonly eventKinds: ReadonlyArray<ApplicationEventKind>;
  readonly callbackUrl: string;
  readonly expiresAtUnixMs: number;
  readonly after: number;
}
/** Signed webhook delivery envelope. Use subscriptionId to select the signing key, verify timestamp and raw-body signature, then deduplicate by event.eventId. */
export interface ApplicationWebhookDelivery {
  readonly subscriptionId: string;
  readonly event: ApplicationEvent;
}
/** V1 external application ApplicationWebhookPage contract; current tenant and user authorization remain required. */
export interface ApplicationWebhookPage {
  readonly items: ReadonlyArray<ApplicationWebhook>;
}
/** Registration response, including a private per-subscription signing secret. Exact authenticated retries may recover the same secret; it is encrypted at rest and absent from list/read responses. */
export interface ApplicationWebhookRegistration {
  readonly id: string;
  readonly sourceType: ApplicationEventSource;
  readonly sourceId: string;
  readonly eventKinds: ReadonlyArray<ApplicationEventKind>;
  readonly callbackUrl: string;
  readonly expiresAtUnixMs: number;
  readonly state: ApplicationWebhookState;
  readonly nextCursor: number;
  readonly attempts: number;
  readonly signingSecret: string;
}
export type ApplicationWebhookState = "PENDING" | "ACTIVE" | "REVOKED" | "FAILED" | "EXPIRED";
/** V1 external application ApplicationWebhookVerificationProof contract; current tenant and user authorization remain required. */
export interface ApplicationWebhookVerificationProof {
  readonly proof: string;
}
export type AuthType = "API_KEY" | "BASIC" | "OAUTH2_CLIENT_CREDENTIALS" | "TOKEN_EXCHANGE" | "CONNECTION" | "CUSTOM";
/** Exact JCS offline approval payload. Issued-to-expiry window is at most ten minutes; two or three distinct current operator keys must approve identical claims. */
export interface BreakGlassApprovalClaims {
  readonly tenantId: string;
  readonly requestId: string;
  readonly scope: KillScope;
  readonly mode: KillMode;
  readonly reason: string;
  readonly issuedAtUnixMs: number;
  readonly notAfterUnixMs: number;
}
/** Break-glass kill: 2-of-3 operator signatures, adds kills only. */
export interface BreakGlassRequest {
  readonly scope: KillScope;
  readonly mode: KillMode;
  readonly reason: string;
  readonly operatorSignatures: ReadonlyArray<string>;
}
export type BrokerOperation = "ROUTE_CALL" | "SECRET_REDEEM" | "FILES_LIST" | "FILES_READ" | "FILES_INFO" | "FILES_WRITE" | "FILES_APPEND" | "FILES_MKDIR" | "FILES_RENAME";
/** Tool to executor on stdout: one brokered operation. request is the operation payload: the recorded-exchange route call shape for ROUTE_CALL, {handle} for SECRET_REDEEM, {path, destination, text} for FILES_*. One request is outstanding at a time. */
export interface BrokerRequestFrame {
  readonly kind: "BROKER_REQUEST";
  readonly requestId: string;
  readonly operation: BrokerOperation;
  readonly request: Record<string, unknown>;
}
/** Executor to tool on stdin: the result of the outstanding brokered operation, or a canonical error. Nothing else is written to the tool after its ToolInput. */
export interface BrokerResponseFrame {
  readonly kind: "BROKER_RESPONSE";
  readonly requestId: string;
  readonly result?: Record<string, unknown>;
  readonly error?: ToolErrorBody;
}
/** reserveBusinessOperation input, carried on POST /access/invocations. */
export interface BusinessKeyReservationRequest {
  readonly toolId: string;
  readonly namespace: KeyNamespace;
  readonly namespaceIdentity?: string;
  readonly businessKeyHash: string;
  readonly source: BusinessKeySource;
  readonly fingerprint: string;
  readonly caller: CallerIdentity;
  readonly dedupeWindowMs?: number;
}
/** Reservation result. IDEMPOTENCY_KEY_IN_USE carries nothing else. */
export interface BusinessKeyReservationResult {
  readonly outcome: ReservationOutcome;
  readonly invocationId?: string;
  readonly state?: TaskState;
}
/** Business-key settings. */
export interface BusinessKeySettings {
  readonly required: boolean;
  readonly namespace: KeyNamespace;
  readonly argument?: string;
  readonly idempotencyHeader?: string;
  readonly idempotencyScope?: IdempotencyScope;
}
export type BusinessKeySource = "HEADER" | "ARGUMENT" | "DEDUPE_WINDOW";
/** Kept after retention; results purged. */
export interface BusinessKeyTombstone {
  readonly businessKeyHash: string;
  readonly fingerprint: string;
  readonly outcome: TaskState;
  readonly createdAtUnixMs: number;
  readonly purgedAtUnixMs: number;
}
/** Authenticated caller, never from arguments. */
export interface CallerIdentity {
  readonly agentId: string;
  readonly userId?: string;
}
/** Catalog scope. */
export interface CatalogScope {
  readonly kind: CatalogScopeKind;
  readonly agentId?: string;
  readonly agentGroupId?: string;
  readonly toolsets: ReadonlyArray<string>;
  readonly revision: string;
}
export type CatalogScopeKind = "ALL" | "AGENT" | "AGENT_GROUP" | "AGENT_IN_GROUP";
/** Declared identity claim. */
export interface ClaimDeclaration {
  readonly name: string;
  readonly claim: string;
  readonly type: ValueType;
  readonly required: boolean;
}
/** Effective Phase A check-in values. Env-owned, read-only in the console. */
export interface ClientCheckIn {
  readonly checkInMs: number;
  readonly jitterPct: number;
  readonly offlineAfterMs: number;
  readonly source: ValueSource;
}
/** A client release: the image index pinned by digest, the exact FleetPackageDocument bytes (manifestDigest) and, when Control holds the package-release key, the signed FleetPackageRelease it recorded. */
export interface ClientRelease {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest: string;
  readonly image: string;
  readonly runtimeVersion: string;
  readonly manifestDigest: string;
  readonly signed: boolean;
  readonly document: Record<string, unknown>;
  readonly documentBase64: string;
  readonly release?: Record<string, unknown>;
  readonly tools: ReadonlyArray<ClientReleaseTool>;
}
/** Builds the client-tool image for one verified upload and issues its fleet release (ADR 026). */
export interface ClientReleaseRequest {
  readonly packageDigest: string;
}
/** One export and whether a client device can run it; an unsupported export is never weakened to fit. */
export interface ClientReleaseTool {
  readonly toolId: string;
  readonly supported: boolean;
  readonly reason?: string;
}
export type CompactJws = string;
export type CompatibilityProfile = "NONE" | "LLM_STRICT";
/** One applied library mapping. */
export interface CompositionMapping {
  readonly kind: MappingKind;
  readonly from: string;
  readonly to: string;
}
/** A library merged into the package (composition.md §2). */
export interface CompositionRecord {
  readonly libraryId: string;
  readonly version: string;
  readonly fragmentDigest: string;
  readonly namespacePrefix: string;
  readonly mappings: ReadonlyArray<CompositionMapping>;
  readonly excluded: ReadonlyArray<string>;
  readonly narrowed: ReadonlyArray<string>;
}
export type ConfigLayer = "PLATFORM_CEILING" | "ENVIRONMENT" | "TENANT_POLICY" | "POOL_OR_DEVICE_GROUP" | "DEPLOYMENT_BINDING" | "PACKAGE_DEFAULT";
/** Configuration review settings. requiredReviews 0 applies changes immediately. */
export interface ConfigurationSettings {
  readonly requiredReviews: number;
}
/** SaaS connection the package needs (platform-requirements.md §14.3). */
export interface ConnectionRequirement {
  readonly id: string;
  readonly provider: string;
  readonly scopes: ReadonlyArray<string>;
}
export type ConsoleClientOperation = "HEALTH" | "ENROLL";
/** OS-authenticated native request scoped to a console origin and optional expected UUID. The service validates protected local tenant/origin binding before reading health or starting enrollment. */
export interface ConsoleClientRequest {
  readonly kind: "console-tenant-state";
  readonly requestId: string;
  readonly operation: ConsoleClientOperation;
  readonly consoleUrl: string;
  readonly expectedTenantId?: string;
}
/** Requester-scoped device state and optional verified tenant UUID. Errors carry no installation or device metadata. The service enforces the error-only response invariant before serialization. */
export interface ConsoleClientResponse {
  readonly requestId: string;
  readonly tenantId?: string;
  readonly health?: V1.ClientHealth;
  readonly challenge?: V1.EndpointEnrollmentPrompt;
  readonly error?: V1.ErrorCode;
}
/** Identifies the shared contract set. */
export interface ContractSet {
  readonly name: "olo-toolgate-contracts";
  readonly version: string;
}
/** Settings record. revision is compared with If-Match. */
export interface ControlServerSettings {
  readonly formatVersion: 2;
  readonly revision: number;
  readonly gateway: GatewaySettings;
  readonly deviceApproval: DeviceApproval;
  readonly clientCheckIn: ClientCheckIn;
  readonly configuration: ConfigurationSettings;
}
/** application/merge-patch+json body, and the settings of a configuration snapshot. Env-owned clientCheckIn is not patchable. */
export interface ControlServerSettingsPatch {
  readonly gateway?: GatewaySettings;
  readonly deviceApproval?: DeviceApproval;
  readonly configuration?: ConfigurationSettings;
}
/** Settings visible to the current actor. Unreadable feature groups are omitted. */
export interface ControlSettingsView {
  readonly formatVersion: 2;
  readonly revision: number;
  readonly gateway?: GatewaySettings;
  readonly deviceApproval?: DeviceApproval;
  readonly clientCheckIn?: ClientCheckIn;
  readonly configuration?: ConfigurationSettings;
}
export type CredentialKind = "STATIC_TOKEN" | "JWT" | "INTROSPECTION";
export type DeclarationId = string;
export type DeclaredId = string;
/** Deployment binding. */
export interface DeploymentBinding {
  readonly bindingFormatVersion: 1;
  readonly bindingId: string;
  readonly revision: number;
  readonly tenantId: string;
  readonly packageId: string;
  readonly packageDigest: string;
  readonly configRevision: number;
  readonly serviceProfileDigest: string;
  readonly serviceProfileRevision: number;
  readonly target: DeploymentTarget;
  readonly grants: ReadonlyArray<DeploymentGrant>;
  readonly limitOverrides: ReadonlyArray<LimitOverride>;
  readonly rolloutPlan: RolloutPlan;
  readonly effects: ReadonlyArray<EffectApproval>;
}
/** Agent Group grant and catalog scope. */
export interface DeploymentGrant {
  readonly agentGroupId: string;
  readonly toolIds: ReadonlyArray<string>;
}
/** Deployment-time package provisioning for one profile (docs/contracts/platform-requirements.md). Applied by Control at deployment; removing an entry never uninstalls a package. */
export interface DeploymentProfile {
  readonly profileVersion: 2;
  readonly profileId: string;
  readonly packages: ReadonlyArray<ProfilePackage>;
  readonly readiness?: ReadonlyArray<ProfileReadinessCase>;
  readonly workflows?: WorkflowConfiguration;
}
/** Where the package runs. */
export interface DeploymentTarget {
  readonly kind: TargetKind;
  readonly ids: ReadonlyArray<string>;
  readonly allowedTiers: ReadonlyArray<RuntimeTier>;
}
/** Declared destination; the host is a reviewed deployment setting. */
export interface DestinationDeclaration {
  readonly id: string;
  readonly hostSetting: string;
  readonly port: number;
  readonly spkiPins: ReadonlyArray<string>;
  readonly caBundle?: string;
}
export type DestinationScheme = "https" | "tcp";
/** Device approval settings. */
export interface DeviceApproval {
  readonly autoApprove: boolean;
  readonly durationMs?: number;
  readonly ownerUserId?: string;
}
export type Digest = string;
export type DiscoveryAuthorityState = "ACTIVE" | "READ_ONLY";
/** Tenant device CA. keyId is SHA-256 of certificate DER; its subject binds the same tenant UUID. It cannot reuse a discovery signing key. */
export interface DiscoveryDeviceAuthority {
  readonly keyId: string;
  readonly state: DiscoveryAuthorityState;
  readonly certificatePem: string;
}
/** Protected JWS header. Algorithm, message purpose and key selection are authenticated; no unprotected or remote-key headers. */
export interface DiscoveryHeader {
  readonly alg: "RS256";
  readonly typ: "toolgate-discovery+jws";
  readonly kid: string;
}
export type DiscoveryKeyId = string;
/** Bounded tenant discovery JWK Set. Application validation requires unique key IDs and moduli. */
export interface DiscoveryKeySet {
  readonly keys: ReadonlyArray<DiscoveryPublicKey>;
}
/** Public-only RSA JWK, restricted to 3072/4096-bit RS256 keys with exponent 65537. No private parameters or key URLs. */
export interface DiscoveryPublicKey {
  readonly kty: "RSA";
  readonly use: "sig";
  readonly alg: "RS256";
  readonly kid: string;
  readonly n: string;
  readonly e: "AQAB";
}
/** Gateway to Tool Host. */
export interface Dispatch {
  readonly permit: SignedInvocationPermit;
  readonly arguments: Record<string, unknown>;
  readonly traceparent?: string;
  readonly executionContext?: ExecutionContext;
  readonly collectSpans?: boolean;
}
/** Supervisor-only broker-injected key. Persisted once per effect; tools cannot select its value. */
export interface DownstreamEffectKey {
  readonly header: string;
  readonly value: string;
}
/** Reviewed effect class per tool. */
export interface EffectApproval {
  readonly toolId: string;
  readonly effectSafety: EffectSafety;
  readonly businessKeyNamespace: KeyNamespace;
  readonly missingKeyPolicy: MissingKeyPolicy;
  readonly approvalId: string;
}
export type EffectBodyMode = "NONE" | "CANONICAL_JSON";
export type EffectClassification = "READ" | "WRITE" | "DESTRUCTIVE" | "FINANCIAL";
/** Authenticated explicit approval of one immutable preview and revision. No worker-provided replacement intent or validity window is accepted. */
export interface EffectConsentApprovalRequest {
  readonly previewDigest: string;
  readonly expectedRevision: number;
  readonly obligationId: string;
  readonly challengeId?: string;
}
/** Signed admission reference to exact approved consent; never substitutes for current Control authority at the effect boundary. */
export interface EffectConsentBinding {
  readonly consentId: string;
  readonly previewDigest: string;
}
/** Control-reconstructed outbound business request. Contains resolved mapped values, never credentials. Native MCP excludes handler ID and opaque session/protocol headers; these remain bound by the execution grant. */
export interface EffectConsentMappedRequest {
  readonly kind: EffectConsentMappingKind;
  readonly routeId: string;
  readonly classification: EffectClassification;
  readonly scheme: "https";
  readonly host: string;
  readonly port: number;
  readonly method: string;
  readonly path: string;
  readonly query: string;
  readonly headers: Record<string, unknown>;
  readonly contentType: string;
  readonly bodyMode: EffectBodyMode;
  readonly body: unknown;
}
export type EffectConsentMappingKind = "MAPPED_HTTP" | "NATIVE_MCP";
/** Immutable exact-effect preview created by Control from authenticated original arguments and pinned reviewed mappings. Its canonical digest must be explicitly approved; ordinary invocation approval is not exact consent. Validity never exceeds original operation and credential deadlines. */
export interface EffectConsentPreview {
  readonly consentId: string;
  readonly tenantId: string;
  readonly operationId: string;
  readonly runId: string;
  readonly toolId: string;
  readonly action: string;
  readonly argumentsDigest: string;
  readonly resources: ReadonlyArray<V1.ResourceDescriptor>;
  readonly profileDigest: string;
  readonly notBeforeUnixMs: number;
  readonly expiresAtUnixMs: number;
  readonly slots: ReadonlyArray<EffectConsentSlot>;
  readonly invocationDigest: string;
  readonly toolDigest: string;
  readonly packageDigest: string;
  readonly authorizationEpoch: number;
  readonly directoryRevision: number;
  readonly requirements: ReadonlyArray<V1.EnterpriseApprovalRequirement>;
}
/** One distinct reviewer approval of the exact immutable consent digest. Authentication expiry, when present, is enforced online. */
export interface EffectConsentReview {
  readonly obligationId: string;
  readonly reviewerUserId: string;
  readonly approvedAtUnixMs: number;
  readonly authenticationExpiresAtUnixMs?: number;
}
/** Explicit bounded route allowance. Each distinct effect identity reserves one use atomically with its authorization; another generation of the same identity reuses that use. */
export interface EffectConsentSlot {
  readonly slotIndex: number;
  readonly request: EffectConsentMappedRequest;
  readonly permittedCount: number;
}
export type EffectConsentState = "PENDING" | "APPROVED" | "REVOKED" | "INVALIDATED" | "EXPIRED";
/** Scoped exact-effect review presentation, with a revision that changes on approval or revocation. */
export interface EffectConsentView {
  readonly preview: EffectConsentPreview;
  readonly previewDigest: string;
  readonly state: EffectConsentState;
  readonly revision: number;
  readonly reviews: ReadonlyArray<EffectConsentReview>;
}
/** Issued authority and conservative monotonic send budget, measured from before the issuance request. */
export interface EffectGrant {
  readonly grant: SignedEffectGrant;
  readonly validForMs: number;
  readonly downstreamKey?: DownstreamEffectKey;
  readonly fencedTarget?: FencedTarget;
}
/** Single-owner exact-request authorization. Target consumption is the ordering point for explicitly fenced HTTP targets; unfenced dispatch remains bounded to two seconds. */
export interface EffectGrantClaims {
  readonly iss: string;
  readonly aud: string;
  readonly iat: number;
  readonly nbf: number;
  readonly exp: number;
  readonly tenantId: string;
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly authorizationEpoch: number;
  readonly effectId: string;
  readonly generation: number;
  readonly authNonce: string;
  readonly brokerInstanceId: string;
  readonly handlerId: string;
  readonly httpRequestDigest: string;
  readonly profileDigest: string;
  readonly routeId: string;
  readonly classification: EffectClassification;
  readonly downstreamKey?: DownstreamEffectKey;
  readonly fencedTarget?: FencedTarget;
  readonly executorKeySha256: string;
}
/** One owner may claim the SENDING transition once. */
export interface EffectGrantDispatch {
  readonly grant: SignedEffectGrant;
  readonly brokerInstanceId: string;
  readonly handlerId: string;
}
/** Only explicit true permits the single transport send. */
export interface EffectGrantDispatchAllowed {
  readonly authorized: boolean;
}
/** Request for fresh owner-bound authority. Control independently verifies the signed argument preimage and reconstructs the reviewed request. */
export interface EffectGrantIssue {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly invocationPermit: SignedInvocationPermit;
  readonly brokerInstanceId: string;
  readonly handlerId: string;
  readonly arguments: Record<string, unknown>;
  readonly httpRequestDigest: string;
  readonly httpRequestManifest: V1.PreparedHttpRequestManifest;
  readonly effectKey?: string;
}
/** Reviewed request blueprint. Values are constants or closed $arg JSON-pointer references; resolved argument data is never interpreted as a template. */
export interface EffectIntentBlueprint {
  readonly path: unknown;
  readonly query: Record<string, unknown>;
  readonly headers: Record<string, unknown>;
  readonly contentType: string;
  readonly bodyMode: EffectBodyMode;
  readonly body: unknown;
}
export type EffectKey = string;
export type EffectSafety = "READ_ONLY" | "IDEMPOTENT" | "NON_IDEMPOTENT" | "UNKNOWN";
/** GET /api/control/v1/deployments/{bindingId}/effective. */
export interface EffectiveDeployment {
  readonly bindingId: string;
  readonly revision: number;
  readonly values: ReadonlyArray<EffectiveValue>;
}
/** One effective field and the layer it came from. */
export interface EffectiveValue {
  readonly field: string;
  readonly value: unknown;
  readonly layer: ConfigLayer;
  readonly cappedBy?: ConfigLayer;
}
export type EgressMode = "BROKERED" | "TUNNEL";
export type ErrorCode = string;
/** Declared business error. */
export interface ErrorDeclaration {
  readonly code: string;
  readonly description: string;
  readonly retryable: boolean;
}
export type EventId = string;
/** Correlation context of one execution attempt (ADR 031). executionId and attemptNumber are set by the executor from its permit; the other members are declared by the caller, are never trusted and never affect authorization, routing or policy. */
export interface ExecutionContext {
  readonly executionId?: string;
  readonly attemptNumber?: number;
  readonly toolCallId?: string;
  readonly sessionId?: string;
  readonly agentRunId?: string;
  readonly parentInvocationId?: string;
  readonly tracestate?: string;
}
/** Execution settings with defaults resolved. */
export interface ExecutionSettings {
  readonly async: boolean;
  readonly maxDurationMs: number;
  readonly stateless: boolean;
  readonly maxConcurrency?: number;
  readonly cancelIfAbandoned: boolean;
}
/** Independently reviewed target identity and qualified target implementation. This declaration grants no authority by itself. */
export interface FencedTarget {
  readonly targetId: string;
  readonly targetClass: FencedTargetClass;
}
export type FencedTargetClass = "SHARED_SQL" | "SQL_WITH_EXTERNAL_ACTION";
export type FrameKind = "RESULT" | "PROGRESS" | "INPUT_REQUEST" | "LOG" | "BROKER_REQUEST" | "BROKER_RESPONSE";
/** Gateway settings. */
export interface GatewaySettings {
  readonly gatewayName: string;
}
/** Declared global. */
export interface GlobalDeclaration {
  readonly name: string;
  readonly type: ValueType;
  readonly required: boolean;
  readonly default?: unknown;
  readonly sensitive: boolean;
  readonly description?: string;
  readonly minimum?: number;
  readonly maximum?: number;
  readonly minLength?: number;
  readonly maxLength?: number;
  readonly pattern?: string;
  readonly enum?: ReadonlyArray<string>;
  readonly format?: string;
}
/** Declared HTTP auth. */
export interface HttpAuthDeclaration {
  readonly id: string;
  readonly type: AuthType;
  readonly header?: string;
  readonly secret?: string;
  readonly connection?: string;
  readonly scopes: ReadonlyArray<string>;
  readonly audience?: string;
}
export type HttpMethod = "GET" | "HEAD" | "POST" | "PUT" | "PATCH" | "DELETE";
export type IdempotencyScope = "BUSINESS_KEY" | "PER_INVOCATION";
export type Identifier = string;
/** Tool asks for input (MRTR or tasks/update). */
export interface InputRequestFrame {
  readonly kind: "INPUT_REQUEST";
  readonly requestId: string;
  readonly request: Record<string, unknown>;
}
/** Control's acknowledgement of one admission batch. */
export interface InsightsAdmissionAck {
  readonly sequence: number;
  readonly duplicate: boolean;
}
/** Gateway to Control: admission counts since the previous batch of this process epoch. Best-effort; Control ignores a repeated (gatewayId, epoch, sequence) and reports missing sequences as source gaps. */
export interface InsightsAdmissionBatch {
  readonly gatewayId: string;
  readonly epoch: string;
  readonly sequence: number;
  readonly lastBatch?: boolean;
  readonly droppedRequests?: number;
  readonly counts: ReadonlyArray<InsightsAdmissionCount>;
}
export type InsightsAdmissionCategory = "UNAUTHENTICATED" | "POLICY_DENIED" | "APPROVAL_REQUIRED" | "RATE_LIMITED" | "KILL_SWITCH" | "INVALID_REQUEST";
/** Requests of one category for one tool in one closed minute bucket. */
export interface InsightsAdmissionCount {
  readonly bucketStartUnixMs: number;
  readonly toolId?: string;
  readonly category: InsightsAdmissionCategory;
  readonly count: number;
}
/** Admission decisions in one bucket. */
export interface InsightsAdmissionPoint {
  readonly bucketStartUnixMs: number;
  readonly category: InsightsAdmissionCategory;
  readonly count: number;
}
/** One execution attempt: one consumed permit. */
export interface InsightsAttempt {
  readonly attemptNumber: number;
  readonly executionId?: string;
  readonly executorId?: string;
  readonly startedAtUnixMs?: number;
  readonly endedAtUnixMs?: number;
  readonly outcome?: InsightsOutcome;
  readonly durationMs?: number;
}
export type InsightsErrorCategory = "POLICY" | "TIMEOUT" | "CANCELLED" | "TOOL_ERROR" | "INFRASTRUCTURE" | "INVALID_REQUEST" | "PARTIAL" | "UNKNOWN";
export type InsightsGranularity = "MINUTE" | "HOUR" | "DAY";
/** One invocation's summary, projected from its transition facts. Durations are absent when not measured. */
export interface InsightsInvocation {
  readonly tenantId: string;
  readonly invocationId: string;
  readonly toolId: string;
  readonly action: string;
  readonly clientId?: string;
  readonly userId?: string;
  readonly agentId?: string;
  readonly toolCallId?: string;
  readonly sessionId?: string;
  readonly agentRunId?: string;
  readonly parentInvocationId?: string;
  readonly outcome: InsightsOutcome;
  readonly errorCategory?: InsightsErrorCategory;
  readonly attempts: number;
  readonly acceptedAtUnixMs: number;
  readonly approvalRequestedAtUnixMs?: number;
  readonly approvalResolvedAtUnixMs?: number;
  readonly queuedAtUnixMs?: number;
  readonly firstStartedAtUnixMs?: number;
  readonly terminalAtUnixMs?: number;
  readonly approvalMs?: number;
  readonly queueMs?: number;
  readonly executionMs?: number;
  readonly endToEndMs?: number;
  readonly partialCoverage: boolean;
}
/** The detail window: summary, attempts and, while facts are retained, the transitions. */
export interface InsightsInvocationDetail {
  readonly invocation: InsightsInvocation;
  readonly attempts: ReadonlyArray<InsightsAttempt>;
  readonly transitions: ReadonlyArray<InsightsTransition>;
  readonly transitionsRetained: boolean;
  readonly spans?: ReadonlyArray<InsightsSpan>;
  readonly spanState?: InsightsSpanState;
}
/** Explorer results, newest first. next continues the search. */
export interface InsightsInvocationPage {
  readonly items: ReadonlyArray<InsightsInvocation>;
  readonly next?: string;
}
export type InsightsMode = "NONE" | "BASIC" | "DETAILED";
export type InsightsOutcome = "PENDING_APPROVAL" | "IN_PROGRESS" | "SUCCEEDED" | "FAILED" | "PARTIAL" | "CANCELLED" | "EXPIRED" | "OUTCOME_UNKNOWN";
/** Recompute one tenant's aggregate cells for a range from its summaries. dryRun only compares. */
export interface InsightsRebuildRequest {
  readonly tenantId: string;
  readonly fromUnixMs: number;
  readonly toUnixMs: number;
  readonly dryRun: boolean;
}
/** How many cells the recomputation compared and how many differed from the live projection. */
export interface InsightsRebuildResult {
  readonly tenantId: string;
  readonly fromUnixMs: number;
  readonly toUnixMs: number;
  readonly cellsCompared: number;
  readonly cellsDiffering: number;
  readonly applied: boolean;
}
/** Aggregates for a range. Data before unavailableBeforeUnixMs has expired at this granularity and is absent, not zero. */
export interface InsightsSeries {
  readonly granularity: InsightsGranularity;
  readonly fromUnixMs: number;
  readonly toUnixMs: number;
  readonly groupBy: string;
  readonly unavailableBeforeUnixMs?: number;
  readonly histogramBoundsMs: ReadonlyArray<number>;
  readonly points: ReadonlyArray<InsightsSeriesPoint>;
  readonly admissions: ReadonlyArray<InsightsAdmissionPoint>;
}
/** One bucket and outcome. histogram holds counts per InsightsSeries.histogramBoundsMs bucket (last is overflow). */
export interface InsightsSeriesPoint {
  readonly bucketStartUnixMs: number;
  readonly key: string;
  readonly outcome: InsightsOutcome;
  readonly count: number;
  readonly durationCount: number;
  readonly durationSumMs: number;
  readonly histogram: ReadonlyArray<number>;
}
/** One caller-declared session in a range: its calls by acceptance time. Session IDs are declared by the caller and not verified. */
export interface InsightsSession {
  readonly tenantId: string;
  readonly sessionId: string;
  readonly firstAcceptedAtUnixMs: number;
  readonly lastActivityUnixMs: number;
  readonly calls: number;
  readonly succeeded: number;
  readonly failed: number;
  readonly unfinished: number;
  readonly agentRuns: number;
  readonly tools: number;
}
/** A tenant's sessions with calls accepted in the range, most recent activity first. next continues the list. */
export interface InsightsSessionPage {
  readonly items: ReadonlyArray<InsightsSession>;
  readonly next?: string;
  readonly callsWithoutSession: number;
}
/** Every retained call of one session, oldest first, plus calls that declared one of them as parent (nested work), to a bounded depth. */
export interface InsightsSessionTimeline {
  readonly tenantId: string;
  readonly sessionId: string;
  readonly invocations: ReadonlyArray<InsightsInvocation>;
  readonly truncated: boolean;
}
/** Admission counts that may be missing: a skipped sequence, or an epoch that stopped without a final batch. */
export interface InsightsSourceGap {
  readonly tenantId: string;
  readonly gatewayId: string;
  readonly epoch: string;
  readonly lastSequence: number;
  readonly missingSequences: number;
  readonly lastSeenUnixMs: number;
  readonly droppedRequests: number;
}
/** One allowlisted span. Metadata only: never arguments, outputs, URLs, headers or secrets. */
export interface InsightsSpan {
  readonly traceId: string;
  readonly spanId: string;
  readonly parentSpanId?: string;
  readonly name: InsightsSpanName;
  readonly source?: InsightsSpanSource;
  readonly invocationId: string;
  readonly executionId?: string;
  readonly startUnixMs: number;
  readonly durationMs: number;
  readonly status: InsightsSpanStatus;
  readonly routeId?: string;
  readonly httpStatus?: number;
  readonly errorCode?: string;
}
/** How many spans Control buffered and how many it refused (unknown invocation, wrong executor, over a bound). */
export interface InsightsSpanAck {
  readonly accepted: number;
  readonly refused: number;
}
/** Spans from one producer. Best-effort: droppedSpans counts what the producer could not keep. */
export interface InsightsSpanBatch {
  readonly spans: ReadonlyArray<InsightsSpan>;
  readonly droppedSpans?: number;
}
export type InsightsSpanName = "GATEWAY_REQUEST" | "GATEWAY_AUTHORIZE" | "GATEWAY_DISPATCH" | "HOST_ADMISSION" | "HOST_EXECUTE" | "HOST_EGRESS" | "CLIENT_EXECUTE";
export type InsightsSpanSource = "GATEWAY" | "TOOL_HOST" | "CLIENT";
export type InsightsSpanState = "NOT_COLLECTED" | "PENDING" | "RETAINED" | "SAMPLED_OUT" | "DROPPED";
export type InsightsSpanStatus = "OK" | "ERROR";
/** Read first by the operator page: what is collected and how current it is. */
export interface InsightsStatus {
  readonly mode: InsightsMode;
  readonly generatedAtUnixMs: number;
  readonly tenants: number;
  readonly unprojectedFacts: number;
  readonly oldestUnprojectedUnixMs?: number;
  readonly summariesSuspendedTenants: number;
  readonly failedTenants: number;
  readonly sourceGaps: ReadonlyArray<InsightsSourceGap>;
}
/** One retained transition fact, for the stage timeline. */
export interface InsightsTransition {
  readonly factSeq: number;
  readonly fromState?: string;
  readonly toState: string;
  readonly occurredAtUnixMs: number;
}
/** Response to a v2 POST /access/invocations for NEW and EXISTING reservations. IDEMPOTENCY_CONFLICT, IDEMPOTENCY_KEY_IN_USE and EXPIRED_KEY are 409 errors with that code and carry nothing else. requestState is present with an ASK outcome for an MRTR client. */
export interface InvocationAdmission {
  readonly invocationId: string;
  readonly state: TaskState;
  readonly reservation?: ReservationOutcome;
  readonly task?: InvocationTask;
  readonly approvalId?: string;
  readonly approvalUrl?: string;
  readonly requestState?: string;
}
export type InvocationOutcome = "COMPLETED" | "FAILED" | "CANCELLED" | "OUTCOME_UNKNOWN";
/** Permit claims. exp is the short admission window, not the execution deadline. */
export interface InvocationPermitClaims {
  readonly jti: string;
  readonly iss: string;
  readonly aud: string;
  readonly iat: number;
  readonly nbf: number;
  readonly exp: number;
  readonly nonce: string;
  readonly invocationId: string;
  readonly attempt: number;
  readonly taskId?: string;
  readonly identity: PermitIdentity;
  readonly target: PermitTarget;
  readonly catalogRevision: string;
  readonly argumentsDigest: string;
  readonly action: string;
  readonly resources: ReadonlyArray<Record<string, unknown>>;
  readonly effectSafety: EffectSafety;
  readonly requiresExecutionLedger: boolean;
  readonly businessKeyHash?: string;
  readonly businessKeyNamespace?: KeyNamespace;
  readonly approvalIds: ReadonlyArray<string>;
  readonly deadlineUnixMs: number;
  readonly mcpVerification?: McpPermitVerification;
  readonly effectConsent?: EffectConsentBinding;
}
/** Tool Host result to Control (effects/report, v2 body), keyed by invocation and fencing token. notStarted, with outcome FAILED, reports a claim the host abandoned before any sandbox started (invocation-state-v2.md T10). */
export interface InvocationResultReport {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly outcome: InvocationOutcome;
  readonly result?: ResultFrame;
  readonly notStarted?: RefusalReason;
  readonly executionTier: RuntimeTier;
}
/** v2 body of POST /access/invocations (invocation-state-v2.md T1). The Gateway generates invocationId; Control evaluates policy, reserves the business key and decides whether a task exists. */
export interface InvocationSubmission {
  readonly invocationId: string;
  readonly context: RequestContext;
  readonly catalogScope: CatalogScope;
  readonly toolId: string;
  readonly toolDescriptorDigest: string;
  readonly packageDigest: string;
  readonly arguments: Record<string, unknown>;
  readonly argumentsDigest: string;
  readonly businessKey?: BusinessKeyReservationRequest;
  readonly tasks: TaskCapability;
  readonly requestState?: string;
}
/** Task fields added to a Control invocation when a task record exists (platform-requirements.md §12.1). */
export interface InvocationTask {
  readonly taskId: string;
  readonly state: TaskState;
  readonly status: McpTaskStatus;
  readonly ttlMs: number;
  readonly pollIntervalMs: number;
  readonly statusMessage?: string;
  readonly progress?: TaskProgress;
  readonly inputDeadlineUnixMs?: number;
  readonly cancelIfAbandoned: boolean;
  readonly transitions: ReadonlyArray<TaskTransition>;
  readonly packageDigest: string;
}
export type KeyNamespace = "AGENT" | "DELEGATED_USER" | "TENANT";
/** Acknowledgement from a socket-authenticated component; identity is never caller supplied. */
export interface KillAcknowledgement {
  readonly authorizationEpoch: number;
  readonly deliveryPath: KillDeliveryPath;
}
/** Current registered consumer and its latest authenticated acknowledgement, if any. */
export interface KillComponentDelivery {
  readonly kind: KillComponentKind;
  readonly componentId: string;
  readonly authorizationEpoch?: number;
  readonly acknowledgedAtUnixMs?: number;
  readonly deliveryPath?: KillDeliveryPath;
}
export type KillComponentKind = "TOOL_HOST" | "ENDPOINT" | "GATEWAY";
export type KillDeliveryPath = "PUSH" | "CHECK_IN" | "POLL";
/** Immutable kill event. */
export interface KillEvent {
  readonly eventId: string;
  readonly issuer: KillIssuer;
  readonly scope: KillScope;
  readonly mode: KillMode;
  readonly reason: string;
  readonly issuedAtUnixMs: number;
  readonly signature: string;
  readonly tenantId: string;
  readonly authorizationEpoch: number;
}
/** Effective and superseded events. */
export interface KillEventPage {
  readonly kills: ReadonlyArray<KillEvent>;
  readonly recoveries: ReadonlyArray<RecoveryEvent>;
  readonly authorizationEpoch: number;
}
/** Immutable per-attempt Control facts returned only after online permit consumption. Absent facts are unknown and match scoped kills conservatively; empty pool/image means known not applicable. */
export interface KillExecutionScope {
  readonly packageId?: string;
  readonly packageDigest: string;
  readonly publisher?: string;
  readonly toolId: string;
  readonly poolId?: string;
  readonly imageDigest?: string;
}
export type KillIssuer = "control" | "control-breakglass";
export type KillMode = "STOP_NEW" | "TERMINATE";
/** Authoritative current kill state, registered delivery status and retained archive counts. */
export interface KillOverview {
  readonly state: KillPush;
  readonly components: ReadonlyArray<KillComponentDelivery>;
  readonly retainedEventCount: number;
  readonly archivedEventCount: number;
  readonly observedAtUnixMs: number;
}
/** Immutable request and append-only reviews; no execution authority. */
export interface KillProposal {
  readonly id: string;
  readonly requesterUserId: string;
  readonly kind: KillProposalKind;
  readonly state: KillProposalState;
  readonly revision: number;
  readonly authorizationEpoch: number;
  readonly createdAtUnixMs: number;
  readonly expiresAtUnixMs: number;
  readonly scope?: KillScope;
  readonly mode?: KillMode;
  readonly reason: string;
  readonly supersedes: ReadonlyArray<string>;
  readonly reviews: ReadonlyArray<KillReview>;
  readonly eventId?: string;
}
/** Review the exact retained proposal; reviewer identity is authenticated. */
export interface KillProposalDecision {
  readonly expectedRevision: number;
  readonly approve: boolean;
}
export type KillProposalKind = "KILL" | "RECOVERY";
export type KillProposalState = "PENDING" | "APPLIED" | "REJECTED" | "EXPIRED";
/** Push to Tool Hosts and clients for running work. */
export interface KillPush {
  readonly tenantId: string;
  readonly authorizationEpoch: number;
  readonly kills: ReadonlyArray<KillEvent>;
  readonly recoveries: ReadonlyArray<RecoveryEvent>;
  readonly signature: string;
}
/** Admin kill request; reviewed when the enterprise review workflow is on. */
export interface KillRequest {
  readonly scope: KillScope;
  readonly mode: KillMode;
  readonly reason: string;
}
/** One authenticated independent review of retained kill or recovery intent. */
export interface KillReview {
  readonly reviewerUserId: string;
  readonly approved: boolean;
  readonly reviewedAtUnixMs: number;
}
/** Kill target. value is absent only for TENANT. */
export interface KillScope {
  readonly kind: KillScopeKind;
  readonly value?: string;
}
export type KillScopeKind = "PACKAGE" | "PACKAGE_DIGEST" | "PUBLISHER" | "TOOL" | "POOL" | "RUNTIME_IMAGE" | "TENANT";
/** Direct HTTPS key bootstrap; never accept it from a worker or relayed push. */
export interface KillTrustDocument {
  readonly tenantId: string;
  readonly authorizationEpoch: number;
  readonly keys: ReadonlyArray<KillTrustKey>;
}
/** Organization fleet public key delivered only by the fixed certificate-authenticated Control origin. */
export interface KillTrustKey {
  readonly kid: string;
  readonly n: string;
  readonly e: "AQAB";
}
/** Lease renewal for a running ledger invocation (every lease/3). Also carries the latest progress and, while the tool waits for input, its input request (invocation-state-v2.md T6, T7). */
export interface LeaseHeartbeat {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly progress?: TaskProgress;
  readonly inputRequest?: InputRequestFrame;
}
/** Heartbeat response: the renewed lease, whether cancellation was requested, and any task input waiting for the tool (invocation-state-v2.md T6–T8). */
export interface LeaseRenewal {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly leaseExpiresAtUnixMs: number;
  readonly cancelRequested: boolean;
  readonly inputResponses?: unknown;
}
/** Per-tool limit override; at most the platform ceiling. */
export interface LimitOverride {
  readonly toolId: string;
  readonly maxDurationMs?: number;
  readonly maxConcurrency?: number;
  readonly memoryBytes?: number;
}
/** Redacted, size-capped log line. */
export interface LogFrame {
  readonly kind: "LOG";
  readonly level: LogLevel;
  readonly message: string;
}
export type LogLevel = "debug" | "info" | "warn" | "error";
export type MappingKind = "SECRET" | "GLOBAL" | "CLAIM" | "DESTINATION";
/** Imports one Marketplace version as an uploaded server package. Control fetches, verifies and stores it; nothing is deployed, enabled or granted. */
export interface MarketplaceImportRequest {
  readonly packageId: string;
  readonly version: string;
}
/** A Marketplace release signing key Control trusts, by id and SHA-256 fingerprint of its raw Ed25519 public key. */
export interface MarketplaceKey {
  readonly keyId: string;
  readonly fingerprint: string;
}
/** Whether this ToolGate reads an OLO Orgs Marketplace. The id, origin and keys are environment-owned settings, absent when disabled. */
export interface MarketplaceStatus {
  readonly enabled: boolean;
  readonly marketplaceId?: string;
  readonly baseUrl?: string;
  readonly keys?: ReadonlyArray<MarketplaceKey>;
}
/** An accepted approval: one per approval sequence, with its generated package. */
export interface McpApproval {
  readonly sequence: number;
  readonly snapshotRevision: number;
  readonly tools: ReadonlyArray<McpApprovedTool>;
  readonly spkiPins: ReadonlyArray<string>;
  readonly packageId: string;
  readonly packageVersion: string;
  readonly packageDigest: string;
  readonly approvedAtUnixMs: number;
}
/** Approvals of one registration, newest first. */
export interface McpApprovalPage {
  readonly items: ReadonlyArray<McpApproval>;
}
/** Approves tools of one snapshot; at most 64, the package and deployment limit. */
export interface McpApprovalRequest {
  readonly snapshotRevision: number;
  readonly tools: ReadonlyArray<McpToolApproval>;
}
/** A tool of an approval. */
export interface McpApprovedTool {
  readonly toolId: string;
  readonly upstreamName: string;
  readonly definitionDigest: string;
  readonly effectPolicy: McpEffectPolicy;
}
export type McpAuthScheme = "BEARER" | "HEADER";
export type McpCheckFailure = "PIN_MISMATCH" | "TLS_ERROR" | "UPSTREAM_UNREACHABLE" | "UPSTREAM_ERROR" | "PROTOCOL_ERROR" | "SCAN_LIMIT_EXCEEDED" | "DEADLINE_EXCEEDED" | "DEFINITION_CHANGED" | "TOOL_MISSING" | "SERVER_CHANGED";
/** Explicit operator review for one native MCP business call. Upstream annotations do not confer effect authority. */
export interface McpEffectPolicy {
  readonly classification: EffectClassification;
  readonly consentRequired: boolean;
  readonly acknowledgedUnfencedRisk: boolean;
}
export type McpName = string;
/** Freshness evidence an invocation permit carries for an MCP_PROXY tool. */
export interface McpPermitVerification {
  readonly status: McpVerificationStatus;
  readonly approvalSequence: number;
  readonly checkedAtUnixMs?: number;
}
/** mcp-proxy.json, the one artifact of an MCP_PROXY package (media type application/vnd.ololabs.toolgate.mcp-proxy+json). */
export interface McpProxyDocument {
  readonly formatVersion: 1;
  readonly server: McpProxyServer;
  readonly approvalSequence: number;
  readonly strict: boolean;
  readonly tools: ReadonlyArray<McpApprovedTool>;
}
/** The upstream an MCP_PROXY package proxies: its URL and credential reference, bound by the package digest, and the identity and TLS pins it was approved with. */
export interface McpProxyServer {
  readonly slug: string;
  readonly url: string;
  readonly auth: McpUpstreamAuth;
  readonly serverInfo: McpServerInfo;
  readonly spkiPins: ReadonlyArray<string>;
}
/** A recorded quarantine and the evidence that caused it. */
export interface McpQuarantine {
  readonly reason: McpQuarantineReason;
  readonly evidenceId: string;
  readonly toolIds: ReadonlyArray<string>;
  readonly serverWide: boolean;
  readonly atUnixMs: number;
  readonly approvalSequence: number;
}
export type McpQuarantineReason = "OUTPUT_INVALID" | "DEFINITION_CHANGED" | "TOOL_MISSING" | "SERVER_CHANGED" | "SERVER_VERSION_CHANGED" | "PIN_MISMATCH";
/** Sent by the lease holder of exactly one invocation (a call) or one scan (a refresh); Control derives the targets from that evidence and applies it only to the current approval. */
export interface McpQuarantineReport {
  readonly invocationId?: string;
  readonly scanId?: string;
  readonly fencingToken: string;
  readonly reason: McpQuarantineReason;
  readonly observedDigest?: string;
  readonly observedServerInfo?: McpServerInfo;
}
/** A Tool Host saw notifications/tools/list_changed during a call it holds and asks Control for an immediate refresh of that call's MCP server. Bound to the invocation and its fencing token, like a quarantine report. */
export interface McpRefreshRequest {
  readonly invocationId: string;
  readonly fencingToken: string;
}
/** Claims of a scan permit (typ toolgate-mcp-scan-permit+jws), signed in the effect-signing domain. exp - iat is at most 10 s (admission); deadlineUnixMs bounds the whole scan. spkiPins is required for REFRESH. */
export interface McpScanClaims {
  readonly jti: string;
  readonly iss: "control";
  readonly aud: string;
  readonly iat: number;
  readonly exp: number;
  readonly scanId: string;
  readonly slug: string;
  readonly registrationRevision: number;
  readonly bindingId: string;
  readonly purpose: McpScanPurpose;
  readonly url: string;
  readonly auth: McpUpstreamAuth;
  readonly spkiPins: ReadonlyArray<string>;
  readonly approvalSequence?: number;
  readonly fencingToken: string;
  readonly deadlineUnixMs: number;
}
/** A scan a Tool Host fetched: the signed scan permit for its admission. */
export interface McpScanDispatch {
  readonly scanId: string;
  readonly permit: string;
}
/** A failed scan, reported by the lease holder before the deadline. */
export interface McpScanFailureReport {
  readonly scanId: string;
  readonly fencingToken: string;
  readonly failure: McpCheckFailure;
  readonly observedSpkiPin?: string;
}
/** A scan of one registration on one Tool Host of its binding Device Group. */
export interface McpScanJob {
  readonly scanId: string;
  readonly slug: string;
  readonly purpose: McpScanPurpose;
  readonly state: McpScanState;
  readonly hostId?: string;
  readonly createdAtUnixMs: number;
  readonly deadlineUnixMs: number;
  readonly approvalSequence?: number;
  readonly snapshotRevision?: number;
  readonly failure?: McpCheckFailure;
}
export type McpScanPurpose = "DISCOVER" | "REFRESH";
/** What the scanning host observed, reported once by the lease holder before the deadline. */
export interface McpScanResult {
  readonly scanId: string;
  readonly fencingToken: string;
  readonly serverInfo: McpServerInfo;
  readonly protocolVersion: string;
  readonly spkiPin: string;
  readonly tools: ReadonlyArray<McpUpstreamTool>;
}
export type McpScanState = "QUEUED" | "CLAIMED" | "ADMITTED" | "FINISHED" | "FAILED" | "EXPIRED";
export type McpSecretName = string;
/** The upstream serverInfo from initialize. */
export interface McpServerInfo {
  readonly name: string;
  readonly version: string;
  readonly title?: string;
}
/** A registered upstream MCP server of the routed tenant. */
export interface McpServerRegistration {
  readonly slug: string;
  readonly url: string;
  readonly auth: McpUpstreamAuth;
  readonly bindingId: string;
  readonly strict: boolean;
  readonly state: McpServerState;
  readonly revision: number;
  readonly createdAtUnixMs: number;
  readonly latestSnapshotRevision?: number;
  readonly approvalSequence?: number;
  readonly verification: McpVerification;
  readonly quarantine?: McpQuarantine;
}
/** Registrations of the routed tenant. */
export interface McpServerRegistrationPage {
  readonly items: ReadonlyArray<McpServerRegistration>;
}
/** Registers an upstream MCP server in the routed tenant. The pool is the binding Device Group. */
export interface McpServerRegistrationRequest {
  readonly slug: string;
  readonly url: string;
  readonly auth: McpUpstreamAuth;
  readonly bindingId: string;
  readonly strict: boolean;
}
export type McpServerSlug = string;
export type McpServerState = "REGISTERED" | "SCANNING" | "SCANNED" | "APPROVED" | "QUARANTINED";
export type McpServerUrl = string;
/** An immutable scan result; Control recomputes every digest. */
export interface McpSnapshot {
  readonly revision: number;
  readonly scanId: string;
  readonly serverInfo: McpServerInfo;
  readonly protocolVersion: string;
  readonly spkiPin: string;
  readonly scannedAtUnixMs: number;
  readonly tools: ReadonlyArray<McpToolDefinition>;
}
export type McpSpkiPin = string;
export type McpTaskStatus = "working" | "input_required" | "completed" | "failed" | "cancelled";
/** One approved upstream tool and the ToolGate local name it gets (mcp.{slug}/{name}). */
export interface McpToolApproval {
  readonly upstreamName: string;
  readonly name: string;
  readonly effectPolicy: McpEffectPolicy;
}
/** A snapshot tool: the upstream definition and its definition digest (tool-sdk/conformance/mcp-proxy). */
export interface McpToolDefinition {
  readonly tool: McpUpstreamTool;
  readonly definitionDigest: string;
}
/** Upstream credential for scans and calls. The secret is a tenant vault entry whose Tool Group and Device Group equal the registration binding. */
export interface McpUpstreamAuth {
  readonly secretName: string;
  readonly scheme: McpAuthScheme;
  readonly header?: string;
}
/** One tool exactly as the upstream tools/list returned it, within the scan limits. */
export interface McpUpstreamTool {
  readonly name: string;
  readonly title?: string;
  readonly description?: string;
  readonly inputSchema: Record<string, unknown>;
  readonly outputSchema?: Record<string, unknown>;
  readonly annotations?: Record<string, unknown>;
}
/** The latest check of a registration against its approval; a failure replaces an earlier success. */
export interface McpVerification {
  readonly status: McpVerificationStatus;
  readonly approvalSequence?: number;
  readonly checkedAtUnixMs?: number;
  readonly failure?: McpCheckFailure;
}
export type McpVerificationStatus = "CURRENT" | "UNVERIFIED";
export type MissingKeyPolicy = "REJECT" | "ASK" | "ALLOW_WITH_DEDUPE";
export type NamespacePrefix = string;
/** ADR 075 NativeFileAck; only protected qualified filesystem broker evidence. */
export interface NativeFileAck {
  readonly accepted: true;
}
/** Current installed file-only candidate; metadata is not execution authority. */
export interface NativeFileCandidate {
  readonly deviceId: string;
  readonly toolId: string;
  readonly managedDigest: string;
  readonly imageDigest: string;
  readonly writeAccess: boolean;
}
/** Bounded metadata for explicit operator qualification. */
export interface NativeFileCandidatePage {
  readonly items: ReadonlyArray<NativeFileCandidate>;
}
/** ADR 075 NativeFileEffectBegin; only protected qualified filesystem broker evidence. */
export interface NativeFileEffectBegin {
  readonly requestId: string;
  readonly leaseId: string;
  readonly fencingToken: string;
  readonly ordinal: number;
  readonly intent: NativeFileIntent;
}
/** ADR 075 NativeFileEffectGrant; only protected qualified filesystem broker evidence. */
export interface NativeFileEffectGrant {
  readonly effectId: string;
  readonly intentDigest: string;
}
/** ADR 075 NativeFileEffectReceipt; only protected qualified filesystem broker evidence. */
export interface NativeFileEffectReceipt {
  readonly requestId: string;
  readonly leaseId: string;
  readonly fencingToken: string;
  readonly effectId: string;
  readonly beforeSha256?: string;
  readonly afterSha256: string;
}
/** ADR 075 NativeFileIntent; only protected qualified filesystem broker evidence. */
export interface NativeFileIntent {
  readonly operation: NativeFileOperation;
  readonly path: string;
  readonly destination?: string;
  readonly contentSha256?: string;
}
export type NativeFileOperation = "WRITE" | "RENAME";
/** ADR 075 NativeFileQualification; only protected qualified filesystem broker evidence. */
export interface NativeFileQualification {
  readonly deviceId: string;
  readonly deviceGroupId: string;
  readonly imageDigest: string;
  readonly expiresAtUnixMs: number;
  readonly acknowledgedRisk: "UNFENCED_FILESYSTEM";
}
/** ADR 075 NativeFileScopeClosed; only protected qualified filesystem broker evidence. */
export interface NativeFileScopeClosed {
  readonly requestId: string;
  readonly leaseId: string;
  readonly fencingToken: string;
}
/** Control-created stamp for an immutable generated MCP tool policy; not accepted from approval or package authors. */
export interface NativeMcpEffectReview {
  readonly toolId: string;
  readonly policy: McpEffectPolicy;
  readonly reviewedBy: string;
  readonly reviewedAtUnixMs: number;
}
/** Current native endpoint consumption: accepted invocation, live lease and frozen kill facts from one Control transaction. Not a Tool Host admission response. */
export interface NativePermitConsumed {
  readonly invocation: V1.EnterpriseInvocation;
  readonly fencingToken: string;
  readonly leaseExpiresAtUnixMs: number;
  readonly authorizationEpoch: number;
  readonly killScope: KillExecutionScope;
}
/** Version requirements checked at enable. */
export interface PackageCompatibility {
  readonly contractsVersion: string;
  readonly minimumToolHostVersion?: string;
  readonly minimumClientVersion?: string;
}
/** The package version Tool Hosts run for one package id, with the service profile and globals Control built for it. */
export interface PackageDeployment {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest: string;
  readonly revision: number;
  readonly serviceProfileDigest: string;
  readonly serviceProfileRevision: number;
  readonly globalsDigest: string;
  readonly toolIds: ReadonlyArray<string>;
  readonly deployedAtUnixMs: number;
  readonly hostIds?: ReadonlyArray<string>;
  readonly deviceGroupIds?: ReadonlyArray<string>;
}
/** Current deployments, one per package id. */
export interface PackageDeploymentPage {
  readonly items: ReadonlyArray<PackageDeployment>;
}
/** Deploys an uploaded server package to the Tool Hosts with values for its declared globals. A destination's host is the global its hostSetting names. */
export interface PackageDeploymentRequest {
  readonly packageDigest: string;
  readonly globals: Record<string, unknown>;
  readonly hostIds?: ReadonlyArray<string>;
  readonly deviceGroupIds?: ReadonlyArray<string>;
  readonly privateRanges?: ReadonlyArray<PrivateRangeApproval>;
  readonly destinationTls?: Record<string, unknown>;
  readonly effectPolicies?: ReadonlyArray<RouteEffectPolicy>;
}
/** Enable exactly the reviewed digest with this binding. */
export interface PackageEnableRequest {
  readonly packageDigest: string;
  readonly binding: DeploymentBinding;
  readonly acknowledgedSecurityDelta: boolean;
}
export type PackageId = string;
export type PackageKind = "SDK" | "CONTAINER" | "OPENAPI" | "MCP_PROXY";
/** Package-level ceilings. */
export interface PackageLimits {
  readonly maxTools: number;
  readonly maxDescriptorBytes: number;
}
/** Current package manifest. Earlier formats are rejected without conversion. */
export interface PackageManifest {
  readonly schemaVersion: 2;
  readonly kind: PackageKind;
  readonly id: string;
  readonly version: string;
  readonly publisher: string;
  readonly sdk?: SdkInfo;
  readonly compatibility: PackageCompatibility;
  readonly runtimes: ReadonlyArray<RuntimeDeclaration>;
  readonly tools: ReadonlyArray<ToolDefinition>;
  readonly triggers?: ReadonlyArray<TriggerDefinition>;
  readonly descriptorSetDigest: string;
  readonly artifacts: ReadonlyArray<PackagedArtifact>;
  readonly credentialReferences: ReadonlyArray<string>;
  readonly connections: ReadonlyArray<ConnectionRequirement>;
  readonly composition: ReadonlyArray<CompositionRecord>;
  readonly limits: PackageLimits;
}
/** Review and enable page data: both diffs and the values to fill. */
export interface PackageReview {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest: string;
  readonly previousPackageDigest?: string;
  readonly apiChange: ApiChange;
  readonly securityDelta: ReadonlyArray<SecurityDeltaItem>;
  readonly bindingDraft: DeploymentBinding;
}
/** A tenant's uploaded package version. */
export interface PackageVersion {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest: string;
  readonly descriptorSetDigest: string;
  readonly state: PackageVersionState;
  readonly revision: number;
  readonly uploadedAtUnixMs: number;
  readonly manifest?: PackageManifest;
}
/** Package versions. */
export interface PackageVersionPage {
  readonly items: ReadonlyArray<PackageVersion>;
  readonly nextCursor?: string;
}
export type PackageVersionState = "UPLOADED" | "VERIFIED" | "IN_REVIEW" | "APPROVED" | "ROLLING_OUT" | "ACTIVE" | "PAUSED" | "ROLLED_BACK" | "DEPRECATED" | "DRAINING" | "RETIRED" | "REJECTED" | "SUSPENDED";
/** Executable artifact inside the package; artifactDigest = sha256 over its exact bytes. */
export interface PackagedArtifact {
  readonly artifactId: string;
  readonly path: string;
  readonly artifactDigest: string;
  readonly sizeBytes: number;
  readonly mediaType: string;
  readonly runtimeId?: string;
}
export type Permission = "HTTP_ROUTE" | "TCP" | "CREDENTIALS_IN_SANDBOX" | "USER_SECRET" | "TOKEN_EXCHANGE" | "CONNECTION" | "DEVICE_FILES_READ" | "DEVICE_FILES_WRITE";
/** Successful consumption with current authorization epoch and immutable per-attempt revocation scope. */
export interface PermitConsumed {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly leaseExpiresAtUnixMs: number;
  readonly authorizationEpoch: number;
  readonly killScope: KillExecutionScope;
}
/** Tool Host or device consumes the single-use nonce; returns the fencing token. */
export interface PermitConsumption {
  readonly invocationId: string;
  readonly permit: SignedInvocationPermit;
  readonly argumentsDigest: string;
  readonly toolDescriptorDigest: string;
  readonly packageDigest: string;
  readonly artifactDigest: string;
}
/** JWS protected header. */
export interface PermitHeader {
  readonly alg: "RS256";
  readonly typ: "toolgate-invocation-permit+jws";
  readonly kid: string;
}
/** Verified identity and epochs. */
export interface PermitIdentity {
  readonly tenantId: string;
  readonly mode: RequestMode;
  readonly agentId?: string;
  readonly userId?: string;
  readonly chain: ReadonlyArray<ActorHop>;
  readonly credentialEpoch?: number;
  readonly authorizationEpoch: number;
  readonly claims?: Record<string, unknown>;
}
/** v2 body of POST /access/invocations/reserve: one permit for one attempt, addressed to one Tool Host or device (invocation-state-v2.md T4). For a Tool Host the body carries the call's arguments: Control checks them against the invocation and pins their RFC 8785 digest in the permit. */
export interface PermitReservationRequest {
  readonly invocationId: string;
  readonly audience: string;
  readonly attempt: number;
  readonly arguments?: Record<string, unknown>;
}
/** Exact code and configuration the attempt may run. */
export interface PermitTarget {
  readonly toolId: string;
  readonly toolDescriptorDigest: string;
  readonly packageDigest: string;
  readonly artifactDigest: string;
  readonly runtimeDigest: string;
  readonly globalsDigest: string;
  readonly serviceProfileDigest: string;
  readonly serviceProfileRevision: number;
  readonly deploymentBindingDigest: string;
  readonly deploymentBindingRevision: number;
  readonly configRevision: number;
  readonly routes: ReadonlyArray<string>;
}
/** Admin-approved private address range. */
export interface PrivateRangeApproval {
  readonly host: string;
  readonly cidr: string;
  readonly ports: ReadonlyArray<number>;
}
/** One package difference from the previously applied profile, recorded for review. */
export interface ProfileChange {
  readonly packageId: string;
  readonly change: ProfileChangeKind;
  readonly previousVersion?: string;
  readonly previousPackageDigest?: string;
  readonly version?: string;
  readonly packageDigest?: string;
}
export type ProfileChangeKind = "ADDED" | "CHANGED" | "REMOVED";
/** One package the profile requires, pinned to an exact version. A MARKETPLACE entry must also pin its package digest; a PREBUILT_CORE entry resolves its digest from the sealed image lock, and a declared digest must equal it. hostIds names the Tool Hosts that receive its eligible ServerTool exports; ClientTool exports never deploy to a Tool Host. deviceGroupIds names eligible groups for one durably selected profile device receiving its device-runnable exports as a signed client release (ADR 026). One selected device must belong to at least one enabled group in each package group list, with no automatic failover. An entry that activates exports needs hostIds or deviceGroupIds. bindingIds have their allowed package digests set to exactly the profile packages that name them. triggers declares client trigger assignments of its exports for those device groups. */
export interface ProfilePackage {
  readonly packageId: string;
  readonly source: ProfilePackageSource;
  readonly version: string;
  readonly packageDigest?: string;
  readonly required: boolean;
  readonly hostIds?: ReadonlyArray<string>;
  readonly deviceGroupIds?: ReadonlyArray<string>;
  readonly globals?: Record<string, unknown>;
  readonly tools?: ReadonlyArray<ProfileToolActivation>;
  readonly bindingIds?: ReadonlyArray<string>;
  readonly triggers?: ReadonlyArray<ProfileTrigger>;
}
export type ProfilePackageSource = "PREBUILT_CORE" | "MARKETPLACE" | "BUNDLE";
/** A call the deployment makes through the Gateway, as the named agent, to declare the profile ready. Arguments are explicit; expected names fields the structured result must contain with these exact values. */
export interface ProfileReadinessCase {
  readonly toolId: string;
  readonly agentId: string;
  readonly arguments: Record<string, unknown>;
  readonly expected?: Record<string, unknown>;
}
/** One installed export to enable, in the reviewed Tool Group named here. The export must exist in the pinned package; nothing is created to satisfy a reference. */
export interface ProfileToolActivation {
  readonly toolId: string;
  readonly toolGroupId: string;
}
/** A client trigger assignment colocated with the profile device packages on one persistently selected eligible device. Independently managed group membership remains a live constraint. */
export interface ProfileTrigger {
  readonly assignment: string;
  readonly triggerId: string;
  readonly config: Record<string, unknown>;
  readonly desiredState?: TriggerDesiredState;
}
/** Progress frame. */
export interface ProgressFrame {
  readonly kind: "PROGRESS";
  readonly fraction: number;
  readonly message?: string;
}
/** Supported tool protocol range, inclusive. */
export interface ProtocolRange {
  readonly min: number;
  readonly max: number;
}
/** One pinned package: where provisioning stands and why it is not ready. hostIds and globalsDigest record the deployment it applied, so an unchanged repeat does not redeploy. */
export interface ProvisioningPackageStatus {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest?: string;
  readonly required: boolean;
  readonly state: ProvisioningState;
  readonly step: ProvisioningStep;
  readonly reason?: string;
  readonly toolIds?: ReadonlyArray<string>;
  readonly hostIds?: ReadonlyArray<string>;
  readonly deviceGroupIds?: ReadonlyArray<string>;
  readonly deviceIds?: ReadonlyArray<string>;
  readonly globalsDigest?: string;
  readonly triggerAssignments?: ReadonlyArray<string>;
}
export type ProvisioningState = "READY" | "PENDING" | "FAILED";
/** Persisted outcome of the latest profile application. state is READY only when every required package is READY. */
export interface ProvisioningStatus {
  readonly profileId: string;
  readonly profileDigest: string;
  readonly generation: number;
  readonly state: ProvisioningState;
  readonly packages: ReadonlyArray<ProvisioningPackageStatus>;
  readonly appliedAtUnixMs: number;
  readonly previousProfileDigest?: string;
  readonly changes?: ReadonlyArray<ProfileChange>;
}
/** The latest ProvisioningStatus of every applied deployment profile, by profile id. */
export interface ProvisioningStatusPage {
  readonly items: ReadonlyArray<ProvisioningStatus>;
}
export type ProvisioningStep = "VALIDATE" | "IMPORT" | "DEPLOY" | "RELEASE" | "ROLLOUT" | "ACTIVATE" | "ASSIGN" | "DONE";
/** Supersedes kills after two-person review. Issuer is always control. */
export interface RecoveryEvent {
  readonly eventId: string;
  readonly issuer: "control";
  readonly supersedes: ReadonlyArray<string>;
  readonly reviewers: ReadonlyArray<string>;
  readonly issuedAtUnixMs: number;
  readonly signature: string;
  readonly tenantId: string;
  readonly authorizationEpoch: number;
}
/** Bounded current-only preflight. Opaque cursors fence a changed tenant directory; observed facts never authorize a resend. */
export interface RecoveryPreflightPage {
  readonly items: ReadonlyArray<ToolRecoveryReadiness>;
  readonly nextCursor?: string;
  readonly observedAtUnixMs: number;
  readonly buildMode: "CURRENT_ONLY";
}
export type RecoveryReadinessReason = "ELIGIBLE" | "DISABLED" | "MISSING_PROFILE" | "PROFILE_CHANGED" | "NO_WRITE_ROUTES" | "UNREVIEWED_ROUTE" | "MISSING_GUARANTEE" | "REVIEW_EXPIRED" | "INDEPENDENT_REVIEW_REQUIRED" | "UNSUPPORTED_CREDENTIAL" | "UNQUALIFIED_EXECUTOR";
/** Request a reviewed recovery event. */
export interface RecoveryRequest {
  readonly supersedes: ReadonlyArray<string>;
  readonly reason: string;
}
export type RefusalReason = "BUSY" | "DIGEST_NOT_PRESENT" | "STALE_SEQUENCE" | "PERMIT_INVALID" | "PERMIT_EXPIRED" | "STORE_UNAVAILABLE" | "AUDIT_UNAVAILABLE" | "UNSUPPORTED_TIER" | "KILLED";
/** Authenticated Gateway context v2. Carries no device: server-side agents have none (decision 7). */
export interface RequestContext {
  readonly requestId: string;
  readonly tenantId: string;
  readonly mode: RequestMode;
  readonly credentialKind: CredentialKind;
  readonly issuer?: string;
  readonly userId?: string;
  readonly agentId?: string;
  readonly workloadBindingId?: string;
  readonly chain: ReadonlyArray<ActorHop>;
  readonly sessionEpoch?: number;
  readonly credentialEpoch?: number;
  readonly delegatedSessionEpoch?: number;
  readonly expiresAtUnixMs?: number;
  readonly bindingId?: string;
  readonly credentialSha256?: string;
}
export type RequestMode = "HUMAN" | "DELEGATED" | "SERVICE";
export type ReservationOutcome = "NEW" | "EXISTING" | "IDEMPOTENCY_CONFLICT" | "IDEMPOTENCY_KEY_IN_USE" | "EXPIRED_KEY";
/** Terminal output frame. */
export interface ResultFrame {
  readonly kind: "RESULT";
  readonly resultType: ResultType;
  readonly content: ReadonlyArray<Record<string, unknown>>;
  readonly structuredContent?: Record<string, unknown>;
  readonly isError: boolean;
  readonly error?: ToolErrorBody;
  readonly provenance?: ResultProvenance;
}
/** Tool Host to Gateway. */
export interface ResultMessage {
  readonly invocationId: string;
  readonly fencingToken?: string;
  readonly outcome: InvocationOutcome;
  readonly result?: ResultFrame;
}
export type ResultProvenance = "TOOL" | "UNTRUSTED_UPSTREAM";
export type ResultType = "complete" | "input_required" | "task";
export type Revision = number;
/** Rollout plan attached at enable. */
export interface RolloutPlan {
  readonly strategy: RolloutStrategy;
  readonly steps: ReadonlyArray<RolloutStep>;
  readonly autoRollback: boolean;
}
/** One exposure step. */
export interface RolloutStep {
  readonly percent: number;
  readonly soakSeconds: number;
}
export type RolloutStrategy = "ALL_AT_ONCE" | "COHORT";
/** Declared HTTP route, without host values. */
export interface RouteDeclaration {
  readonly id: string;
  readonly destination: string;
  readonly method: HttpMethod;
  readonly path: string;
  readonly query: ReadonlyArray<string>;
  readonly headers: ReadonlyArray<string>;
  readonly requestContentTypes: ReadonlyArray<string>;
  readonly maxRequestBytes: number;
  readonly maxResponseBytes: number;
  readonly streaming: Streaming;
  readonly timeoutMs: number;
  readonly auth?: string;
}
/** Tool configuration review binds the exact declaration to an immutable profile/route. Direct or self-reviewed metadata is insufficient. */
export interface RouteDedupeConfiguration {
  readonly profileDigest: string;
  readonly routeId: string;
  readonly guarantee: TargetDedupeGuarantee;
}
/** Operator-reviewed generic route intent. Financial/destructive and declared consent-required routes require immutable exact-effect approval and atomic slot authority. */
export interface RouteEffectPolicy {
  readonly routeId: string;
  readonly classification: EffectClassification;
  readonly consentRequired: boolean;
  readonly acknowledgedUnfencedRisk: boolean;
  readonly intent: EffectIntentBlueprint;
  readonly targetDedupeGuarantee?: TargetDedupeGuarantee;
  readonly fencedTarget?: FencedTarget;
  readonly authoritativeResponse?: boolean;
}
/** Review stamp created by Control, never accepted from package or worker input. */
export interface RouteEffectReview {
  readonly policy: RouteEffectPolicy;
  readonly reviewedBy: string;
  readonly reviewedAtUnixMs: number;
}
/** Current reviewed contract facts for one write route; no operation-specific retry authority. */
export interface RouteRecoveryReadiness {
  readonly routeId: string;
  readonly reason: RecoveryReadinessReason;
  readonly lookupAvailable: boolean;
  readonly reviewExpiresAtUnixMs?: number;
}
/** One retained run-response event. cursor is assigned by Control and orders replay; timestamps are display data only. */
export interface RunEvent {
  readonly cursor: number;
  readonly source: RunEventSource;
  readonly kind: RunEventKind;
  readonly attempt?: number;
  readonly sequence?: number;
  readonly executorId?: string;
  readonly emittedAtUnixMs?: number;
  readonly recordedAtUnixMs: number;
  readonly state?: string;
  readonly result?: ResultFrame;
  readonly level?: LogLevel;
  readonly message?: string;
  readonly fraction?: number;
  readonly requestId?: string;
  readonly request?: Record<string, unknown>;
}
/** Control acknowledgement: the highest contiguous sequence stored for the attempt, and how many frames were already present or refused by retention bounds. */
export interface RunEventAck {
  readonly invocationId: string;
  readonly attempt: number;
  readonly acceptedThrough: number;
  readonly duplicates: number;
  readonly refused: number;
}
/** Executor to Control: frames of one admitted attempt, bound to the invocation and the fencing token its permit consumption returned. Redelivery of the same sequence is idempotent. droppedFrames counts frames the executor discarded under its own bounds. */
export interface RunEventBatch {
  readonly invocationId: string;
  readonly fencingToken: string;
  readonly attempt: number;
  readonly events: ReadonlyArray<RunEventFrame>;
  readonly droppedFrames?: number;
}
/** One redacted non-terminal SDK frame (LOG, PROGRESS or INPUT_REQUEST) as the executor forwards it. sequence is monotonic per invocation attempt; the executor never renumbers a frame it resends. */
export interface RunEventFrame {
  readonly sequence: number;
  readonly emittedAtUnixMs: number;
  readonly kind: RunEventKind;
  readonly level?: LogLevel;
  readonly message?: string;
  readonly fraction?: number;
  readonly requestId?: string;
  readonly request?: Record<string, unknown>;
}
/** Sequences of an attempt that never arrived; they are reported, never invented. */
export interface RunEventGap {
  readonly attempt: number;
  readonly fromSequence: number;
  readonly toSequence: number;
}
export type RunEventKind = "LOG" | "PROGRESS" | "INPUT_REQUEST" | "STATE" | "RESULT";
/** Authorized replay page after a cursor. terminal is the authoritative ledger state; truncated, droppedFrames, gaps and expired say explicitly what is not shown. */
export interface RunEventPage {
  readonly invocationId: string;
  readonly state: string;
  readonly terminal: boolean;
  readonly toolId?: string;
  readonly executorId?: string;
  readonly events: ReadonlyArray<RunEvent>;
  readonly nextCursor: number;
  readonly more: boolean;
  readonly truncated: boolean;
  readonly droppedFrames: number;
  readonly expired: boolean;
  readonly gaps: ReadonlyArray<RunEventGap>;
}
export type RunEventSource = "EXECUTOR" | "PLATFORM";
/** Language runtime a tool needs. */
export interface RuntimeDeclaration {
  readonly runtimeId: string;
  readonly language: string;
  readonly version: string;
  readonly baseImageDigest?: string;
}
export type RuntimeTier = "OCI_SANDBOX" | "WASI" | "HOST_NATIVE";
/** SDK that built the package. */
export interface SdkInfo {
  readonly language: SdkLanguage;
  readonly version: string;
  readonly protocol: ProtocolRange;
  readonly descriptorGeneration: number;
}
export type SdkLanguage = "JAVA" | "PYTHON" | "TYPESCRIPT" | "DOTNET";
/** Declared secret; never a value. */
export interface SecretDeclaration {
  readonly name: string;
  readonly type: ValueType;
  readonly scope: SecretScope;
}
/** Secret handle, redeemed per call with the fencing token. Never a value. */
export interface SecretHandle {
  readonly name: string;
  readonly handle: string;
}
export type SecretReference = string;
export type SecretScope = "GROUP" | "USER";
/** One security delta. UNCLASSIFIED counts as widening. */
export interface SecurityDeltaItem {
  readonly kind: SecurityDeltaKind;
  readonly toolId?: string;
  readonly widening: boolean;
  readonly summary: string;
}
export type SecurityDeltaKind = "PERMISSION" | "DESTINATION" | "ROUTE" | "SECRET" | "CONNECTION" | "CLAIM" | "RUNTIME_TIER" | "PUBLISHER_KEY" | "BASE_IMAGE" | "KIND" | "EFFECT_SAFETY" | "BUSINESS_KEY_NAMESPACE" | "UNCLASSIFIED";
export type SemanticVersion = string;
/** Approved destination with its reviewed host. */
export interface ServiceDestination {
  readonly id: string;
  readonly scheme: DestinationScheme;
  readonly host: string;
  readonly port: number;
  readonly tls: TlsSettings;
  readonly mode: EgressMode;
}
/** Service profile. Its digest and revision are pinned in the permit. */
export interface ServiceProfile {
  readonly profileId: string;
  readonly revision: number;
  readonly packageId: string;
  readonly destinations: ReadonlyArray<ServiceDestination>;
  readonly routes: ReadonlyArray<RouteDeclaration>;
  readonly privateRanges: ReadonlyArray<PrivateRangeApproval>;
  readonly effectReviews?: ReadonlyArray<RouteEffectReview>;
  readonly nativeMcpEffects?: ReadonlyArray<NativeMcpEffectReview>;
}
export type ServiceRoute = RouteDeclaration;
export type Sha256 = string;
/** JWS with the fixed toolgate-effect-grant-v1 type; not interchangeable with admission or service permits. */
export interface SignedEffectGrant {
  readonly jws: string;
}
/** Compact JWS over InvocationPermitClaims. */
export interface SignedInvocationPermit {
  readonly jws: string;
}
/** RFC 7515 compact RS256 JWS with a protected toolgate-discovery+jws header and TenantDiscovery v2 payload. No v1 or alternate-algorithm fallback. */
export interface SignedTenantDiscovery {
  readonly jws: string;
}
/** Response of GET /api/control/v1/endpoint/triggers/desired. */
export interface SignedTriggerDesiredDocument {
  readonly document: string;
}
export type Slug = string;
export type Streaming = "NONE" | "RESPONSE" | "BIDIRECTIONAL";
/** Authenticated target consumption of an exact accepted request, after its durable local claim commits. Replays return status only. */
export interface TargetClaimConsumption {
  readonly grant: SignedEffectGrant;
  readonly claimToken: string;
  readonly httpRequestDigest: string;
  readonly executorKeySha256: string;
}
export type TargetDedupeDifferentBody = "REJECT" | "REPLAY_FIRST";
/** Explicit operator-reviewed target contract; its presence alone never authorizes resend. */
export interface TargetDedupeGuarantee {
  readonly documentationUrl: string;
  readonly retentionMs: number;
  readonly scope: TargetDedupeScope;
  readonly scopeBindingDigest: string;
  readonly differentBody: TargetDedupeDifferentBody;
  readonly reviewExpiresAtUnixMs: number;
  readonly header: string;
  readonly credentialVersion?: number;
  readonly statusRouteId?: string;
}
export type TargetDedupeScope = "GLOBAL" | "ACCOUNT" | "API_KEY";
/** Scoped operator result for one read-only target lookup. Effect status does not imply whole-operation completion; no target key, receipt or credential is exposed. */
export interface TargetEffectLookupResult {
  readonly invocationId: string;
  readonly effectId: string;
  readonly state: TargetEffectStatus;
  readonly outcomeRevision: number;
  readonly evidenceDigest?: string;
}
export type TargetEffectStatus = "UNKNOWN" | "PENDING" | "COMPLETED" | "FAILED";
/** Current target lookup response. Terminal evidence must match the stored key/body and include a stable business receipt and result digest; unknown/pending never authorize execution. FAILED means a durable target witness that the effect was not applied; an ordinary failed HTTP/business response is insufficient. */
export interface TargetEffectStatusReply {
  readonly key: string;
  readonly state: TargetEffectStatus;
  readonly bodyDigest?: string;
  readonly businessReceipt?: string;
  readonly resultDigest?: string;
}
export type TargetKind = "TOOL_HOST_POOL" | "DEVICE_GROUP";
/** Whether this request declared the MCP Tasks extension, and the owner digest a task would be bound to (invocation-state-v2.md §7). */
export interface TaskCapability {
  readonly declared: boolean;
  readonly ownerDigest: string;
}
/** tasks/update input, relayed by the Gateway to the waiting tool (invocation-state-v2.md §7). */
export interface TaskInputSubmission {
  readonly inputResponses: unknown;
}
/** Latest progress. */
export interface TaskProgress {
  readonly fraction: number;
  readonly message?: string;
  readonly atUnixMs: number;
}
export type TaskState = "ACCEPTED" | "AWAITING_APPROVAL" | "QUEUED" | "DISPATCHED" | "RUNNING" | "INPUT_REQUIRED" | "CANCEL_REQUESTED" | "COMPLETED" | "FAILED" | "REJECTED" | "EXPIRED" | "CANCELLED" | "OUTCOME_UNKNOWN";
/** One recorded transition. */
export interface TaskTransition {
  readonly from: TaskState;
  readonly to: TaskState;
  readonly actor: TransitionActor;
  readonly atUnixMs: number;
  readonly reason?: string;
}
/** A task as Control returns it to the Gateway for tasks/get (invocation-state-v2.md §7). result is present only in a terminal state. */
export interface TaskView {
  readonly invocationId: string;
  readonly task: InvocationTask;
  readonly result?: ResultFrame;
}
/** Declared TCP destination (tunnel mode). */
export interface TcpDeclaration {
  readonly id: string;
  readonly hostSetting: string;
  readonly port: number;
}
/** Signed tenant discovery v2. Exact HTTPS origins, configured/pinned UUID, lifetime, key continuity, CA purposes and active issuer are verified before enrollment or local identity access. */
export interface TenantDiscovery {
  readonly protocolVersion: 2;
  readonly tenantId: string;
  readonly issuer: string;
  readonly audiences: ReadonlyArray<string>;
  readonly serverId: string;
  readonly organization: string;
  readonly controlUrl: string;
  readonly gatewayUrl: string;
  readonly verificationUri: string;
  readonly minimumClientVersion: string;
  readonly issuedAtUnixMs: number;
  readonly expiresAtUnixMs: number;
  readonly keySetVersion: number;
  readonly discoveryKeys: DiscoveryKeySet;
  readonly deviceIssuerKeyId: string;
  readonly deviceAuthorities: ReadonlyArray<DiscoveryDeviceAuthority>;
}
export type TenantUuid = string;
/** Upstream TLS verification. */
export interface TlsSettings {
  readonly caBundle?: string;
  readonly spkiPins: ReadonlyArray<string>;
}
/** The tool's single permission and the resources it acts on (OLO M3.7). Absent: action invoke on tool://{toolId}. */
export interface ToolAuthorization {
  readonly action: string;
  readonly resources: ReadonlyArray<string>;
}
/** Tool definition v2: the semantic descriptor plus packaging members outside the digest. */
export interface ToolDefinition {
  readonly descriptor: ToolDescriptor;
  readonly toolDescriptorDigest: string;
  readonly runtimeId?: string;
  readonly entryPoint?: string;
  readonly artifactIds: ReadonlyArray<string>;
  readonly limits?: ToolLimits;
}
/** Semantic tool descriptor, generation 1. Identical in standalone and governed mode. */
export interface ToolDescriptor {
  readonly descriptorGeneration: 1;
  readonly toolId: string;
  readonly mcpName: string;
  readonly kind: ToolKind;
  readonly title: string;
  readonly description: string;
  readonly useWhen?: string;
  readonly inputSchema: Record<string, unknown>;
  readonly outputSchema?: Record<string, unknown>;
  readonly errors: ReadonlyArray<ErrorDeclaration>;
  readonly effect: ToolEffect;
  readonly businessKey: BusinessKeySettings;
  readonly execution: ExecutionSettings;
  readonly reconcileTool?: string;
  readonly tiers?: ReadonlyArray<RuntimeTier>;
  readonly routes: ReadonlyArray<RouteDeclaration>;
  readonly destinations: ReadonlyArray<DestinationDeclaration>;
  readonly httpAuth: ReadonlyArray<HttpAuthDeclaration>;
  readonly tcp: ReadonlyArray<TcpDeclaration>;
  readonly variables: ToolVariables;
  readonly permissions: ReadonlyArray<Permission>;
  readonly toolsets: ReadonlyArray<string>;
  readonly authorization?: ToolAuthorization;
  readonly reconciliation?: ToolReconciliation;
}
/** Effect settings with defaults resolved. */
export interface ToolEffect {
  readonly safety: EffectSafety;
  readonly destructive: boolean;
  readonly openWorld: boolean;
}
/** Error per tool-sdk/spec/authoring/errors.md. */
export interface ToolErrorBody {
  readonly code: string;
  readonly message: string;
  readonly retryable: boolean;
  readonly data?: Record<string, unknown>;
}
/** One deployed tool a Tool Host runs. The host reports it in its check-in as a local tool, so Control places calls for it there. */
export interface ToolHostAssignment {
  readonly toolId: string;
  readonly action: string;
  readonly description: string;
  readonly enabled: boolean;
  readonly inputSchema: Record<string, unknown>;
  readonly toolDigest: string;
  readonly packageDigest: string;
}
/** What a registered Tool Host runs: its tools, and the deployments whose package, service profile and globals it fetches by digest. */
export interface ToolHostAssignments {
  readonly hostId: string;
  readonly tools: ReadonlyArray<ToolHostAssignment>;
  readonly deployments: ReadonlyArray<PackageDeployment>;
}
export type ToolHostDispatchState = "QUEUED" | "CLAIMED" | "ADMITTED" | "REFUSED" | "FINISHED" | "EXPIRED";
/** A dispatch the Gateway handed to Control for a Tool Host that fetches its calls (pull mode), with the host's admission and result once it has sent them. */
export interface ToolHostDispatchStatus {
  readonly invocationId: string;
  readonly hostId: string;
  readonly state: ToolHostDispatchState;
  readonly admission?: AdmissionResponse;
  readonly result?: ResultMessage;
}
/** Tool Host registration with its workload identity (mTLS). */
export interface ToolHostRegistration {
  readonly hostId: string;
  readonly poolId: string;
  readonly version: string;
  readonly protocol: ProtocolRange;
  readonly launcherVersion: string;
  readonly tiers: ReadonlyArray<RuntimeTier>;
}
export type ToolId = string;
/** First stdin frame. */
export interface ToolInput {
  readonly protocolVersion: 2;
  readonly invocationId: string;
  readonly taskId?: string;
  readonly toolId: string;
  readonly entryPoint: string;
  readonly arguments: Record<string, unknown>;
  readonly globals: Record<string, unknown>;
  readonly claims: Record<string, unknown>;
  readonly secretHandles: ReadonlyArray<SecretHandle>;
  readonly deadlineUnixMs: number;
  readonly idempotencyKey?: string;
  readonly catalogRevision: string;
  readonly traceparent?: string;
  readonly fencingToken?: string;
  readonly executionContext?: ExecutionContext;
}
export type ToolKind = "SERVER" | "CLIENT";
/** Tool resource requests; each at most the platform ceiling (platform-requirements.md §13.5). */
export interface ToolLimits {
  readonly memoryBytes?: number;
  readonly maxInputBytes?: number;
  readonly maxOutputBytes?: number;
  readonly maxArgumentProperties?: number;
}
export type ToolLocalName = string;
export type ToolReconciliation = "DOWNSTREAM_IDEMPOTENCY" | "STATUS_LOOKUP" | "MANUAL";
/** Fresh-build preflight for tools declaring downstream idempotency. Eligibility is configured capability only; each retry independently needs qualified complete history, current policy/consent and its original window. No key, receipt or credential is exposed. */
export interface ToolRecoveryReadiness {
  readonly tenantId: string;
  readonly toolId: string;
  readonly name: string;
  readonly automaticResendEligible: boolean;
  readonly effectiveMethod: V1.ReconciliationMethod;
  readonly reason: RecoveryReadinessReason;
  readonly routes: ReadonlyArray<RouteRecoveryReadiness>;
}
/** Declared configuration and identity inputs. */
export interface ToolVariables {
  readonly globals: ReadonlyArray<GlobalDeclaration>;
  readonly secrets: ReadonlyArray<SecretDeclaration>;
  readonly claims: ReadonlyArray<ClaimDeclaration>;
}
export type TransitionActor = "GATEWAY" | "CONTROL" | "TOOL_HOST" | "CLIENT" | "ADMIN";
/** Every emit of this process up to emitSeq is resolved at Control. */
export interface TriggerAcceptedUpToFrame {
  readonly kind: "ACCEPTED_UPTO";
  readonly emitSeq: number;
}
/** Declarative assignment resource (plan 9.1). */
export interface TriggerAssignment {
  readonly apiVersion: "toolgate.olo/v1";
  readonly kind: "TriggerAssignment";
  readonly metadata: TriggerAssignmentMetadata;
  readonly spec: TriggerAssignmentSpec;
  readonly status: TriggerAssignmentStatus;
}
/** One assignment condition. */
export interface TriggerAssignmentCondition {
  readonly type: TriggerAssignmentConditionType;
  readonly status: TriggerConditionStatus;
  readonly reason: string;
  readonly message?: string;
  readonly lastTransitionTime: string;
}
export type TriggerAssignmentConditionType = "Available" | "Progressing";
/** Body of POST /api/control/v1/triggers/assignments. */
export interface TriggerAssignmentCreate {
  readonly name: string;
  readonly labels?: ReadonlyArray<TriggerLabel>;
  readonly spec: TriggerAssignmentSpec;
}
/** Server-assigned assignment metadata. */
export interface TriggerAssignmentMetadata {
  readonly name: string;
  readonly uid: string;
  readonly generation: number;
  readonly configRevision: number;
  readonly resourceVersion: string;
  readonly labels: ReadonlyArray<TriggerLabel>;
  readonly createdAtUnixMs: number;
  readonly updatedAtUnixMs: number;
}
export type TriggerAssignmentName = string;
/** One page of assignments. */
export interface TriggerAssignmentPage {
  readonly items: ReadonlyArray<TriggerAssignment>;
  readonly nextPageToken?: string;
}
/** Result of an assignment mutation, or of its dry run. */
export interface TriggerAssignmentResult {
  readonly assignment: TriggerAssignment;
  readonly dryRun: boolean;
  readonly changes: ReadonlyArray<TriggerInstanceChange>;
}
/** Desired assignment of one trigger definition (plan 9.1). */
export interface TriggerAssignmentSpec {
  readonly trigger: string;
  readonly packageVersion: string;
  readonly target: TriggerTarget;
  readonly config: Record<string, unknown>;
  readonly globals?: Record<string, unknown>;
  readonly desiredState: TriggerDesiredState;
  readonly strategy?: TriggerRolloutStrategy;
}
/** Observed assignment status. */
export interface TriggerAssignmentStatus {
  readonly observedGeneration: number;
  readonly instances: TriggerInstanceCounts;
  readonly conditions: ReadonlyArray<TriggerAssignmentCondition>;
}
/** Barrier advanced to that checkpoint at that level. */
export interface TriggerCheckpointAckFrame {
  readonly kind: "CHECKPOINT_ACK";
  readonly checkpointId: number;
  readonly level: TriggerCheckpointLevel;
}
export type TriggerCheckpointBody = string;
/** Explicit checkpoint; subject to the same barrier as position. */
export interface TriggerCheckpointFrame {
  readonly kind: "CHECKPOINT";
  readonly checkpointId: number;
  readonly afterEmitSeq: number;
  readonly state: string;
}
export type TriggerCheckpointLevel = "LOCAL" | "ACCEPTED";
/** Committed checkpoint of one instance. */
export interface TriggerCheckpointMetadata {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly afterOutboxSeq: number;
  readonly level: TriggerCheckpointLevel;
  readonly version: number;
  readonly digest: string;
  readonly sizeBytes: number;
  readonly chunkCount: number;
}
/** Checkpoint metadata changed since the last ack; the body is inline only up to 4 KiB (plan 8.6). */
export interface TriggerCheckpointReport {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly afterOutboxSeq: number;
  readonly level: TriggerCheckpointLevel;
  readonly version: number;
  readonly digest: string;
  readonly sizeBytes: number;
  readonly inline?: string;
}
/** Started upload. */
export interface TriggerCheckpointUpload {
  readonly uploadId: string;
  readonly chunkBytes: 65536;
  readonly expiresAtUnixMs: number;
}
/** Start a checkpoint upload; idempotent on (instanceId, version). */
export interface TriggerCheckpointUploadRequest {
  readonly version: number;
  readonly leaseEpoch: number;
  readonly afterOutboxSeq: number;
  readonly level: TriggerCheckpointLevel;
  readonly sizeBytes: number;
  readonly digest: string;
}
export type TriggerClassification = "PUBLIC" | "INTERNAL" | "CONFIDENTIAL" | "RESTRICTED";
/** CloudEvents 1.0 JSON envelope written by the supervisor; authors never set source, type, dataschema or tg* attributes (plan 6.4). */
export interface TriggerCloudEvent {
  readonly specversion: "1.0";
  readonly id: string;
  readonly source: string;
  readonly type: string;
  readonly subject?: string;
  readonly time?: string;
  readonly datacontenttype: "application/json";
  readonly dataschema?: string;
  readonly data: unknown;
  readonly tgleaseepoch: number;
  readonly tgsequence: number;
  readonly tgkind: TriggerEventKind;
  readonly traceparent?: string;
}
/** One instance condition. */
export interface TriggerCondition {
  readonly type: TriggerConditionType;
  readonly status: TriggerConditionStatus;
  readonly reason: string;
  readonly message?: string;
  readonly lastTransitionTime: string;
}
export type TriggerConditionStatus = "True" | "False" | "Unknown";
export type TriggerConditionType = "Installed" | "Leased" | "Ready" | "Degraded" | "Reconciled" | "Stale" | "Unexpected";
export type TriggerConsumerKind = "SUBSCRIPTION" | "ACTION" | "TEST";
/** Monotonic counters for the current process lifetime of one instance. */
export interface TriggerCounters {
  readonly emitted: number;
  readonly rejected: number;
  readonly dropped: number;
  readonly emitTimeouts?: number;
  readonly restarts: number;
  readonly brokerCalls?: number;
  readonly possibleLossOnCrash?: number;
}
export type TriggerCursor = string;
/** Tenant fail-closed defaults for unlabelled data, per integration kind (plan 12.3). A default may be raised, never lowered below the shipped value. */
export interface TriggerDefaultClassifications {
  readonly sdkPackage: TriggerClassification;
  readonly mcpProxy: TriggerClassification;
  readonly external: TriggerClassification;
  readonly unknown: TriggerClassification;
}
/** Trigger export (ADR 058, plan 5.9): the signed trigger descriptor plus packaging members outside the digest. Trigger names share the package export namespace with tools. */
export interface TriggerDefinition {
  readonly descriptor: TriggerDescriptor;
  readonly triggerDescriptorDigest: string;
  readonly runtimeId: string;
  readonly entryPoint: string;
  readonly artifactIds: ReadonlyArray<string>;
}
/** One page of definitions. */
export interface TriggerDefinitionPage {
  readonly items: ReadonlyArray<TriggerDefinitionRecord>;
  readonly nextPageToken?: string;
}
/** A trigger export of an uploaded package version (plan 10.2). */
export interface TriggerDefinitionRecord {
  readonly triggerId: string;
  readonly packageId: string;
  readonly packageVersion: string;
  readonly packageDigest: string;
  readonly triggerDescriptorDigest: string;
  readonly descriptor: TriggerDescriptor;
  readonly securityDelta: ReadonlyArray<SecurityDeltaItem>;
}
/** One delivery of a routed event to one consumer. */
export interface TriggerDelivery {
  readonly deliveryId: string;
  readonly consumer: TriggerDeliveryConsumer;
  readonly cursor: string;
  readonly eventSource: string;
  readonly eventId: string;
  readonly eventType: string;
  readonly assignment: string;
  readonly state: TriggerDeliveryState;
  readonly attempts: number;
  readonly createdAtUnixMs: number;
  readonly updatedAtUnixMs: number;
  readonly nextAttemptAtUnixMs?: number;
  readonly reason?: string;
}
/** The consumer of a delivery. */
export interface TriggerDeliveryConsumer {
  readonly kind: TriggerConsumerKind;
  readonly name: string;
}
/** One page of deliveries. */
export interface TriggerDeliveryPage {
  readonly items: ReadonlyArray<TriggerDelivery>;
  readonly nextPageToken?: string;
}
export type TriggerDeliveryState = "Pending" | "InFlight" | "Delivered" | "RetryWait" | "Held" | "Superseded" | "DeadLettered" | "Skipped";
/** Signed semantic descriptor of one trigger export (plan 5.9). */
export interface TriggerDescriptor {
  readonly kind: TriggerKind;
  readonly triggerId: string;
  readonly mode: TriggerMode;
  readonly executors: ReadonlyArray<TriggerExecutor>;
  readonly eventType: string;
  readonly lossTolerant?: boolean;
  readonly configSchema: Record<string, unknown>;
  readonly eventSchema: Record<string, unknown>;
  readonly checkpointSchemaVersion: number;
  readonly sourceReplay: TriggerSourceReplay;
  readonly schedule: TriggerSchedule;
  readonly limits: TriggerLimits;
  readonly overflow: TriggerOverflow;
  readonly onTerminalRejection: TriggerTerminalRejectionPolicy;
  readonly snapshot?: TriggerSnapshotCapacity;
  readonly routes?: ReadonlyArray<string>;
  readonly tcpDestinations?: ReadonlyArray<string>;
  readonly secrets?: ReadonlyArray<string>;
  readonly permissions?: ReadonlyArray<string>;
  readonly tiers?: ReadonlyArray<string>;
  readonly selfTests?: ReadonlyArray<string>;
}
/** Signed desired trigger state for one executor; the payload of a compact JWS by the organization deployment key. */
export interface TriggerDesiredDocument {
  readonly formatVersion: 1;
  readonly tenantId: string;
  readonly executorId: string;
  readonly executor: TriggerExecutor;
  readonly generation: number;
  readonly issuedAtUnixMs: number;
  readonly expiresAtUnixMs: number;
  readonly instances: ReadonlyArray<TriggerDesiredInstance>;
}
/** One resolved instance in the desired document (plan 8.1). */
export interface TriggerDesiredInstance {
  readonly instanceId: string;
  readonly triggerId: string;
  readonly packageDigest: string;
  readonly triggerDescriptorDigest: string;
  readonly configRevision: number;
  readonly config: Record<string, unknown>;
  readonly bindingDigest: string;
  readonly desiredState: TriggerDesiredState;
}
export type TriggerDesiredJws = string;
export type TriggerDesiredState = "Running" | "Paused" | "Stopped";
export type TriggerDesiredStateSource = string;
/** Control-side terminal rejection of one record. */
export interface TriggerDisposition {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly outboxSeq: number;
  readonly id: string;
  readonly disposition: TriggerDispositionKind;
  readonly reason: string;
}
export type TriggerDispositionKind = "REJECTED_TERMINAL";
/** Control's terminal disposition of a stored record: a loss record, or a Control-side rejection on re-validation (plan 6.6). */
export interface TriggerDispositionView {
  readonly disposition: TriggerDispositionKind;
  readonly reason: string;
}
/** Completes or fails one emit() future. */
export interface TriggerEmitAckFrame {
  readonly kind: "EMIT_ACK";
  readonly emitSeq: number;
  readonly status: TriggerEmitStatus;
  readonly reason?: string;
  readonly outboxSeq?: number;
}
/** One event; the supervisor wraps it in the CloudEvents envelope. */
export interface TriggerEmitFrame {
  readonly kind: "EMIT";
  readonly emitSeq: number;
  readonly id?: string;
  readonly subject?: string;
  readonly time?: string;
  readonly data: unknown;
  readonly position?: string;
}
export type TriggerEmitStatus = "LOCAL_DURABLE" | "RETRYABLE_REJECTION" | "TERMINAL_REJECTION";
export type TriggerEventId = string;
export type TriggerEventKind = "fired" | "state" | "rejected";
/** One page of an instance's stored records, in (leaseEpoch, outboxSeq) order. */
export interface TriggerEventPage {
  readonly items: ReadonlyArray<TriggerStoredEvent>;
  readonly nextPageToken?: string;
}
export type TriggerEventType = string;
export type TriggerExecutor = "SERVER" | "CLIENT";
export type TriggerExecutorId = string;
/** Last frame on a clean stop. */
export interface TriggerExitFrame {
  readonly kind: "EXIT";
  readonly code: number;
}
export type TriggerFrameKind = "TRIGGER_START" | "EMIT_ACK" | "ACCEPTED_UPTO" | "CHECKPOINT_ACK" | "RECONCILE" | "PAUSE" | "RESUME" | "STOP" | "READY" | "EMIT" | "CHECKPOINT" | "HEALTH" | "HEARTBEAT" | "EXIT";
/** From reportHealth. */
export interface TriggerHealthFrame {
  readonly kind: "HEALTH";
  readonly status: TriggerHealthStatus;
  readonly reason?: string;
}
export type TriggerHealthStatus = "HEALTHY" | "DEGRADED" | "UNHEALTHY";
/** Sent every 10 s by the SDK runtime. */
export interface TriggerHeartbeatFrame {
  readonly kind: "HEARTBEAT";
}
export type TriggerId = string;
/** One instance a mutation adds, changes or removes. */
export interface TriggerInstanceChange {
  readonly instanceId: string;
  readonly executorId: string;
  readonly change: TriggerInstanceChangeKind;
  readonly oldDesiredState?: TriggerDesiredState;
  readonly newDesiredState?: TriggerDesiredState;
}
export type TriggerInstanceChangeKind = "Added" | "Updated" | "Removed" | "Unchanged";
/** Instances of an assignment by phase. */
export interface TriggerInstanceCounts {
  readonly desired: number;
  readonly pending: number;
  readonly starting: number;
  readonly running: number;
  readonly paused: number;
  readonly stopped: number;
  readonly failed: number;
  readonly unsupported: number;
  readonly stale: number;
}
export type TriggerInstanceId = string;
/** One page of instances. */
export interface TriggerInstancePage {
  readonly items: ReadonlyArray<TriggerInstanceView>;
  readonly nextPageToken?: string;
}
/** Executor snapshot entry for one held instance (plan 8.2). */
export interface TriggerInstanceReport {
  readonly instanceId: string;
  readonly configRevision: number;
  readonly leaseEpoch?: number;
  readonly phase: TriggerPhase;
  readonly conditions: ReadonlyArray<TriggerCondition>;
  readonly lastEventAt?: string;
  readonly lastReconcileAt?: string;
  readonly counters: TriggerCounters;
  readonly outbox: TriggerOutboxStatus;
}
/** Read-only instance resource (plan 9.2). */
export interface TriggerInstanceView {
  readonly instanceId: string;
  readonly assignment: string;
  readonly triggerId: string;
  readonly executor: TriggerExecutor;
  readonly executorId: string;
  readonly packageDigest: string;
  readonly triggerDescriptorDigest: string;
  readonly configRevision: number;
  readonly desiredState: TriggerDesiredState;
  readonly desiredStateSource: string;
  readonly phase: TriggerPhase;
  readonly conditions: ReadonlyArray<TriggerCondition>;
  readonly leaseEpoch?: number;
  readonly lastSeenAtUnixMs?: number;
  readonly counters?: TriggerCounters;
  readonly outbox?: TriggerOutboxStatus;
  readonly lastEventAt?: string;
  readonly lastReconcileAt?: string;
}
export type TriggerKind = "SERVER_TRIGGER" | "CLIENT_TRIGGER";
/** One assignment label. */
export interface TriggerLabel {
  readonly key: string;
  readonly value: string;
}
/** Run lease for one instance (plan 7). It authorizes running and reporting only. */
export interface TriggerLease {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly leaseToken: string;
  readonly expiresAtUnixMs: number;
}
export type TriggerLeaseToken = string;
export type TriggerLifecycleAction = "Deploy" | "Run" | "Pause" | "Stop" | "Remove" | "Clear";
/** Declared per-instance limits. */
export interface TriggerLimits {
  readonly maxEventsPerHour: number;
  readonly maxEventBytes: number;
  readonly maxCheckpointBytes: number;
  readonly memoryMiB?: number;
  readonly maxBrokerCallsPerMinute?: number;
  readonly stopGraceMs: number;
  readonly emitTimeoutMs?: number;
}
export type TriggerMessage = string;
export type TriggerMode = "POLL" | "PUSH";
/** Highest contiguous resolved outboxSeq for one (instance, epoch). */
export interface TriggerOutboxAck {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly outboxSeq: number;
}
/** One outbox record sent to Control, oldest unacknowledged first. */
export interface TriggerOutboxRecord {
  readonly instanceId: string;
  readonly event: TriggerCloudEvent;
}
/** Outbox depth for one instance. */
export interface TriggerOutboxStatus {
  readonly depth: number;
  readonly oldestAgeMs: number;
}
export type TriggerOverflow = "BLOCK" | "DROP_OLDEST" | "DROP_NEWEST";
export type TriggerPageToken = string;
/** Pause the instance. */
export interface TriggerPauseFrame {
  readonly kind: "PAUSE";
}
export type TriggerPhase = "Pending" | "Starting" | "Running" | "Paused" | "Stopped" | "Failed" | "Unsupported" | "Removed";
/** Producer identity Control attaches from the mTLS certificate, lease and signed package; never from the payload. */
export interface TriggerProducer {
  readonly kind: TriggerProducerKind;
  readonly executorId?: string;
  readonly deviceGroups?: ReadonlyArray<string>;
  readonly assignment: string;
  readonly instanceId: string;
  readonly leaseEpoch?: number;
  readonly packageDigest?: string;
  readonly triggerDescriptorDigest?: string;
}
export type TriggerProducerKind = "DEVICE" | "TOOL_HOST" | "SCHEDULE";
/** start() completed (push) or config validated (poll). */
export interface TriggerReadyFrame {
  readonly kind: "READY";
}
export type TriggerReason = string;
/** Run reconcile(). */
export interface TriggerReconcileFrame {
  readonly kind: "RECONCILE";
}
/** Drop the outbox entries of this lease epoch, stop the instance and resync. Records of other epochs are unaffected. */
export interface TriggerRejection {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly reason: TriggerRejectionReason;
}
export type TriggerRejectionReason = "UnknownInstance" | "NotAssigned" | "StaleLeaseEpoch" | "StaleConfigRevision";
/** Resume the instance. */
export interface TriggerResumeFrame {
  readonly kind: "RESUME";
}
/** Retryable rejection; records from fromOutboxSeq are kept and re-sent. */
export interface TriggerRetryLater {
  readonly instanceId: string;
  readonly leaseEpoch: number;
  readonly fromOutboxSeq: number;
  readonly retryAfterMs: number;
}
/** Revoked lease. */
export interface TriggerRevocation {
  readonly instanceId: string;
  readonly reason: TriggerRevocationReason;
}
export type TriggerRevocationReason = "AssignmentStopped" | "AssignmentRemoved" | "PackageSuspended" | "KillSwitch" | "ExecutorDeregistered" | "DeviceRevoked" | "Compromised" | "Reassigned";
/** Availability limit for a rolling trigger update. */
export interface TriggerRollingUpdate {
  readonly maxUnavailable: string;
}
/** Client package and configuration rollout strategy. */
export interface TriggerRolloutStrategy {
  readonly rollingUpdate: TriggerRollingUpdate;
}
/** POLL interval or PUSH resync interval. */
export interface TriggerSchedule {
  readonly intervalMs?: number;
  readonly resyncIntervalMs?: number;
}
export type TriggerSequence = number;
/** Tenant trigger settings (GET and PUT /api/control/v1/triggers/settings). */
export interface TriggerSettings {
  readonly eventRetentionDays: number;
  readonly defaultClassification: TriggerDefaultClassifications;
}
/** Declared SnapshotState bounds (plan 5.6). */
export interface TriggerSnapshotCapacity {
  readonly capacity: number;
  readonly maxKeyBytes: number;
}
/** One page of a frozen executor snapshot (plan 8.5). Pages from different generations are never combined. */
export interface TriggerSnapshotPage {
  readonly snapshotGeneration: number;
  readonly snapshotDigest: string;
  readonly page: number;
  readonly pageCount: number;
  readonly pageDigest: string;
  readonly instances: ReadonlyArray<TriggerInstanceReport>;
}
/** Acknowledged snapshot page. */
export interface TriggerSnapshotPageAck {
  readonly snapshotGeneration: number;
  readonly page: number;
}
export type TriggerSourceReplay = "EVENT_LOG" | "STATE_SNAPSHOT" | "NON_REPLAYABLE";
/** First stdin line, exactly once. */
export interface TriggerStartFrame {
  readonly kind: "TRIGGER_START";
  readonly triggerId: string;
  readonly instanceId: string;
  readonly configRevision: number;
  readonly leaseEpoch: number;
  readonly config: Record<string, unknown>;
  readonly globals?: Record<string, unknown>;
  readonly secretHandles?: ReadonlyArray<string>;
  readonly checkpoint?: string;
}
/** Graceful stop. */
export interface TriggerStopFrame {
  readonly kind: "STOP";
  readonly reason: string;
  readonly graceMs: number;
}
/** One record Control stored for an instance (plan 6.4): the event as the executor sent it, the producer Control attached from the certificate, the lease and the signed package, and when Control received it. */
export interface TriggerStoredEvent {
  readonly event: TriggerCloudEvent;
  readonly producer: TriggerProducer;
  readonly receivedAtUnixMs: number;
  readonly disposition?: TriggerDispositionView;
  readonly classification?: TriggerClassification;
}
/** A client message on `toolgate.triggers.v1`. subscribe: subscription, optional resumeAfter. watch: sources, optional filter. ack: subscription, cursor. credit: n. unsubscribe: subscription. */
export interface TriggerStreamClientMessage {
  readonly type: TriggerStreamClientType;
  readonly subscription?: string;
  readonly resumeAfter?: string;
  readonly sources?: TriggerSubscriptionSources;
  readonly filter?: string;
  readonly cursor?: string;
  readonly n?: number;
}
export type TriggerStreamClientType = "subscribe" | "watch" | "ack" | "credit" | "unsubscribe";
/** An error on the stream, with the status and code an HTTP call would get. */
export interface TriggerStreamError {
  readonly status: number;
  readonly code: string;
  readonly detail?: string;
}
/** A server message on `toolgate.triggers.v1`. subscribed: subscription. event: subscription (absent for watch), cursor, event. gap: subscription, fromCursor, toCursor, reason RetentionExpired. revoked: subscription, reason. error: error. */
export interface TriggerStreamServerMessage {
  readonly type: TriggerStreamServerType;
  readonly subscription?: string;
  readonly cursor?: string;
  readonly event?: TriggerViewEvent;
  readonly fromCursor?: string;
  readonly toCursor?: string;
  readonly reason?: string;
  readonly error?: TriggerStreamError;
}
export type TriggerStreamServerType = "subscribed" | "event" | "gap" | "revoked" | "error";
/** A single-use WebSocket ticket (plan 13.2), valid for 30 s, sent as the subprotocol `ticket.` followed by the ticket value. */
export interface TriggerStreamTicket {
  readonly ticket: string;
  readonly expiresAtUnixMs: number;
}
/** Subscription resource. */
export interface TriggerSubscription {
  readonly apiVersion: "toolgate.olo/v1";
  readonly kind: "TriggerSubscription";
  readonly metadata: TriggerAssignmentMetadata;
  readonly spec: TriggerSubscriptionSpec;
  readonly status: TriggerSubscriptionStatus;
}
/** Body of POST /api/control/v1/triggers/subscriptions. */
export interface TriggerSubscriptionCreate {
  readonly name: string;
  readonly spec: TriggerSubscriptionSpec;
}
/** One page of subscriptions. */
export interface TriggerSubscriptionPage {
  readonly items: ReadonlyArray<TriggerSubscription>;
  readonly nextPageToken?: string;
}
export type TriggerSubscriptionPhase = "Active" | "Suspended" | "Expired";
/** Explicit sources of a subscription (plan 13.1); there is no wildcard. Control refuses a source listed twice. */
export interface TriggerSubscriptionSources {
  readonly assignments: ReadonlyArray<string>;
}
/** A durable socket subscription (plan 13.1). */
export interface TriggerSubscriptionSpec {
  readonly owner?: string;
  readonly sources: TriggerSubscriptionSources;
  readonly filter?: string;
  readonly includeState?: boolean;
  readonly expiresAtUnixMs: number;
}
/** Subscription status. */
export interface TriggerSubscriptionStatus {
  readonly phase: TriggerSubscriptionPhase;
  readonly reason?: string;
  readonly clearance: TriggerClassification;
  readonly ackedCursor?: string;
}
/** Trigger block of every executor check-in (plan 8.2, 8.5). */
export interface TriggerSync {
  readonly observedGeneration: number;
  readonly snapshot?: TriggerSnapshotPage;
  readonly checkpoints?: ReadonlyArray<TriggerCheckpointReport>;
  readonly events?: ReadonlyArray<TriggerOutboxRecord>;
  readonly pending: number;
}
/** Trigger block of the check-in ack (plan 8.3, 8.5). */
export interface TriggerSyncAck {
  readonly generation: number;
  readonly maxCheckInBytes: number;
  readonly checkInNow?: boolean;
  readonly acked?: ReadonlyArray<TriggerOutboxAck>;
  readonly dispositions?: ReadonlyArray<TriggerDisposition>;
  readonly retryLater?: ReadonlyArray<TriggerRetryLater>;
  readonly leases?: ReadonlyArray<TriggerLease>;
  readonly revoked?: ReadonlyArray<TriggerRevocation>;
  readonly rejected?: ReadonlyArray<TriggerRejection>;
  readonly snapshotPages?: ReadonlyArray<TriggerSnapshotPageAck>;
  readonly snapshotRequested?: boolean;
}
/** Where an assignment runs (plan 9.1). CLIENT: devices and Device Groups, minus excluded devices. Entries are unique; Control refuses repeats. */
export interface TriggerTarget {
  readonly executor: TriggerExecutor;
  readonly devices?: ReadonlyArray<string>;
  readonly deviceGroups?: ReadonlyArray<string>;
  readonly excludeDevices?: ReadonlyArray<string>;
  readonly requiredDeviceGroupSets?: ReadonlyArray<ReadonlyArray<string>>;
}
export type TriggerTerminalRejectionPolicy = "HALT" | "SKIP_AND_RECORD";
export type TriggerTimestamp = string;
/** A routed event as one reader may see it (plan 12.2 rule 5): the envelope always; data and subject only when the reader's clearance covers the event's label. */
export interface TriggerViewEvent {
  readonly specversion: "1.0";
  readonly id: string;
  readonly source: string;
  readonly type: string;
  readonly subject?: string;
  readonly time?: string;
  readonly data?: Record<string, unknown>;
  readonly tgclassification: TriggerClassification;
  readonly tgredacted: boolean;
}
export type UnixMs = number;
export type ValueSource = "ENVIRONMENT" | "DATABASE" | "DEFAULT";
export type ValueType = "STRING" | "INT" | "LONG" | "NUMBER" | "BOOLEAN" | "DATE" | "DATE_TIME" | "DURATION" | "ENUM" | "URI" | "OBJECT" | "ARRAY" | "BINARY";
export type VariableName = string;
/** Profile declaration for WorkflowAgentBinding; eligibility and configuration confer no runtime authority. */
export interface WorkflowAgentBinding {
  readonly agentId: string;
  readonly agentGroupId: string;
  readonly entryEligible: boolean;
  readonly delegationAllowed: boolean;
}
/** Profile declaration for WorkflowAgentDefinition; eligibility and configuration confer no runtime authority. */
export interface WorkflowAgentDefinition {
  readonly agentId: string;
  readonly modelGroupId: string;
  readonly systemPrompt: string;
  readonly contextSources: ReadonlyArray<WorkflowContextSource>;
  readonly outputSchema: Record<string, unknown>;
}
export type WorkflowAgentResultMode = "CONTEXT" | "MODEL";
/** Ordered configured agent stage; identifiers and modes are data, never executable expressions. */
export interface WorkflowAgentStage {
  readonly agentId: string;
  readonly resultMode: WorkflowAgentResultMode;
}
/** WorkflowBundleBuild portable metadata. */
export interface WorkflowBundleBuild {
  readonly version: string;
  readonly sourceCommit: string;
  readonly build: string;
}
/** Logical trigger mappings restored to destination identities. */
export interface WorkflowBundleConnection {
  readonly id: string;
  readonly assignment: string;
  readonly subscription: string;
  readonly assignmentSpec: TriggerAssignmentSpec;
  readonly subscriptionSpec: TriggerSubscriptionSpec;
}
/** WorkflowBundleManifest portable metadata. */
export interface WorkflowBundleManifest {
  readonly format: "olo-workflow";
  readonly version: 2;
  readonly workflowId: string;
  readonly sha256: string;
  readonly referencesSha256: string;
  readonly build?: WorkflowBundleBuild;
  readonly connections: ReadonlyArray<WorkflowBundleConnection>;
  readonly packages: ReadonlyArray<WorkflowBundlePackage>;
}
/** WorkflowBundlePackage portable metadata. */
export interface WorkflowBundlePackage {
  readonly packageId: string;
  readonly version: string;
  readonly packageDigest: string;
  readonly sha256: string;
  readonly bytes: number;
  readonly path: string;
}
/** Profile declaration for WorkflowConfiguration; eligibility and configuration confer no runtime authority. */
export interface WorkflowConfiguration {
  readonly workflowGroups: ReadonlyArray<WorkflowGroupDefinition>;
  readonly modelGroups: ReadonlyArray<WorkflowModelGroupDefinition>;
  readonly agentDefinitions: ReadonlyArray<WorkflowAgentDefinition>;
  readonly workflows: ReadonlyArray<WorkflowDefinition>;
  readonly dispatchBindings: ReadonlyArray<WorkflowDispatchBinding>;
  readonly modelDeployments: ReadonlyArray<WorkflowModelDeployment>;
}
/** Bounded finish_context model proposal; never execution authority. */
export interface WorkflowContextDecision {
  readonly kind: "finish_context";
}
/** Bounded delegate model proposal; never execution authority. */
export interface WorkflowContextDelegateDecision {
  readonly kind: "delegate";
  readonly agentId: string;
  readonly inputFromAgent: string;
}
/** Profile declaration for WorkflowContextSource; eligibility and configuration confer no runtime authority. */
export interface WorkflowContextSource {
  readonly toolId: string;
  readonly arguments: Record<string, unknown>;
  readonly argumentBindings?: Record<string, unknown>;
}
/** Profile declaration for WorkflowDefinition; eligibility and configuration confer no runtime authority. */
export interface WorkflowDefinition {
  readonly id: string;
  readonly versionId: string;
  readonly workflowGroupId: string;
  readonly modelGroupId: string;
  readonly systemPrompt: string;
  readonly contextSources: ReadonlyArray<WorkflowContextSource>;
  readonly parameterSchema: Record<string, unknown>;
  readonly resultSchema: Record<string, unknown>;
  readonly limits: WorkflowExecutionLimits;
  readonly agents: ReadonlyArray<WorkflowAgentBinding>;
  readonly agentStages?: ReadonlyArray<WorkflowAgentStage>;
  readonly deployment?: WorkflowStackDeployment;
  readonly manualRunMode?: WorkflowRemediationMode;
  readonly graph: WorkflowGraphSelection;
}
/** Bounded delegate model proposal; never execution authority. */
export interface WorkflowDelegateDecision {
  readonly kind: "delegate";
  readonly agentId: string;
  readonly input: string;
}
/** Profile declaration for WorkflowDispatchBinding; eligibility and configuration confer no runtime authority. */
export interface WorkflowDispatchBinding {
  readonly id: string;
  readonly subscriptionUid: string;
  readonly sourceAssignmentUid: string;
  readonly workflowId: string;
  readonly workflowVersionId: string;
  readonly serviceAgentId: string;
  readonly serviceAgentGroupId: string;
  readonly messagePointer: string;
  readonly remediationMode: WorkflowRemediationMode;
}
export type WorkflowDispatchDisposition = "ADMITTED" | "DUPLICATE" | "REJECTED" | "FILTERED";
/** Durable admission evidence bound to this subscription UID and delivered cursor. ADMITTED requires runId; DUPLICATE returns its original durable outcome reference and runId when one exists. Terminal rejection/filtering is recorded, never inferred locally. */
export interface WorkflowDispatchReceipt {
  readonly subscriptionUid: string;
  readonly cursor: string;
  readonly admissionId: string;
  readonly disposition: WorkflowDispatchDisposition;
  readonly runId?: string;
}
/** A delivered subscription cursor for server-side workflow admission. Caller/event fields cannot select tenant, workflow, version, identity or prompts. */
export interface WorkflowDispatchRequest {
  readonly subscriptionUid: string;
  readonly cursor: string;
}
/** Profile declaration for WorkflowExecutionLimits; eligibility and configuration confer no runtime authority. */
export interface WorkflowExecutionLimits {
  readonly maxSteps: number;
  readonly maxHandoffs: number;
  readonly maxDurationSeconds: number;
}
/** Bounded finish model proposal; never execution authority. */
export interface WorkflowFinishDecision {
  readonly kind: "finish";
  readonly result: unknown;
}
/** Control-authorized immutable candidate reference. Contains no arbitrary Python, paths, secrets or live clients. */
export interface WorkflowGraphBuildRequest {
  readonly tenantId: string;
  readonly profileId: string;
  readonly profileDigest: string;
  readonly workflowId: string;
  readonly expectedGeneration: number;
}
/** Compilation receipt; this neither publishes configuration nor grants runtime authority. */
export interface WorkflowGraphBuildResult {
  readonly tenantId: string;
  readonly profileId: string;
  readonly profileDigest: string;
  readonly workflowId: string;
  readonly generation: number;
  readonly specificationDigest: string;
  readonly compilerDigest: string;
  readonly features: ReadonlyArray<string>;
  readonly state: "READY";
}
/** Reviewed immutable graph candidate read by a verified tenant runtime service. Carries configuration only, never execution credentials. */
export interface WorkflowGraphCandidate {
  readonly tenantId: string;
  readonly profileId: string;
  readonly profileDigest: string;
  readonly workflowId: string;
  readonly generation: number;
  readonly graph: WorkflowGraphSelection;
  readonly agentIds: ReadonlyArray<string>;
}
/** Actual JSON compiler features and disposable cache statistics. This is not a readiness or execution grant. */
export interface WorkflowGraphCapabilities {
  readonly entries: number;
  readonly capacity: 128;
  readonly compilerDigest: string;
  readonly features: ReadonlyArray<string>;
}
/** Pinned operator-installed native LangGraph factory. Configuration grants no runtime authority. */
export interface WorkflowGraphSelection {
  readonly packageId: string;
  readonly version: string;
  readonly digest: string;
  readonly entryPoint: string;
  readonly config: Record<string, unknown>;
}
/** Profile declaration for WorkflowGroupDefinition; eligibility and configuration confer no runtime authority. */
export interface WorkflowGroupDefinition {
  readonly id: string;
  readonly displayName: string;
}
/** Boolean branch destinations in the configured graph. */
export interface WorkflowJsonBranchRoutes {
  readonly true: string;
  readonly false: string;
}
/** One edge or explicit all-predecessor join. START and END are reserved boundary names. */
export interface WorkflowJsonEdge {
  readonly from: ReadonlyArray<string>;
  readonly to: string;
}
/** Versioned, bounded JSON topology for the installed generic LangGraph compiler. Structure alone establishes no execution authority. */
export interface WorkflowJsonGraph {
  readonly schemaVersion: 1;
  readonly nodes: ReadonlyArray<WorkflowJsonNode>;
  readonly edges: ReadonlyArray<WorkflowJsonEdge>;
  readonly output: Record<string, unknown>;
  readonly outputSchema: Record<string, unknown>;
}
/** Pure node declaration; per-run capabilities are injected by the runtime, never captured in topology. */
export interface WorkflowJsonNode {
  readonly id: string;
  readonly kind: WorkflowJsonNodeKind;
  readonly input: Record<string, unknown>;
  readonly agentId?: string;
  readonly toolRef?: string;
  readonly resultMode?: WorkflowAgentResultMode;
  readonly routes?: WorkflowJsonBranchRoutes;
}
export type WorkflowJsonNodeKind = "value" | "agent" | "model" | "tool" | "branch";
/** An explicitly assigned model deployment. Only server-owned TLS origin, model name and vault reference are configuration; no provider key reaches a runner. */
export interface WorkflowModelDeployment {
  readonly id: string;
  readonly origin: string;
  readonly modelId: string;
  readonly secretName: string;
  readonly toolGroupId: string;
  readonly deviceGroupId: string;
  readonly generation: WorkflowModelGeneration;
}
/** Explicit bounded inference parameters selected from the pinned model deployment, never from a runner request. */
export interface WorkflowModelGeneration {
  readonly reasoningEffort?: string;
  readonly maxOutputTokens: number;
  readonly temperature: number;
}
/** Ordered model candidates; selection intersects this order with the pinned workflow ceiling. Only provider inference failures permit fallback; effects are never retried. */
export interface WorkflowModelGroupDefinition {
  readonly id: string;
  readonly deploymentIds: ReadonlyArray<string>;
  readonly standby?: boolean;
}
/** Gateway-only resolution of one authorized inference candidate, with current authority checked on every attempt. */
export interface WorkflowModelResolveRequest {
  readonly runId: string;
  readonly stepToken: string;
  readonly candidateIndex: number;
}
/** Private Gateway response; credentials must never be forwarded to runtime workers or logged. */
export interface WorkflowModelResolveResponse {
  readonly origin: string;
  readonly modelId: string;
  readonly credential: string;
  readonly generation: WorkflowModelGeneration;
  readonly deploymentId: string;
  readonly candidateIndex: number;
  readonly candidateCount: number;
  readonly resultSchema: Record<string, unknown>;
}
/** Current tenant-scoped publication blockers, without credentials or remote payloads. Observational only; publication rechecks readiness. */
export interface WorkflowProfileDiagnostics {
  readonly profileId: string;
  readonly profileDigest: string;
  readonly blockers: ReadonlyArray<string>;
}
/** Workflow profile lifecycle metadata; publication requires current authorization, reviewed content and dependency readiness. */
export interface WorkflowProfilePublishRequest {
  readonly profileDigest: string;
  readonly expectedGeneration: number;
}
/** Workflow profile lifecycle metadata; publication requires current authorization, reviewed content and dependency readiness. */
export interface WorkflowProfileReviewRequest {
  readonly profileDigest: string;
}
export type WorkflowProfileState = "DRAFT" | "REVIEWED" | "PUBLISHED";
/** Workflow profile lifecycle metadata; publication requires current authorization, reviewed content and dependency readiness. */
export interface WorkflowProfileStatus {
  readonly profileId: string;
  readonly profileDigest: string;
  readonly state: WorkflowProfileState;
  readonly generation: number;
  readonly dependenciesReady: boolean;
  readonly reviewedBy?: string;
}
export type WorkflowProgressKind = "NODE_COMPLETED" | "AGENT_STARTED" | "AGENT_COMPLETED" | "MODEL_STARTED" | "MODEL_COMPLETED" | "TOOL_STARTED" | "TOOL_COMPLETED" | "TOOL_FAILED";
export type WorkflowProgressSource = "CONTROL" | "RUNTIME";
export type WorkflowRemediationMode = "PREPARE" | "APPLY";
/** Backend-recorded structural progress. Runtime reports do not attest tool effects or finality. */
export interface WorkflowRunProgressEvent {
  readonly sequence: number;
  readonly occurredAt: string;
  readonly source: WorkflowProgressSource;
  readonly kind: string;
  readonly nodeId?: string;
  readonly subjectId?: string;
  readonly toolRef?: string;
}
/** Ordered durable progress for one tenant/run; cursor advances only through returned events. */
export interface WorkflowRunProgressPage {
  readonly items: ReadonlyArray<WorkflowRunProgressEvent>;
  readonly nextCursor: number;
}
/** Lease-authenticated structural runtime observation. No input, output, provider text or credential is retained in progress evidence. */
export interface WorkflowRunProgressRequest {
  readonly leaseId: string;
  readonly leaseToken: string;
  readonly eventId: string;
  readonly kind: WorkflowProgressKind;
  readonly nodeId?: string;
  readonly subjectId?: string;
  readonly toolRef?: string;
}
/** Durable acceptance receipt; it is not evidence of execution success. */
export interface WorkflowRunStartReceipt {
  readonly runId: string;
  readonly profileId: string;
  readonly profileDigest: string;
  readonly workflowId: string;
  readonly state: "QUEUED";
}
/** Explicit text input for one published bot. Backend derives service group and mode from a matching published dispatch route, otherwise manualRunMode or PREPARE. Caller-selected modes are refused; current authority and idempotency remain required. */
export interface WorkflowRunStartRequest {
  readonly profileDigest: string;
  readonly expectedGeneration: number;
  readonly entryAgentId: string;
  readonly message: string;
  readonly dispatchBindingId?: string;
}
/** Complete workflow-scoped local deployment declaration. Operator images and custody remain explicitly trusted; this grants no model or tool authority. */
export interface WorkflowStackDeployment {
  readonly enabled: boolean;
  readonly runtime: WorkflowStackRuntime;
  readonly platform: WorkflowStackPlatform;
  readonly model: WorkflowStackModelEngine;
  readonly source: WorkflowStackTriggerSource;
  readonly fileAgent?: WorkflowStackFolderAgent;
  readonly monitoring: WorkflowStackMonitoring;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackFolderAgent {
  readonly agentId: string;
  readonly inbox: string;
  readonly processed: string;
  readonly output: string;
  readonly archive: boolean;
  readonly projection: string;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackModelEngine {
  readonly deploymentId: string;
  readonly engine: "LLAMA_CPP";
  readonly image: string;
  readonly modelFile: string;
  readonly contextSize: number;
  readonly threads: number;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackMonitoring {
  readonly enabled: boolean;
  readonly mode: string;
  readonly grafanaUser: string;
  readonly grafanaSecret: string;
  readonly grafanaPort: number;
  readonly prometheusPort: number;
  readonly collectorConfig: Record<string, unknown>;
  readonly spanSampleRatio: number;
  readonly images: WorkflowStackMonitoringImages;
}
/** Explicit workflow monitoring service images; credentials remain external custody references. */
export interface WorkflowStackMonitoringImages {
  readonly collector: string;
  readonly prometheus: string;
  readonly grafana: string;
  readonly tempo: string;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackPlatform {
  readonly quickstartImage: string;
  readonly deviceImage: string;
  readonly httpPort: number;
  readonly tlsPort: number;
  readonly registryPort: number;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackRuntime {
  readonly engine: "LANGGRAPH";
  readonly image: string;
}
/** Workflow-scoped operator deployment data; structural configuration confers no runtime authority. */
export interface WorkflowStackTriggerSource {
  readonly subscription: string;
  readonly assignment: string;
  readonly packageId: string;
  readonly version: string;
  readonly triggerId: string;
  readonly deviceGroupId: string;
  readonly config: Record<string, unknown>;
  readonly eventFilter: string;
  readonly packageDigest?: string;
}
/** Bounded tool model proposal; never execution authority. */
export interface WorkflowToolDecision {
  readonly kind: "tool";
  readonly toolId: string;
  readonly arguments: Record<string, unknown>;
}
/** Control-owned manual-run user and admitted resource ceiling, including a universal human/secret scope when admitted under live tenant Super Admin membership. Current grants or Super Admin membership and identity must still be checked. Never accepted from an external caller. */
export interface WorkflowUserAuthority {
  readonly userId: string;
  readonly principalId: string;
  readonly identityDigest: string;
  readonly humanScopes: ReadonlyArray<V1.EnterpriseScope>;
  readonly secretScopes: ReadonlyArray<V1.EnterpriseScope>;
  readonly agentScopes: ReadonlyArray<V1.EnterpriseScope>;
  readonly agentSecretScopes: ReadonlyArray<V1.EnterpriseScope>;
  readonly requiredScopes: ReadonlyArray<V1.EnterpriseScope>;
}
/** Authenticated worker capabilities. Control only leases runs pinned to this compiler and an installed graph digest; this grants no model or tool authority. */
export interface WorkflowWorkerCapabilities {
  readonly compilerDigest: string;
  readonly graphDigests: ReadonlyArray<string>;
  readonly instanceId: string;
}
