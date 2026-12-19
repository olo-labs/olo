# Quickstart deployment and recovery

Quickstart runs Control, Gateway, the console and a real native executor in one non-HA local evaluation image. SQLite is the default; external PostgreSQL uses separate initialization, runtime and protected platform principals. All execution requires current Control. There is no local policy ALLOW or Redis authorization fallback. See [multitenant deployment and qualification](multitenant.md) for UUID initialization, shared subdomains and release gates.

The Control base build patches APT and libapt-pkg to at least Ubuntu Noble
2.8.4ubuntu0.1 before composing Quickstart. The device image has an independent
Ubuntu base and applies the same fix separately. Initial APT operations
disable download retries while installing the fix for
[CVE-2026-109518](https://ubuntu.com/security/CVE-2026-109518).
Archive and security package indexes use the HTTPS Ubuntu Azure mirror;
Ubuntu Ports retains its HTTPS endpoint. Repository signing keys and configured
release suites are unchanged. Refreshes fail on any index-fetch error; stale
indexes cannot satisfy the patched-package check. Image builds reject an older package candidate; the HIGH/CRITICAL vulnerability
scan remains required before release. Rebuild matching images for patched packages.
Runtime verification waits for each Tool Host's first durable check-in within
the existing readiness budget; enrollment/profile readiness alone is insufficient.

Breaking builds require a fresh empty data directory or PostgreSQL database.
Older stores and formats are rejected; there is no migration or conversion path.
Current-format restart and recovery remain supported.

The opt-in `TOOLGATE_QUICKSTART_EXTERNAL_TOOL_HOST=true` mode exports a public-only
`tool-host-bootstrap` subdirectory and stops launching the embedded local native
Tool Host. It requires immutable `TOOLGATE_TOOL_HOST_PYTHON_IMAGE`,
`TOOLGATE_TOOL_HOST_JVM_IMAGE` and `TOOLGATE_TOOL_HOST_BROKER_IMAGE` references;
missing pins and malformed mode values refuse startup. The separate remote host
and ordinary default composition remain unchanged. `TOOLGATE_TOOL_HOST_POOL_ID`
defaults to `default-devices`; `TOOLGATE_TOOL_HOST_IO_DEVICE` optionally supplies a
reviewed backing-device override. The public export contains only a runtime
config, serialized permit public keys and CA certificates, with container-local
paths. It does not export signing, device or CA private keys, credentials or
current identity journals.

The [JVM Compose overlay](../../deploy/compose/QuickStart/compose.jvm.yaml) is a
qualification candidate requiring compatible released Quickstart/runtime images
and explicit independent Control recovery pins. It mounts only that public
subpath and a separate private Tool Host state volume. Sharing Quickstart's
network namespace retains its exact published loopback TLS origin and existing
bounded TLS bridge; isolated workers and brokers retain their separate private
network namespaces. The outer runtime container requires elevated host access;
see the [rootless runtime contract](../operations/rootless-tool-host.md) for
controllers, namespace permissions and trust limits. Structural Compose validation
does not qualify this deployment. Marketplace Demo 3 remains unavailable pending
[release and end-to-end acceptance](../plans/marketplace-demo3-java.md).

For Marketplace integration, approve the separate host using the user code and
public key fingerprint from
`docker compose exec --user 1000:1000 tool-host python3 /usr/local/lib/toolgate/enrollment-status.py`.
Compare both with Control's current enrollment review before deciding approval;
an active device record, deployment or administrator role does not prove runtime
authority or qualification. Marketplace startup must read this host's evidence,
instead of the former embedded host's private directory. It must import newly
versioned, image-pinned packages from the release inventory and require Control
`operationOutcome.state=SUCCEEDED` with `finalized=true` through Gateway/MCP.
Unknown outcomes are retained and cannot trigger an automatic replay or data reset.
The restart gate checks that an ordinary user's revoked HUMAN grant still
denies discovery, invocation and saved-result retrieval after a fresh login.
It separately checks the live Super Admin's tenant-wide human entitlement;
the installation owner is not the revoked-user test identity.
The gate removes reviewer accounts from the Super Admin team before its first
runtime catalog assertion, preserving the owner's membership. Both SQLite and
PostgreSQL therefore exercise an ordinary user's missing-grant denial without
depending on when newly deployed tools become visible.

Build and verify with `python tools/quickstart/check.py --build`. Use `--image IMAGE`, `--postgresql`, `--no-browser` or `--client-assets VERIFIED_DIRECTORY` as needed. The isolated gate records installation, real native CSR/mTLS, verified disabled-user intake, independently reviewed grants, HUMAN/SERVICE/ASK effects, exact retry, revocation, reviewed import/shadow, restart and browser accessibility. Small-fixture latency is measured in `build/quickstart/smoke.json`; it is not an enterprise throughput promise.

Run the image with a persistent `/data` volume, read-only root, dropped capabilities, no-new-privileges, a restricted `/tmp` and loopback ports 8080/8443. The verified gate uses 2 CPUs and 1536 MiB. [Compose helpers](../../deploy/compose/QuickStart/README.md) retain the volume through update/undeploy. For this repository's persistent debug environment, run `debug/profiled/start.bat`; it validates the candidate before replacing the debug container.

First boot installs protected default groups, separate local admin/reviewer-1/reviewer-2 identities and zero runtime rights. Tools and the local Agent begin disabled. Retrieve each bootstrap password privately from `/data/credentials.json` or its `/data/bootstrap-password*` file. No account must change its password at first login; any account may change it later at login, except accounts shown on the login page. Password-free local mode changes login only. The new native Device appears pending: review its code/key, approve its connection, then independently review group grants and definitions. Device approval creates no Agent credential. Keep Agent configuration outside the diagnostic mimic script, which only calls and logs bounded output.

The first setup user (`admin`) cannot be deleted or disabled, even after another
Super Admin is assigned. Its initial email is `admin@admin.com`; set
`TOOLGATE_ADMIN_EMAIL` on the container before first boot to override it. Restarts
never apply this variable again or change an existing email. Edit
the user's email in the console afterward; its stable `admin` login is unchanged.
Super Admin authority comes from an enabled Management Role with `SUPER_ADMIN`
classification on an enabled Team. Any enabled member receives the same management
privileges; other roles retain their editable rules and runtime grants.

For human access, enable the verified User and supply a complete Team/Human Role grant for Tool Group, action, bound Device Group, resources and conditions. SERVICE additionally needs explicit workload binding, Agent Group capability and SERVICE grant. Delegated execution additionally requires a verified human session and matching Team/Agent Group delegation. Management Roles do not create runtime rights.

Optional native downloads require a verified asset manifest included at image build. Unsigned Windows installers are refused. Keep private configuration and data outside Git; do not mount host home directories, Docker sockets or arbitrary host shells into this evaluation image.

Use the stopped supervisor's offline backup command under the exclusive volume lock. Restore requires an independent empty destination, exact manifest with complete current key inventory, two external reviewer signatures, separately pinned trust, live revision/epoch/sequence/session/credential floors and post-backup retirement evidence. It quarantines old authority, retires identity signers and leaves the UUID SUSPENDED while retaining spent nonces/audit/history. Re-establish reviewed management recovery, fresh identity custody and intended runtime grants before reopening traffic. See [tenant recovery](../control-plane/tenant-recovery.md) for both storage modes and partial-restore fencing. Copying an old database over live state is not a supported rollback.

Packages and releases come back exactly. A backup holds every uploaded package with its bytes, the Tool Host deployments and their documents, each deployment profile's recorded status and the fleet releases, and restore keeps them unchanged. Queued work expires. Dispatched or executing work becomes `OUTCOME_UNKNOWN` and requires reconciliation before retry; finished calls retain their durable results. After reviewed activation, Control applies its deployment profile through the same provisioning service: the recorded packages are already installed, so it imports, redeploys, substitutes and grants nothing, and a profile package that is not available stays visibly pending or failed. Client-tool images live in your registry; keep them there, or in a verified mirror, with the backup.

## Initialize file, trust volume and generated credentials

Tenant identity is an immutable installation UUID; the alias is only a lookup label.
Reusable initialize files should omit `tenantId` and set `tenantName` for display
(non-blank, at most 256 UTF-16 code units). `TOOLGATE_TENANT_NAME` overrides the file
on first installation, with `Quickstart` as the default. The name is persisted and
used for Control's organization metadata and console display alongside the UUID.
Changing these inputs later does not rename an initialized tenant or replace its ID.

Set `TOOLGATE_INITIALIZE_FILE` to a configuration snapshot (the `snapshot` of an export, or the whole import envelope) to apply it once on a fresh `/data` volume. Its records are merged into the installation snapshot; the `admin`, `reviewer-1` and `reviewer-2` users, the installation team and the Super Admin role always stay as installed. Team members from the file are added to existing members, and each `requiredIdentities` id that does not exist becomes a disabled placeholder user added to its teams. The file's `settings` reach Control as `TOOLGATE_GATEWAY_NAME`, `TOOLGATE_SETTINGS_AUTO_APPROVE_DEVICES`, `TOOLGATE_SETTINGS_AUTO_APPROVE_DURATION_DAYS`, `TOOLGATE_SETTINGS_AUTO_APPROVE_OWNER` and `TOOLGATE_CONFIG_REQUIRED_REVIEWS`; a non-empty container variable of the same name wins.

Every enabled user in the file can sign in locally with a random password. Every workload binding in the file gets a random static token; its hash goes into the binding and into the Gateway credentials, and the binding's calls use the first execution binding its agent groups' CAPABILITY grants cover. Everything generated is written once to `/data/credentials.json` (mode 0600, never logged): `users` (with admin and reviewers), `agents` (`agentId`, `workloadBindingId`, `token`, `userId`) and `claimToken`. Users marked `showOnLogin` are listed, with their passwords, by the unauthenticated `GET /api/quickstart/v1/login-hints`, together with `refreshAt` from `TOOLGATE_DEMO_REFRESH_AT`. When `TOOLGATE_LOGIN_HINT_AGENT` names an agent in the file, each listed account also carries that agent's token as `agentToken`, so a shared demo shows the token visitors connect their agents with; reauthorizing that agent's workload updates the listed token, and no other reauthorized token is stored.

A `visitorPool` creates `TOOLGATE_DEMO_ACCOUNT_POOL` (default 50) disabled accounts `<prefix>001` …, each in the pool's team with claims assigned round-robin, an agent in its agent group, a disabled DELEGATED workload binding and an identity binding. Control holds at most `TOOLGATE_CONTROL_MAX_RECORDS` (512) records: the installation's records, the Tool Host, the file's `reservedRecords` and five records per pool account must fit, otherwise Quickstart refuses to start and names the largest pool that fits. `POST /api/quickstart/v1/demo-accounts/claim` with `Authorization: Bearer <claimToken>` and `{"requester":"<id>"}` returns `username`, `password`, `agentToken`, `consoleUrl` (`TOOLGATE_PUBLIC_CONSOLE_URL`), `gatewayUrl` (`TOOLGATE_PUBLIC_MCP_URL`, default the device Gateway origin plus `/mcp`) and `expiresAt`. A repeat claim by the same requester returns the same account with new credentials and revokes the previous ones; an account is never handed to another requester while this `/data` volume lives; an empty pool answers 409 `POOL_EMPTY`. A Super Admin can issue a fresh token for any workload binding with `POST /api/quickstart/v1/workloads/{id}/reauthorize`; it is shown once.

New agent tokens take effect without a restart: the supervisor rewrites the Gateway credential file atomically, sends the Gateway SIGHUP and waits until the Gateway management endpoint `GET /v1/credentials` reports the digest of that file. The Gateway validates a new file completely and keeps its current set on any error.

Mount an optional second volume at `/trust` to keep `device-ca.crt`, `device-ca.key`, `server.crt`, `server.key` and the TLS trust store across a reset of `/data`: enrolled clients keep trusting the server, while everything else, including the login signing key, is regenerated, so every earlier session and token is rejected. Public copies of the certificates stay at `/data/keys/`. The offline backup covers `/data` only; back up `/trust` separately. Do not add `/trust` to an existing installation whose keys live in `/data/keys`: a new CA would be created.
