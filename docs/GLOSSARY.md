# Glossary

Users join Teams; Agents join Agent Groups; Tools belong to Tool Groups; Devices
join Device Groups. Membership organizes entities but does not grant execution.
A complete grant, execution binding and current authorization are required.


| Term | Meaning |
|---|---|
| User / Team | Human identity and its permission groups |
| Agent / Agent Group | Automation identity and its group capability/service scope |
| [Bot](help/run-bots.md) | A saved workflow that coordinates its configured agents, models and tools. Importing a bot supplies neither credentials nor permission to run it. |
| Device / Device Group | Registered executor and its execution scope groups |
| Tool | AI-callable capability backed by MCP, API, local code, or another controlled runtime |
| [Tool Group](security/enterprise-access-control.md) | A collection of tools that a grant can cover. Adding a tool to the group does not grant permission to run it. |
| Package | Versioned portable definition of tools, artifacts, permissions, AI metadata, credentials requirements and compatibility |
| Gateway | Fast runtime/data-plane authorization and routing component |
| Control Plane | Organization administration, policy, deployment, vault binding and fleet management |
| Endpoint Client | Native service on Windows/Linux/macOS that installs and runs managed local tools |
| Marketplace | Community package registry and publishing platform |
| Resource | Real target of an action: file, repo, table, service, namespace, account, etc. |
| Resource Extractor | Converts tool arguments into normalized resource context |
| MCP proxy | Governance of an existing MCP server through a generated, tenant-owned `MCP_PROXY` package ([Governing existing MCP servers](gateway/mcp-proxy.md)) |
| MCP server registration | A tenant's record of one upstream MCP server: URL, execution binding (its pool), vault secret and strict mode |
| Snapshot | An immutable scan result of an MCP server, with a definition digest per tool |
| Approval sequence | The per-registration counter of MCP tool approvals; package version `1.0.<sequence>` |
| Scan permit | A Control-signed, single-use admission for one MCP scan with a signed execution deadline |
| Quarantine | Disabling the tools of an MCP server that changed after approval, until it is re-approved |
| Permit | Short-lived signed authorization for one protected execution |
| Desired State | What the Control Plane wants installed/configured on a client |
| Reported State | What the client reports is actually installed and healthy |
| Files area | The one confined folder a device offers package tools that declare `@DeviceFileAccess`  |
| HotFolder | The `examples.hotfolder` package: file tools on a device's files area |
| Vault | Credential provider |
| ALLOW | Execute |
| ASK | Require approval |
| BLOCK | Deny |
