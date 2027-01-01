<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
<!-- GENERATED FILE: python tools/workflows/bot_permissions.py -->
# Bot users, permissions and required resources

This guide covers all checked-in bot configurations. IDs and dependencies below come
from their source JSON, not a running installation. It does not grant access or prove
runtime readiness. Follow each bot README for its exact input and file commands.

## Who needs which authority

| Identity | Required access |
|---|---|
| Installation operator | A live Super Admin for bot staging/review/preparation/publication and installation custody; administer owned devices, packages, model endpoints and scoped grants independently |
| Manual/API caller | Existing enabled OLO user; username/password login for the selected tenant; membership in an enabled Team with explicit HUMAN grants, directly or through a HUMAN runtime role. A BASIC portal role is sufficient for the external APIs |
| Caller reading their run | `workflow.progress.read` and/or `workflow.result.read` on that workflow, with current required resource access. Ordinary private run reads are owner-scoped; current tenant Super Admins can inspect all tenant runs |
| Caller registering live events/callbacks | `workflow.subscribe` plus the selected progress/result read permissions, current at registration and each delivery |
| Trigger-status observer | `trigger.read` on `trigger-assignment:<actual-assignment-UID>`, scoped to its target Device Groups; add `trigger.subscribe` for status events/streams/callbacks. No workflow execution is granted by observation |
| Runtime agents | Enabled agent/group membership, ACTOR_SERVICE roles and current SERVICE/CAPABILITY/SECRET grants, workload credentials and execution bindings. Human login tokens never replace these |

Control derives tenant-wide human runtime authority from live Super Admin membership.
Other users require explicit runtime grants; device approval never supplies them. Imports preserve human
accounts and do not automatically put a person into a runtime role. Choose the actual
OLO users who should run each bot; the source `admin` identity reference is not a
requirement to share an administrator account.

## Human grant recipe for every bot

Use enabled HUMAN grants sourced from the user's enabled Team or its HUMAN role.
For the exact IDs in each section, grant these CUSTOM/EXACT resource/action pairs:

| Action | Resource locator |
|---|---|
| `workflow.execute` | `workflow:<workflow ID>` |
| `agent.execute` | `agent:<agent ID>` for every bound agent, including later handoff agents |
| `model.infer` | `model-group:<model group ID>` for the workflow ceiling and every bound agent model group |
| `workflow.progress.read`, `workflow.result.read`, `workflow.subscribe` | `workflow:<workflow ID>` as needed for observing that caller's runs |

Also cover the complete SERVICE/CAPABILITY scopes of all bound agents: tool groups,
device groups, actions and resource match rules. This includes `workflow-group:...`
and model resources present in their service grant. Cover any agent SECRET scopes
with corresponding human SECRET grants. The grant IDs listed below identify those
source scopes; they are not credentials or permissions to attach an ACTOR_SERVICE
role to a human Team.

For these file examples the tool action is **`invoke`**, scoped to the listed
`tool://...` resources and Tool/Device Groups. Do not substitute invented `read` or
`write` action strings. V1 human admission scopes need conditions that can be checked
at admission: no online/high-risk/network/posture/amount/quota evidence conditions.
Keep resource scopes narrow; service grants, bindings, device checks and policies still
enforce their own current execution conditions. Copying a service scope containing
`requireOnline: true` unchanged into a human admission grant is not sufficient.

Native/JSON graphs can select tools dynamically, so V1 checks the complete declared
agent capability ceiling, including capabilities not exercised by a particular input.
A single human scope must cover each required declared scope; do not assume separate
partial grants are automatically combined into a larger cross-product permission.

## All supplied bots

| Configuration | Profile / workflow ID | Entry agents | Device/tool work |
|---|---|---|---|
| [community-acceptance-checklist](configurations/community-acceptance-checklist/README.md) | `community-acceptance-checklist` / `community-acceptance-checklist` | `community-acceptance-checklist-agent` | Text/models only |
| [community-before-after-notes](configurations/community-before-after-notes/README.md) | `community-before-after-notes` / `community-before-after-notes` | `community-before-after-notes-agent` | Text/models only |
| [community-changelog-draft](configurations/community-changelog-draft/README.md) | `community-changelog-draft` / `community-changelog-draft` | `community-changelog-draft-agent` | Text/models only |
| [community-checklist-comparison](configurations/community-checklist-comparison/README.md) | `community-checklist-comparison` / `community-checklist-comparison` | `community-checklist-comparison-agent` | Text/models only |
| [community-completion-note](configurations/community-completion-note/README.md) | `community-completion-note` / `community-completion-note` | `community-completion-note-agent` | Text/models only |
| [community-content-outline](configurations/community-content-outline/README.md) | `community-content-outline` / `community-content-outline` | `community-content-outline-agent` | Text/models only |
| [community-contributor-handoff](configurations/community-contributor-handoff/README.md) | `community-contributor-handoff` / `community-contributor-handoff` | `community-contributor-handoff-agent` | Text/models only |
| [community-csv-quality-notes](configurations/community-csv-quality-notes/README.md) | `community-csv-quality-notes` / `community-csv-quality-notes` | `community-csv-quality-notes-agent` | Text/models only |
| [community-customer-question-summary](configurations/community-customer-question-summary/README.md) | `community-customer-question-summary` / `community-customer-question-summary` | `community-customer-question-summary-agent` | Text/models only |
| [community-data-dictionary](configurations/community-data-dictionary/README.md) | `community-data-dictionary` / `community-data-dictionary` | `community-data-dictionary-agent` | Text/models only |
| [community-decision-notes](configurations/community-decision-notes/README.md) | `community-decision-notes` / `community-decision-notes` | `community-decision-notes-agent` | Text/models only |
| [community-demo-observations](configurations/community-demo-observations/README.md) | `community-demo-observations` / `community-demo-observations` | `community-demo-observations-agent` | Text/models only |
| [community-demo-script](configurations/community-demo-script/README.md) | `community-demo-script` / `community-demo-script` | `community-demo-script-agent` | Text/models only |
| [community-documentation-review](configurations/community-documentation-review/README.md) | `community-documentation-review` / `community-documentation-review` | `community-documentation-review-agent` | Text/models only |
| [community-event-brief](configurations/community-event-brief/README.md) | `community-event-brief` / `community-event-brief` | `community-event-brief-agent` | Text/models only |
| [community-exercise-hints](configurations/community-exercise-hints/README.md) | `community-exercise-hints` / `community-exercise-hints` | `community-exercise-hints-agent` | Text/models only |
| [community-faq-draft](configurations/community-faq-draft/README.md) | `community-faq-draft` / `community-faq-draft` | `community-faq-draft-agent` | Text/models only |
| [community-feature-brief](configurations/community-feature-brief/README.md) | `community-feature-brief` / `community-feature-brief` | `community-feature-brief-agent` | Text/models only |
| [community-feedback-themes](configurations/community-feedback-themes/README.md) | `community-feedback-themes` / `community-feedback-themes` | `community-feedback-themes-agent` | Text/models only |
| [community-glossary-draft](configurations/community-glossary-draft/README.md) | `community-glossary-draft` / `community-glossary-draft` | `community-glossary-draft-agent` | Text/models only |
| [community-handoff-checklist](configurations/community-handoff-checklist/README.md) | `community-handoff-checklist` / `community-handoff-checklist` | `community-handoff-checklist-agent` | Text/models only |
| [community-incident-timeline](configurations/community-incident-timeline/README.md) | `community-incident-timeline` / `community-incident-timeline` | `community-incident-timeline-agent` | Text/models only |
| [community-issue-summary](configurations/community-issue-summary/README.md) | `community-issue-summary` / `community-issue-summary` | `community-issue-summary-agent` | Text/models only |
| [community-learning-plan](configurations/community-learning-plan/README.md) | `community-learning-plan` / `community-learning-plan` | `community-learning-plan-agent` | Text/models only |
| [community-log-brief](configurations/community-log-brief/README.md) | `community-log-brief` / `community-log-brief` | `community-log-brief-agent` | Text/models only |
| [community-meeting-actions](configurations/community-meeting-actions/README.md) | `community-meeting-actions` / `community-meeting-actions` | `community-meeting-actions-agent` | Text/models only |
| [community-plain-language](configurations/community-plain-language/README.md) | `community-plain-language` / `community-plain-language` | `community-plain-language-agent` | Text/models only |
| [community-project-update](configurations/community-project-update/README.md) | `community-project-update` / `community-project-update` | `community-project-update-agent` | Text/models only |
| [community-question-routing](configurations/community-question-routing/README.md) | `community-question-routing` / `community-question-routing` | `community-question-routing-agent` | Text/models only |
| [community-reading-guide](configurations/community-reading-guide/README.md) | `community-reading-guide` / `community-reading-guide` | `community-reading-guide-agent` | Text/models only |
| [community-readme-outline](configurations/community-readme-outline/README.md) | `community-readme-outline` / `community-readme-outline` | `community-readme-outline-agent` | Text/models only |
| [community-release-announcement](configurations/community-release-announcement/README.md) | `community-release-announcement` / `community-release-announcement` | `community-release-announcement-agent` | Text/models only |
| [community-reply-outline](configurations/community-reply-outline/README.md) | `community-reply-outline` / `community-reply-outline` | `community-reply-outline-agent` | Text/models only |
| [community-repro-checklist](configurations/community-repro-checklist/README.md) | `community-repro-checklist` / `community-repro-checklist` | `community-repro-checklist-agent` | Text/models only |
| [community-retrospective](configurations/community-retrospective/README.md) | `community-retrospective` / `community-retrospective` | `community-retrospective-agent` | Text/models only |
| [community-review-brief](configurations/community-review-brief/README.md) | `community-review-brief` / `community-review-brief` | `community-review-brief-agent` | Text/models only |
| [community-runbook-outline](configurations/community-runbook-outline/README.md) | `community-runbook-outline` / `community-runbook-outline` | `community-runbook-outline-agent` | Text/models only |
| [community-sample-data-inventory](configurations/community-sample-data-inventory/README.md) | `community-sample-data-inventory` / `community-sample-data-inventory` | `community-sample-data-inventory-agent` | Text/models only |
| [community-scope-trimmer](configurations/community-scope-trimmer/README.md) | `community-scope-trimmer` / `community-scope-trimmer` | `community-scope-trimmer-agent` | Text/models only |
| [community-standup-notes](configurations/community-standup-notes/README.md) | `community-standup-notes` / `community-standup-notes` | `community-standup-notes-agent` | Text/models only |
| [community-status-message](configurations/community-status-message/README.md) | `community-status-message` / `community-status-message` | `community-status-message-agent` | Text/models only |
| [community-study-cards](configurations/community-study-cards/README.md) | `community-study-cards` / `community-study-cards` | `community-study-cards-agent` | Text/models only |
| [community-test-scenarios](configurations/community-test-scenarios/README.md) | `community-test-scenarios` / `community-test-scenarios` | `community-test-scenarios-agent` | Text/models only |
| [community-tutorial-outline](configurations/community-tutorial-outline/README.md) | `community-tutorial-outline` / `community-tutorial-outline` | `community-tutorial-outline-agent` | Text/models only |
| [community-volunteer-tasks](configurations/community-volunteer-tasks/README.md) | `community-volunteer-tasks` / `community-volunteer-tasks` | `community-volunteer-tasks-agent` | Text/models only |
| [community-weekly-highlights](configurations/community-weekly-highlights/README.md) | `community-weekly-highlights` / `community-weekly-highlights` | `community-weekly-highlights-agent` | Text/models only |
| [community-welcome-draft](configurations/community-welcome-draft/README.md) | `community-welcome-draft` / `community-welcome-draft` | `community-welcome-draft-agent` | Text/models only |
| [community-workshop-agenda](configurations/community-workshop-agenda/README.md) | `community-workshop-agenda` / `community-workshop-agenda` | `community-workshop-agenda-agent` | Text/models only |
| [community-workshop-feedback](configurations/community-workshop-feedback/README.md) | `community-workshop-feedback` / `community-workshop-feedback` | `community-workshop-feedback-agent` | Text/models only |
| [device-file-processing](configurations/device-file-processing/README.md) | `device-file-processing` / `device-file-processing` | `device-file-processing-langchain-linux-agent` | File tools and watcher |
| [governed-file-processing](configurations/governed-file-processing/README.md) | `governed-file-processing` / `governed-file-processing` | `governed-file-processing-langchain-linux-agent` | File tools and watcher |
| [hotswap-demo-a](configurations/hotswap-demo-a/README.md) | `hotswap-demo` / `hotswap-demo` | `hotswap-langchain-linux-agent` | File tools and watcher |
| [hotswap-demo-b](configurations/hotswap-demo-b/README.md) | `hotswap-demo` / `hotswap-demo` | `hotswap-langchain-linux-agent` | File tools and watcher |
| [interactive-summary](configurations/interactive-summary/README.md) | `interactive-summary` / `interactive-summary` | `interactive-summarizer` | Text/models only |
| [issue-triage](configurations/issue-triage/README.md) | `issue-triage` / `issue-triage` | `issue-triage-langchain-linux-agent` | File tools and watcher |
| [log-triage](configurations/log-triage/README.md) | `log-triage` / `log-triage` | `log-triage-langchain-linux-agent` | File tools and watcher |
| [multiagent-incident](configurations/multiagent-incident/README.md) | `multiagent-incident` / `multiagent-incident` | `incident-triage-agent` | Text/models only |
| [native-hotfolder](configurations/native-hotfolder/README.md) | `native-hotfolder` / `native-hotfolder` | `native-hotfolder-langchain-linux-agent` | File tools and watcher |
| [native-log](configurations/native-log/README.md) | `native-log` / `native-log` | `native-log-langchain-linux-agent` | File tools and watcher |
| [ollama-summary](configurations/ollama-summary/README.md) | `ollama-summary` / `ollama-summary` | `ollama-summarizer` | Text/models only |
| [portable-summary](configurations/portable-summary/README.md) | `portable-summary` / `portable-summary` | `portable-summary-agent` | Text/models only |
| [publication-switch-a](configurations/publication-switch-a/README.md) | `publication-switch` / `publication-switch` | `publication-switch-langchain-linux-agent` | File tools and watcher |
| [publication-switch-b](configurations/publication-switch-b/README.md) | `publication-switch` / `publication-switch` | `publication-switch-langchain-linux-agent` | File tools and watcher |
| [starter-invoice](configurations/starter-invoice/README.md) | `starter-invoice` / `starter-invoice` | `starter-invoice-analyst` | File tools and watcher |
| [starter-itsm](configurations/starter-itsm/README.md) | `starter-itsm` / `starter-itsm` | `starter-itsm-analyst` | File tools and watcher |
| [starter-loan](configurations/starter-loan/README.md) | `starter-loan` / `starter-loan` | `starter-loan-analyst` | File tools and watcher |
| [starter-medical](configurations/starter-medical/README.md) | `starter-medical` / `starter-medical` | `starter-medical-analyst` | File tools and watcher |
| [starter-ocr](configurations/starter-ocr/README.md) | `starter-ocr` / `starter-ocr` | `starter-ocr-analyst` | File tools and watcher |
| [starter-onboarding](configurations/starter-onboarding/README.md) | `starter-onboarding` / `starter-onboarding` | `starter-onboarding-analyst` | File tools and watcher |
| [starter-support](configurations/starter-support/README.md) | `starter-support` / `starter-support` | `starter-support-analyst` | File tools and watcher |
| [starter-vlsic](configurations/starter-vlsic/README.md) | `starter-vlsic` / `starter-vlsic` | `starter-vlsic-analyst` | File tools and watcher |
| [tenant-incident-triage](configurations/tenant-incident-triage/README.md) | `tenant-incident-triage` / `tenant-incident-triage` | `tenant-incident-triage-analyzer` | Text/models only |
| [text-summary](configurations/text-summary/README.md) | `text-summary` / `text-summary` | `text-summary-langchain-linux-agent` | File tools and watcher |

## Installation requirements shared by the examples

Configure and approve the declared HTTPS model endpoints and installation-owned
vault references. Model group permission does not disclose the provider secret.
Local inference uses the model IDs listed in the source; standalone premium
standby groups are not a required grant until explicitly assigned. Review actual
graph/model routing in the bot README before downloading weights.

File examples require exact verified `.olotool` package versions, an approved and
enabled owned device in both the watcher-placement and tool-execution groups,
ready executors/workload bindings, and the qualified device file boundary.
Sources ship empty Device Groups; no physical device ID is implied. Paths below
are relative to the configured device file root, normally `/var/lib/olo-toolgate/files`.
Prepare broker-owned directories/files with the permissions in the device guide.

These example extractors grant tool invocation, not per-bot directory isolation.
A file tool grant covers its allowed arguments within the device's file boundary.
Use separately scoped devices/roots when bots must not share file access.

`hotswap-demo-a` and `hotswap-demo-b` intentionally share IDs and runtime groups.
Publishing B changes new admissions; it does not move A's files or replace human
permissions. Existing runs retain their pinned graph and admitted ceiling.

## community-acceptance-checklist

[Bot instructions](configurations/community-acceptance-checklist/README.md) · [Bot definition](configurations/community-acceptance-checklist/bot.json) · [Directory grants/resources](configurations/community-acceptance-checklist/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-acceptance-checklist`.
- Workflow service resources: `workflow-group:community-acceptance-checklist`.
- Human agent execution resources: `agent:community-acceptance-checklist-agent`.
- Bound Agent Groups: `community-acceptance-checklist-agents`.
- Model inference resources: `model-group:community-acceptance-checklist-general-models`, `model-group:community-acceptance-checklist-local-ceiling`.
- Service/capability source grants to cover: `community-acceptance-checklist-service`.
- Declared reachable model deployments: `community-acceptance-checklist-local-lightweight → qwen3:0.6b`, `community-acceptance-checklist-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-before-after-notes

[Bot instructions](configurations/community-before-after-notes/README.md) · [Bot definition](configurations/community-before-after-notes/bot.json) · [Directory grants/resources](configurations/community-before-after-notes/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-before-after-notes`.
- Workflow service resources: `workflow-group:community-before-after-notes`.
- Human agent execution resources: `agent:community-before-after-notes-agent`.
- Bound Agent Groups: `community-before-after-notes-agents`.
- Model inference resources: `model-group:community-before-after-notes-general-models`, `model-group:community-before-after-notes-local-ceiling`.
- Service/capability source grants to cover: `community-before-after-notes-service`.
- Declared reachable model deployments: `community-before-after-notes-local-lightweight → qwen3:0.6b`, `community-before-after-notes-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-changelog-draft

[Bot instructions](configurations/community-changelog-draft/README.md) · [Bot definition](configurations/community-changelog-draft/bot.json) · [Directory grants/resources](configurations/community-changelog-draft/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-changelog-draft`.
- Workflow service resources: `workflow-group:community-changelog-draft`.
- Human agent execution resources: `agent:community-changelog-draft-agent`.
- Bound Agent Groups: `community-changelog-draft-agents`.
- Model inference resources: `model-group:community-changelog-draft-general-models`, `model-group:community-changelog-draft-local-ceiling`.
- Service/capability source grants to cover: `community-changelog-draft-service`.
- Declared reachable model deployments: `community-changelog-draft-local-lightweight → qwen3:0.6b`, `community-changelog-draft-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-checklist-comparison

[Bot instructions](configurations/community-checklist-comparison/README.md) · [Bot definition](configurations/community-checklist-comparison/bot.json) · [Directory grants/resources](configurations/community-checklist-comparison/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-checklist-comparison`.
- Workflow service resources: `workflow-group:community-checklist-comparison`.
- Human agent execution resources: `agent:community-checklist-comparison-agent`.
- Bound Agent Groups: `community-checklist-comparison-agents`.
- Model inference resources: `model-group:community-checklist-comparison-general-models`, `model-group:community-checklist-comparison-local-ceiling`.
- Service/capability source grants to cover: `community-checklist-comparison-service`.
- Declared reachable model deployments: `community-checklist-comparison-local-lightweight → qwen3:0.6b`, `community-checklist-comparison-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-completion-note

[Bot instructions](configurations/community-completion-note/README.md) · [Bot definition](configurations/community-completion-note/bot.json) · [Directory grants/resources](configurations/community-completion-note/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-completion-note`.
- Workflow service resources: `workflow-group:community-completion-note`.
- Human agent execution resources: `agent:community-completion-note-agent`.
- Bound Agent Groups: `community-completion-note-agents`.
- Model inference resources: `model-group:community-completion-note-general-models`, `model-group:community-completion-note-local-ceiling`.
- Service/capability source grants to cover: `community-completion-note-service`.
- Declared reachable model deployments: `community-completion-note-local-lightweight → qwen3:0.6b`, `community-completion-note-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-content-outline

[Bot instructions](configurations/community-content-outline/README.md) · [Bot definition](configurations/community-content-outline/bot.json) · [Directory grants/resources](configurations/community-content-outline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-content-outline`.
- Workflow service resources: `workflow-group:community-content-outline`.
- Human agent execution resources: `agent:community-content-outline-agent`.
- Bound Agent Groups: `community-content-outline-agents`.
- Model inference resources: `model-group:community-content-outline-general-models`, `model-group:community-content-outline-local-ceiling`.
- Service/capability source grants to cover: `community-content-outline-service`.
- Declared reachable model deployments: `community-content-outline-local-lightweight → qwen3:0.6b`, `community-content-outline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-contributor-handoff

[Bot instructions](configurations/community-contributor-handoff/README.md) · [Bot definition](configurations/community-contributor-handoff/bot.json) · [Directory grants/resources](configurations/community-contributor-handoff/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-contributor-handoff`.
- Workflow service resources: `workflow-group:community-contributor-handoff`.
- Human agent execution resources: `agent:community-contributor-handoff-agent`.
- Bound Agent Groups: `community-contributor-handoff-agents`.
- Model inference resources: `model-group:community-contributor-handoff-general-models`, `model-group:community-contributor-handoff-local-ceiling`.
- Service/capability source grants to cover: `community-contributor-handoff-service`.
- Declared reachable model deployments: `community-contributor-handoff-local-lightweight → qwen3:0.6b`, `community-contributor-handoff-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-csv-quality-notes

[Bot instructions](configurations/community-csv-quality-notes/README.md) · [Bot definition](configurations/community-csv-quality-notes/bot.json) · [Directory grants/resources](configurations/community-csv-quality-notes/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-csv-quality-notes`.
- Workflow service resources: `workflow-group:community-csv-quality-notes`.
- Human agent execution resources: `agent:community-csv-quality-notes-agent`.
- Bound Agent Groups: `community-csv-quality-notes-agents`.
- Model inference resources: `model-group:community-csv-quality-notes-general-models`, `model-group:community-csv-quality-notes-local-ceiling`.
- Service/capability source grants to cover: `community-csv-quality-notes-service`.
- Declared reachable model deployments: `community-csv-quality-notes-local-lightweight → qwen3:0.6b`, `community-csv-quality-notes-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-customer-question-summary

[Bot instructions](configurations/community-customer-question-summary/README.md) · [Bot definition](configurations/community-customer-question-summary/bot.json) · [Directory grants/resources](configurations/community-customer-question-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-customer-question-summary`.
- Workflow service resources: `workflow-group:community-customer-question-summary`.
- Human agent execution resources: `agent:community-customer-question-summary-agent`.
- Bound Agent Groups: `community-customer-question-summary-agents`.
- Model inference resources: `model-group:community-customer-question-summary-general-models`, `model-group:community-customer-question-summary-local-ceiling`.
- Service/capability source grants to cover: `community-customer-question-summary-service`.
- Declared reachable model deployments: `community-customer-question-summary-local-lightweight → qwen3:0.6b`, `community-customer-question-summary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-data-dictionary

[Bot instructions](configurations/community-data-dictionary/README.md) · [Bot definition](configurations/community-data-dictionary/bot.json) · [Directory grants/resources](configurations/community-data-dictionary/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-data-dictionary`.
- Workflow service resources: `workflow-group:community-data-dictionary`.
- Human agent execution resources: `agent:community-data-dictionary-agent`.
- Bound Agent Groups: `community-data-dictionary-agents`.
- Model inference resources: `model-group:community-data-dictionary-general-models`, `model-group:community-data-dictionary-local-ceiling`.
- Service/capability source grants to cover: `community-data-dictionary-service`.
- Declared reachable model deployments: `community-data-dictionary-local-lightweight → qwen3:0.6b`, `community-data-dictionary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-decision-notes

[Bot instructions](configurations/community-decision-notes/README.md) · [Bot definition](configurations/community-decision-notes/bot.json) · [Directory grants/resources](configurations/community-decision-notes/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-decision-notes`.
- Workflow service resources: `workflow-group:community-decision-notes`.
- Human agent execution resources: `agent:community-decision-notes-agent`.
- Bound Agent Groups: `community-decision-notes-agents`.
- Model inference resources: `model-group:community-decision-notes-general-models`, `model-group:community-decision-notes-local-ceiling`.
- Service/capability source grants to cover: `community-decision-notes-service`.
- Declared reachable model deployments: `community-decision-notes-local-lightweight → qwen3:0.6b`, `community-decision-notes-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-demo-observations

[Bot instructions](configurations/community-demo-observations/README.md) · [Bot definition](configurations/community-demo-observations/bot.json) · [Directory grants/resources](configurations/community-demo-observations/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-demo-observations`.
- Workflow service resources: `workflow-group:community-demo-observations`.
- Human agent execution resources: `agent:community-demo-observations-agent`.
- Bound Agent Groups: `community-demo-observations-agents`.
- Model inference resources: `model-group:community-demo-observations-general-models`, `model-group:community-demo-observations-local-ceiling`.
- Service/capability source grants to cover: `community-demo-observations-service`.
- Declared reachable model deployments: `community-demo-observations-local-lightweight → qwen3:0.6b`, `community-demo-observations-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-demo-script

[Bot instructions](configurations/community-demo-script/README.md) · [Bot definition](configurations/community-demo-script/bot.json) · [Directory grants/resources](configurations/community-demo-script/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-demo-script`.
- Workflow service resources: `workflow-group:community-demo-script`.
- Human agent execution resources: `agent:community-demo-script-agent`.
- Bound Agent Groups: `community-demo-script-agents`.
- Model inference resources: `model-group:community-demo-script-general-models`, `model-group:community-demo-script-local-ceiling`.
- Service/capability source grants to cover: `community-demo-script-service`.
- Declared reachable model deployments: `community-demo-script-local-lightweight → qwen3:0.6b`, `community-demo-script-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-documentation-review

[Bot instructions](configurations/community-documentation-review/README.md) · [Bot definition](configurations/community-documentation-review/bot.json) · [Directory grants/resources](configurations/community-documentation-review/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-documentation-review`.
- Workflow service resources: `workflow-group:community-documentation-review`.
- Human agent execution resources: `agent:community-documentation-review-agent`.
- Bound Agent Groups: `community-documentation-review-agents`.
- Model inference resources: `model-group:community-documentation-review-general-models`, `model-group:community-documentation-review-local-ceiling`.
- Service/capability source grants to cover: `community-documentation-review-service`.
- Declared reachable model deployments: `community-documentation-review-local-lightweight → qwen3:0.6b`, `community-documentation-review-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-event-brief

[Bot instructions](configurations/community-event-brief/README.md) · [Bot definition](configurations/community-event-brief/bot.json) · [Directory grants/resources](configurations/community-event-brief/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-event-brief`.
- Workflow service resources: `workflow-group:community-event-brief`.
- Human agent execution resources: `agent:community-event-brief-agent`.
- Bound Agent Groups: `community-event-brief-agents`.
- Model inference resources: `model-group:community-event-brief-general-models`, `model-group:community-event-brief-local-ceiling`.
- Service/capability source grants to cover: `community-event-brief-service`.
- Declared reachable model deployments: `community-event-brief-local-lightweight → qwen3:0.6b`, `community-event-brief-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-exercise-hints

[Bot instructions](configurations/community-exercise-hints/README.md) · [Bot definition](configurations/community-exercise-hints/bot.json) · [Directory grants/resources](configurations/community-exercise-hints/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-exercise-hints`.
- Workflow service resources: `workflow-group:community-exercise-hints`.
- Human agent execution resources: `agent:community-exercise-hints-agent`.
- Bound Agent Groups: `community-exercise-hints-agents`.
- Model inference resources: `model-group:community-exercise-hints-general-models`, `model-group:community-exercise-hints-local-ceiling`.
- Service/capability source grants to cover: `community-exercise-hints-service`.
- Declared reachable model deployments: `community-exercise-hints-local-lightweight → qwen3:0.6b`, `community-exercise-hints-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-faq-draft

[Bot instructions](configurations/community-faq-draft/README.md) · [Bot definition](configurations/community-faq-draft/bot.json) · [Directory grants/resources](configurations/community-faq-draft/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-faq-draft`.
- Workflow service resources: `workflow-group:community-faq-draft`.
- Human agent execution resources: `agent:community-faq-draft-agent`.
- Bound Agent Groups: `community-faq-draft-agents`.
- Model inference resources: `model-group:community-faq-draft-general-models`, `model-group:community-faq-draft-local-ceiling`.
- Service/capability source grants to cover: `community-faq-draft-service`.
- Declared reachable model deployments: `community-faq-draft-local-lightweight → qwen3:0.6b`, `community-faq-draft-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-feature-brief

[Bot instructions](configurations/community-feature-brief/README.md) · [Bot definition](configurations/community-feature-brief/bot.json) · [Directory grants/resources](configurations/community-feature-brief/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-feature-brief`.
- Workflow service resources: `workflow-group:community-feature-brief`.
- Human agent execution resources: `agent:community-feature-brief-agent`.
- Bound Agent Groups: `community-feature-brief-agents`.
- Model inference resources: `model-group:community-feature-brief-general-models`, `model-group:community-feature-brief-local-ceiling`.
- Service/capability source grants to cover: `community-feature-brief-service`.
- Declared reachable model deployments: `community-feature-brief-local-lightweight → qwen3:0.6b`, `community-feature-brief-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-feedback-themes

[Bot instructions](configurations/community-feedback-themes/README.md) · [Bot definition](configurations/community-feedback-themes/bot.json) · [Directory grants/resources](configurations/community-feedback-themes/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-feedback-themes`.
- Workflow service resources: `workflow-group:community-feedback-themes`.
- Human agent execution resources: `agent:community-feedback-themes-agent`.
- Bound Agent Groups: `community-feedback-themes-agents`.
- Model inference resources: `model-group:community-feedback-themes-general-models`, `model-group:community-feedback-themes-local-ceiling`.
- Service/capability source grants to cover: `community-feedback-themes-service`.
- Declared reachable model deployments: `community-feedback-themes-local-lightweight → qwen3:0.6b`, `community-feedback-themes-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-glossary-draft

[Bot instructions](configurations/community-glossary-draft/README.md) · [Bot definition](configurations/community-glossary-draft/bot.json) · [Directory grants/resources](configurations/community-glossary-draft/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-glossary-draft`.
- Workflow service resources: `workflow-group:community-glossary-draft`.
- Human agent execution resources: `agent:community-glossary-draft-agent`.
- Bound Agent Groups: `community-glossary-draft-agents`.
- Model inference resources: `model-group:community-glossary-draft-general-models`, `model-group:community-glossary-draft-local-ceiling`.
- Service/capability source grants to cover: `community-glossary-draft-service`.
- Declared reachable model deployments: `community-glossary-draft-local-lightweight → qwen3:0.6b`, `community-glossary-draft-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-handoff-checklist

[Bot instructions](configurations/community-handoff-checklist/README.md) · [Bot definition](configurations/community-handoff-checklist/bot.json) · [Directory grants/resources](configurations/community-handoff-checklist/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-handoff-checklist`.
- Workflow service resources: `workflow-group:community-handoff-checklist`.
- Human agent execution resources: `agent:community-handoff-checklist-agent`.
- Bound Agent Groups: `community-handoff-checklist-agents`.
- Model inference resources: `model-group:community-handoff-checklist-general-models`, `model-group:community-handoff-checklist-local-ceiling`.
- Service/capability source grants to cover: `community-handoff-checklist-service`.
- Declared reachable model deployments: `community-handoff-checklist-local-lightweight → qwen3:0.6b`, `community-handoff-checklist-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-incident-timeline

[Bot instructions](configurations/community-incident-timeline/README.md) · [Bot definition](configurations/community-incident-timeline/bot.json) · [Directory grants/resources](configurations/community-incident-timeline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-incident-timeline`.
- Workflow service resources: `workflow-group:community-incident-timeline`.
- Human agent execution resources: `agent:community-incident-timeline-agent`.
- Bound Agent Groups: `community-incident-timeline-agents`.
- Model inference resources: `model-group:community-incident-timeline-general-models`, `model-group:community-incident-timeline-local-ceiling`.
- Service/capability source grants to cover: `community-incident-timeline-service`.
- Declared reachable model deployments: `community-incident-timeline-local-lightweight → qwen3:0.6b`, `community-incident-timeline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-issue-summary

[Bot instructions](configurations/community-issue-summary/README.md) · [Bot definition](configurations/community-issue-summary/bot.json) · [Directory grants/resources](configurations/community-issue-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-issue-summary`.
- Workflow service resources: `workflow-group:community-issue-summary`.
- Human agent execution resources: `agent:community-issue-summary-agent`.
- Bound Agent Groups: `community-issue-summary-agents`.
- Model inference resources: `model-group:community-issue-summary-general-models`, `model-group:community-issue-summary-local-ceiling`.
- Service/capability source grants to cover: `community-issue-summary-service`.
- Declared reachable model deployments: `community-issue-summary-local-lightweight → qwen3:0.6b`, `community-issue-summary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-learning-plan

[Bot instructions](configurations/community-learning-plan/README.md) · [Bot definition](configurations/community-learning-plan/bot.json) · [Directory grants/resources](configurations/community-learning-plan/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-learning-plan`.
- Workflow service resources: `workflow-group:community-learning-plan`.
- Human agent execution resources: `agent:community-learning-plan-agent`.
- Bound Agent Groups: `community-learning-plan-agents`.
- Model inference resources: `model-group:community-learning-plan-general-models`, `model-group:community-learning-plan-local-ceiling`.
- Service/capability source grants to cover: `community-learning-plan-service`.
- Declared reachable model deployments: `community-learning-plan-local-lightweight → qwen3:0.6b`, `community-learning-plan-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-log-brief

[Bot instructions](configurations/community-log-brief/README.md) · [Bot definition](configurations/community-log-brief/bot.json) · [Directory grants/resources](configurations/community-log-brief/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-log-brief`.
- Workflow service resources: `workflow-group:community-log-brief`.
- Human agent execution resources: `agent:community-log-brief-agent`.
- Bound Agent Groups: `community-log-brief-agents`.
- Model inference resources: `model-group:community-log-brief-general-models`, `model-group:community-log-brief-local-ceiling`.
- Service/capability source grants to cover: `community-log-brief-service`.
- Declared reachable model deployments: `community-log-brief-local-lightweight → qwen3:0.6b`, `community-log-brief-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-meeting-actions

[Bot instructions](configurations/community-meeting-actions/README.md) · [Bot definition](configurations/community-meeting-actions/bot.json) · [Directory grants/resources](configurations/community-meeting-actions/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-meeting-actions`.
- Workflow service resources: `workflow-group:community-meeting-actions`.
- Human agent execution resources: `agent:community-meeting-actions-agent`.
- Bound Agent Groups: `community-meeting-actions-agents`.
- Model inference resources: `model-group:community-meeting-actions-general-models`, `model-group:community-meeting-actions-local-ceiling`.
- Service/capability source grants to cover: `community-meeting-actions-service`.
- Declared reachable model deployments: `community-meeting-actions-local-lightweight → qwen3:0.6b`, `community-meeting-actions-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-plain-language

[Bot instructions](configurations/community-plain-language/README.md) · [Bot definition](configurations/community-plain-language/bot.json) · [Directory grants/resources](configurations/community-plain-language/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-plain-language`.
- Workflow service resources: `workflow-group:community-plain-language`.
- Human agent execution resources: `agent:community-plain-language-agent`.
- Bound Agent Groups: `community-plain-language-agents`.
- Model inference resources: `model-group:community-plain-language-general-models`, `model-group:community-plain-language-local-ceiling`.
- Service/capability source grants to cover: `community-plain-language-service`.
- Declared reachable model deployments: `community-plain-language-local-lightweight → qwen3:0.6b`, `community-plain-language-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-project-update

[Bot instructions](configurations/community-project-update/README.md) · [Bot definition](configurations/community-project-update/bot.json) · [Directory grants/resources](configurations/community-project-update/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-project-update`.
- Workflow service resources: `workflow-group:community-project-update`.
- Human agent execution resources: `agent:community-project-update-agent`.
- Bound Agent Groups: `community-project-update-agents`.
- Model inference resources: `model-group:community-project-update-general-models`, `model-group:community-project-update-local-ceiling`.
- Service/capability source grants to cover: `community-project-update-service`.
- Declared reachable model deployments: `community-project-update-local-lightweight → qwen3:0.6b`, `community-project-update-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-question-routing

[Bot instructions](configurations/community-question-routing/README.md) · [Bot definition](configurations/community-question-routing/bot.json) · [Directory grants/resources](configurations/community-question-routing/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-question-routing`.
- Workflow service resources: `workflow-group:community-question-routing`.
- Human agent execution resources: `agent:community-question-routing-agent`.
- Bound Agent Groups: `community-question-routing-agents`.
- Model inference resources: `model-group:community-question-routing-general-models`, `model-group:community-question-routing-local-ceiling`.
- Service/capability source grants to cover: `community-question-routing-service`.
- Declared reachable model deployments: `community-question-routing-local-lightweight → qwen3:0.6b`, `community-question-routing-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-reading-guide

[Bot instructions](configurations/community-reading-guide/README.md) · [Bot definition](configurations/community-reading-guide/bot.json) · [Directory grants/resources](configurations/community-reading-guide/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-reading-guide`.
- Workflow service resources: `workflow-group:community-reading-guide`.
- Human agent execution resources: `agent:community-reading-guide-agent`.
- Bound Agent Groups: `community-reading-guide-agents`.
- Model inference resources: `model-group:community-reading-guide-general-models`, `model-group:community-reading-guide-local-ceiling`.
- Service/capability source grants to cover: `community-reading-guide-service`.
- Declared reachable model deployments: `community-reading-guide-local-lightweight → qwen3:0.6b`, `community-reading-guide-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-readme-outline

[Bot instructions](configurations/community-readme-outline/README.md) · [Bot definition](configurations/community-readme-outline/bot.json) · [Directory grants/resources](configurations/community-readme-outline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-readme-outline`.
- Workflow service resources: `workflow-group:community-readme-outline`.
- Human agent execution resources: `agent:community-readme-outline-agent`.
- Bound Agent Groups: `community-readme-outline-agents`.
- Model inference resources: `model-group:community-readme-outline-general-models`, `model-group:community-readme-outline-local-ceiling`.
- Service/capability source grants to cover: `community-readme-outline-service`.
- Declared reachable model deployments: `community-readme-outline-local-lightweight → qwen3:0.6b`, `community-readme-outline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-release-announcement

[Bot instructions](configurations/community-release-announcement/README.md) · [Bot definition](configurations/community-release-announcement/bot.json) · [Directory grants/resources](configurations/community-release-announcement/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-release-announcement`.
- Workflow service resources: `workflow-group:community-release-announcement`.
- Human agent execution resources: `agent:community-release-announcement-agent`.
- Bound Agent Groups: `community-release-announcement-agents`.
- Model inference resources: `model-group:community-release-announcement-general-models`, `model-group:community-release-announcement-local-ceiling`.
- Service/capability source grants to cover: `community-release-announcement-service`.
- Declared reachable model deployments: `community-release-announcement-local-lightweight → qwen3:0.6b`, `community-release-announcement-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-reply-outline

[Bot instructions](configurations/community-reply-outline/README.md) · [Bot definition](configurations/community-reply-outline/bot.json) · [Directory grants/resources](configurations/community-reply-outline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-reply-outline`.
- Workflow service resources: `workflow-group:community-reply-outline`.
- Human agent execution resources: `agent:community-reply-outline-agent`.
- Bound Agent Groups: `community-reply-outline-agents`.
- Model inference resources: `model-group:community-reply-outline-general-models`, `model-group:community-reply-outline-local-ceiling`.
- Service/capability source grants to cover: `community-reply-outline-service`.
- Declared reachable model deployments: `community-reply-outline-local-lightweight → qwen3:0.6b`, `community-reply-outline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-repro-checklist

[Bot instructions](configurations/community-repro-checklist/README.md) · [Bot definition](configurations/community-repro-checklist/bot.json) · [Directory grants/resources](configurations/community-repro-checklist/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-repro-checklist`.
- Workflow service resources: `workflow-group:community-repro-checklist`.
- Human agent execution resources: `agent:community-repro-checklist-agent`.
- Bound Agent Groups: `community-repro-checklist-agents`.
- Model inference resources: `model-group:community-repro-checklist-general-models`, `model-group:community-repro-checklist-local-ceiling`.
- Service/capability source grants to cover: `community-repro-checklist-service`.
- Declared reachable model deployments: `community-repro-checklist-local-lightweight → qwen3:0.6b`, `community-repro-checklist-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-retrospective

[Bot instructions](configurations/community-retrospective/README.md) · [Bot definition](configurations/community-retrospective/bot.json) · [Directory grants/resources](configurations/community-retrospective/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-retrospective`.
- Workflow service resources: `workflow-group:community-retrospective`.
- Human agent execution resources: `agent:community-retrospective-agent`.
- Bound Agent Groups: `community-retrospective-agents`.
- Model inference resources: `model-group:community-retrospective-general-models`, `model-group:community-retrospective-local-ceiling`.
- Service/capability source grants to cover: `community-retrospective-service`.
- Declared reachable model deployments: `community-retrospective-local-lightweight → qwen3:0.6b`, `community-retrospective-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-review-brief

[Bot instructions](configurations/community-review-brief/README.md) · [Bot definition](configurations/community-review-brief/bot.json) · [Directory grants/resources](configurations/community-review-brief/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-review-brief`.
- Workflow service resources: `workflow-group:community-review-brief`.
- Human agent execution resources: `agent:community-review-brief-agent`.
- Bound Agent Groups: `community-review-brief-agents`.
- Model inference resources: `model-group:community-review-brief-general-models`, `model-group:community-review-brief-local-ceiling`.
- Service/capability source grants to cover: `community-review-brief-service`.
- Declared reachable model deployments: `community-review-brief-local-lightweight → qwen3:0.6b`, `community-review-brief-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-runbook-outline

[Bot instructions](configurations/community-runbook-outline/README.md) · [Bot definition](configurations/community-runbook-outline/bot.json) · [Directory grants/resources](configurations/community-runbook-outline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-runbook-outline`.
- Workflow service resources: `workflow-group:community-runbook-outline`.
- Human agent execution resources: `agent:community-runbook-outline-agent`.
- Bound Agent Groups: `community-runbook-outline-agents`.
- Model inference resources: `model-group:community-runbook-outline-general-models`, `model-group:community-runbook-outline-local-ceiling`.
- Service/capability source grants to cover: `community-runbook-outline-service`.
- Declared reachable model deployments: `community-runbook-outline-local-lightweight → qwen3:0.6b`, `community-runbook-outline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-sample-data-inventory

[Bot instructions](configurations/community-sample-data-inventory/README.md) · [Bot definition](configurations/community-sample-data-inventory/bot.json) · [Directory grants/resources](configurations/community-sample-data-inventory/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-sample-data-inventory`.
- Workflow service resources: `workflow-group:community-sample-data-inventory`.
- Human agent execution resources: `agent:community-sample-data-inventory-agent`.
- Bound Agent Groups: `community-sample-data-inventory-agents`.
- Model inference resources: `model-group:community-sample-data-inventory-general-models`, `model-group:community-sample-data-inventory-local-ceiling`.
- Service/capability source grants to cover: `community-sample-data-inventory-service`.
- Declared reachable model deployments: `community-sample-data-inventory-local-lightweight → qwen3:0.6b`, `community-sample-data-inventory-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-scope-trimmer

[Bot instructions](configurations/community-scope-trimmer/README.md) · [Bot definition](configurations/community-scope-trimmer/bot.json) · [Directory grants/resources](configurations/community-scope-trimmer/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-scope-trimmer`.
- Workflow service resources: `workflow-group:community-scope-trimmer`.
- Human agent execution resources: `agent:community-scope-trimmer-agent`.
- Bound Agent Groups: `community-scope-trimmer-agents`.
- Model inference resources: `model-group:community-scope-trimmer-general-models`, `model-group:community-scope-trimmer-local-ceiling`.
- Service/capability source grants to cover: `community-scope-trimmer-service`.
- Declared reachable model deployments: `community-scope-trimmer-local-lightweight → qwen3:0.6b`, `community-scope-trimmer-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-standup-notes

[Bot instructions](configurations/community-standup-notes/README.md) · [Bot definition](configurations/community-standup-notes/bot.json) · [Directory grants/resources](configurations/community-standup-notes/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-standup-notes`.
- Workflow service resources: `workflow-group:community-standup-notes`.
- Human agent execution resources: `agent:community-standup-notes-agent`.
- Bound Agent Groups: `community-standup-notes-agents`.
- Model inference resources: `model-group:community-standup-notes-general-models`, `model-group:community-standup-notes-local-ceiling`.
- Service/capability source grants to cover: `community-standup-notes-service`.
- Declared reachable model deployments: `community-standup-notes-local-lightweight → qwen3:0.6b`, `community-standup-notes-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-status-message

[Bot instructions](configurations/community-status-message/README.md) · [Bot definition](configurations/community-status-message/bot.json) · [Directory grants/resources](configurations/community-status-message/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-status-message`.
- Workflow service resources: `workflow-group:community-status-message`.
- Human agent execution resources: `agent:community-status-message-agent`.
- Bound Agent Groups: `community-status-message-agents`.
- Model inference resources: `model-group:community-status-message-general-models`, `model-group:community-status-message-local-ceiling`.
- Service/capability source grants to cover: `community-status-message-service`.
- Declared reachable model deployments: `community-status-message-local-lightweight → qwen3:0.6b`, `community-status-message-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-study-cards

[Bot instructions](configurations/community-study-cards/README.md) · [Bot definition](configurations/community-study-cards/bot.json) · [Directory grants/resources](configurations/community-study-cards/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-study-cards`.
- Workflow service resources: `workflow-group:community-study-cards`.
- Human agent execution resources: `agent:community-study-cards-agent`.
- Bound Agent Groups: `community-study-cards-agents`.
- Model inference resources: `model-group:community-study-cards-general-models`, `model-group:community-study-cards-local-ceiling`.
- Service/capability source grants to cover: `community-study-cards-service`.
- Declared reachable model deployments: `community-study-cards-local-lightweight → qwen3:0.6b`, `community-study-cards-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-test-scenarios

[Bot instructions](configurations/community-test-scenarios/README.md) · [Bot definition](configurations/community-test-scenarios/bot.json) · [Directory grants/resources](configurations/community-test-scenarios/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-test-scenarios`.
- Workflow service resources: `workflow-group:community-test-scenarios`.
- Human agent execution resources: `agent:community-test-scenarios-agent`.
- Bound Agent Groups: `community-test-scenarios-agents`.
- Model inference resources: `model-group:community-test-scenarios-general-models`, `model-group:community-test-scenarios-local-ceiling`.
- Service/capability source grants to cover: `community-test-scenarios-service`.
- Declared reachable model deployments: `community-test-scenarios-local-lightweight → qwen3:0.6b`, `community-test-scenarios-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-tutorial-outline

[Bot instructions](configurations/community-tutorial-outline/README.md) · [Bot definition](configurations/community-tutorial-outline/bot.json) · [Directory grants/resources](configurations/community-tutorial-outline/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-tutorial-outline`.
- Workflow service resources: `workflow-group:community-tutorial-outline`.
- Human agent execution resources: `agent:community-tutorial-outline-agent`.
- Bound Agent Groups: `community-tutorial-outline-agents`.
- Model inference resources: `model-group:community-tutorial-outline-general-models`, `model-group:community-tutorial-outline-local-ceiling`.
- Service/capability source grants to cover: `community-tutorial-outline-service`.
- Declared reachable model deployments: `community-tutorial-outline-local-lightweight → qwen3:0.6b`, `community-tutorial-outline-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-volunteer-tasks

[Bot instructions](configurations/community-volunteer-tasks/README.md) · [Bot definition](configurations/community-volunteer-tasks/bot.json) · [Directory grants/resources](configurations/community-volunteer-tasks/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-volunteer-tasks`.
- Workflow service resources: `workflow-group:community-volunteer-tasks`.
- Human agent execution resources: `agent:community-volunteer-tasks-agent`.
- Bound Agent Groups: `community-volunteer-tasks-agents`.
- Model inference resources: `model-group:community-volunteer-tasks-general-models`, `model-group:community-volunteer-tasks-local-ceiling`.
- Service/capability source grants to cover: `community-volunteer-tasks-service`.
- Declared reachable model deployments: `community-volunteer-tasks-local-lightweight → qwen3:0.6b`, `community-volunteer-tasks-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-weekly-highlights

[Bot instructions](configurations/community-weekly-highlights/README.md) · [Bot definition](configurations/community-weekly-highlights/bot.json) · [Directory grants/resources](configurations/community-weekly-highlights/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-weekly-highlights`.
- Workflow service resources: `workflow-group:community-weekly-highlights`.
- Human agent execution resources: `agent:community-weekly-highlights-agent`.
- Bound Agent Groups: `community-weekly-highlights-agents`.
- Model inference resources: `model-group:community-weekly-highlights-general-models`, `model-group:community-weekly-highlights-local-ceiling`.
- Service/capability source grants to cover: `community-weekly-highlights-service`.
- Declared reachable model deployments: `community-weekly-highlights-local-lightweight → qwen3:0.6b`, `community-weekly-highlights-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-welcome-draft

[Bot instructions](configurations/community-welcome-draft/README.md) · [Bot definition](configurations/community-welcome-draft/bot.json) · [Directory grants/resources](configurations/community-welcome-draft/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-welcome-draft`.
- Workflow service resources: `workflow-group:community-welcome-draft`.
- Human agent execution resources: `agent:community-welcome-draft-agent`.
- Bound Agent Groups: `community-welcome-draft-agents`.
- Model inference resources: `model-group:community-welcome-draft-general-models`, `model-group:community-welcome-draft-local-ceiling`.
- Service/capability source grants to cover: `community-welcome-draft-service`.
- Declared reachable model deployments: `community-welcome-draft-local-lightweight → qwen3:0.6b`, `community-welcome-draft-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-workshop-agenda

[Bot instructions](configurations/community-workshop-agenda/README.md) · [Bot definition](configurations/community-workshop-agenda/bot.json) · [Directory grants/resources](configurations/community-workshop-agenda/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-workshop-agenda`.
- Workflow service resources: `workflow-group:community-workshop-agenda`.
- Human agent execution resources: `agent:community-workshop-agenda-agent`.
- Bound Agent Groups: `community-workshop-agenda-agents`.
- Model inference resources: `model-group:community-workshop-agenda-general-models`, `model-group:community-workshop-agenda-local-ceiling`.
- Service/capability source grants to cover: `community-workshop-agenda-service`.
- Declared reachable model deployments: `community-workshop-agenda-local-lightweight → qwen3:0.6b`, `community-workshop-agenda-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## community-workshop-feedback

[Bot instructions](configurations/community-workshop-feedback/README.md) · [Bot definition](configurations/community-workshop-feedback/bot.json) · [Directory grants/resources](configurations/community-workshop-feedback/referenced-config.json)

- Workflow execution/observation resource: `workflow:community-workshop-feedback`.
- Workflow service resources: `workflow-group:community-workshop-feedback`.
- Human agent execution resources: `agent:community-workshop-feedback-agent`.
- Bound Agent Groups: `community-workshop-feedback-agents`.
- Model inference resources: `model-group:community-workshop-feedback-general-models`, `model-group:community-workshop-feedback-local-ceiling`.
- Service/capability source grants to cover: `community-workshop-feedback-service`.
- Declared reachable model deployments: `community-workshop-feedback-local-lightweight → qwen3:0.6b`, `community-workshop-feedback-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## device-file-processing

[Bot instructions](configurations/device-file-processing/README.md) · [Bot definition](configurations/device-file-processing/bot.json) · [Directory grants/resources](configurations/device-file-processing/referenced-config.json)

- Workflow execution/observation resource: `workflow:device-file-processing`.
- Workflow service resources: `workflow-group:device-file-processing`.
- Human agent execution resources: `agent:device-file-processing-langchain-linux-agent`, `agent:device-file-processing-text-summarizer`.
- Bound Agent Groups: `device-file-processing-langchain-linux-agents`, `device-file-processing-summary-agents`.
- Model inference resources: `model-group:device-file-processing-general-models`, `model-group:device-file-processing-hotfolder-models`, `model-group:device-file-processing-local-ceiling`.
- Service/capability source grants to cover: `device-file-processing-configured-workflow-service`, `device-file-processing-langchain-linux-capability`, `device-file-processing-langchain-linux-service`.
- Declared reachable model deployments: `device-file-processing-local-lightweight → qwen3:0.6b`, `device-file-processing-local-qlora → olo-qlora-hotfolder:e376fb40`, `device-file-processing-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `device-file-processing-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `device-file-processing-langchain-linux-devices`, action(s) `invoke`.
- Watcher `device-file-processing-watch`: Device Group(s) `device-file-processing-ReadAndWriteDeviceGroup`; configuration `{"folder":"device-file-processing/inbox","extension":".txt"}`.
- Graph file paths: `device-file-processing/processed/source.txt`, `device-file-processing/summaries/result.json`, `input path resolved from {"$path":"/message"}`.

## governed-file-processing

[Bot instructions](configurations/governed-file-processing/README.md) · [Bot definition](configurations/governed-file-processing/bot.json) · [Directory grants/resources](configurations/governed-file-processing/referenced-config.json)

- Workflow execution/observation resource: `workflow:governed-file-processing`.
- Workflow service resources: `workflow-group:governed-file-processing`.
- Human agent execution resources: `agent:governed-file-processing-langchain-linux-agent`, `agent:governed-file-processing-text-summarizer`.
- Bound Agent Groups: `governed-file-processing-langchain-linux-agents`, `governed-file-processing-summary-agents`.
- Model inference resources: `model-group:governed-file-processing-general-models`, `model-group:governed-file-processing-hotfolder-models`, `model-group:governed-file-processing-local-ceiling`.
- Service/capability source grants to cover: `governed-file-processing-configured-workflow-service`, `governed-file-processing-langchain-linux-capability`, `governed-file-processing-langchain-linux-service`.
- Declared reachable model deployments: `governed-file-processing-local-lightweight → qwen3:0.6b`, `governed-file-processing-local-qlora → olo-qlora-hotfolder:e376fb40`, `governed-file-processing-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `governed-file-processing-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `governed-file-processing-langchain-linux-devices`, action(s) `invoke`.
- Watcher `governed-file-processing-watch`: Device Group(s) `governed-file-processing-ReadAndWriteDeviceGroup`; configuration `{"folder":"governed-file-processing/inbox","extension":".txt"}`.
- Graph file paths: `governed-file-processing/processed/source.txt`, `governed-file-processing/summaries/result.json`, `input path resolved from {"$path":"/message"}`.

## hotswap-demo-a

[Bot instructions](configurations/hotswap-demo-a/README.md) · [Bot definition](configurations/hotswap-demo-a/bot.json) · [Directory grants/resources](configurations/hotswap-demo-a/referenced-config.json)

- Workflow execution/observation resource: `workflow:hotswap-demo`.
- Workflow service resources: `workflow-group:hotswap`.
- Human agent execution resources: `agent:hotswap-langchain-linux-agent`, `agent:hotswap-text-summarizer`.
- Bound Agent Groups: `hotswap-langchain-linux-agents`, `hotswap-summary-agents`.
- Model inference resources: `model-group:general-models`, `model-group:hotfolder-models`, `model-group:local-ceiling`.
- Service/capability source grants to cover: `hotswap-configured-workflow-service`, `hotswap-langchain-linux-capability`, `hotswap-langchain-linux-service`.
- Declared reachable model deployments: `local-lightweight → qwen3:0.6b`, `local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `hotswap-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `hotswap-langchain-linux-devices`, action(s) `invoke`.
- Watcher `demo-a`: Device Group(s) `hotswap-ReadAndWriteDeviceGroup`; configuration `{"folder":"inbox-a","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `processed/source-a.txt`, `summaries/summary-a.txt`.

## hotswap-demo-b

[Bot instructions](configurations/hotswap-demo-b/README.md) · [Bot definition](configurations/hotswap-demo-b/bot.json) · [Directory grants/resources](configurations/hotswap-demo-b/referenced-config.json)

- Workflow execution/observation resource: `workflow:hotswap-demo`.
- Workflow service resources: `workflow-group:hotswap`.
- Human agent execution resources: `agent:hotswap-langchain-linux-agent`, `agent:hotswap-text-summarizer`.
- Bound Agent Groups: `hotswap-langchain-linux-agents`, `hotswap-summary-agents`.
- Model inference resources: `model-group:general-models`, `model-group:hotfolder-models`, `model-group:local-ceiling`.
- Service/capability source grants to cover: `hotswap-configured-workflow-service`, `hotswap-langchain-linux-capability`, `hotswap-langchain-linux-service`.
- Declared reachable model deployments: `local-lightweight → qwen3:0.6b`, `local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `hotswap-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `hotswap-langchain-linux-devices`, action(s) `invoke`.
- Watcher `demo-b`: Device Group(s) `hotswap-ReadAndWriteDeviceGroup`; configuration `{"folder":"inbox-b","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `processed/source-b.txt`, `summaries/summary-b.txt`.

## interactive-summary

[Bot instructions](configurations/interactive-summary/README.md) · [Bot definition](configurations/interactive-summary/bot.json) · [Directory grants/resources](configurations/interactive-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:interactive-summary`.
- Workflow service resources: `workflow-group:interactive-summary`.
- Human agent execution resources: `agent:interactive-summarizer`.
- Bound Agent Groups: `interactive-summary-agents`.
- Model inference resources: `model-group:interactive-summary-general-models`, `model-group:interactive-summary-local-ceiling`.
- Service/capability source grants to cover: `interactive-summary-service`.
- Declared reachable model deployments: `interactive-summary-local-lightweight → qwen3:0.6b`, `interactive-summary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## issue-triage

[Bot instructions](configurations/issue-triage/README.md) · [Bot definition](configurations/issue-triage/bot.json) · [Directory grants/resources](configurations/issue-triage/referenced-config.json)

- Workflow execution/observation resource: `workflow:issue-triage`.
- Workflow service resources: `workflow-group:issue-triage`.
- Human agent execution resources: `agent:issue-triage-langchain-linux-agent`, `agent:issue-triage-text-summarizer`.
- Bound Agent Groups: `issue-triage-langchain-linux-agents`, `issue-triage-summary-agents`.
- Model inference resources: `model-group:issue-triage-general-models`, `model-group:issue-triage-hotfolder-models`, `model-group:issue-triage-local-ceiling`.
- Service/capability source grants to cover: `issue-triage-configured-workflow-service`, `issue-triage-langchain-linux-capability`, `issue-triage-langchain-linux-service`.
- Declared reachable model deployments: `issue-triage-local-lightweight → qwen3:0.6b`, `issue-triage-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `issue-triage-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `issue-triage-langchain-linux-devices`, action(s) `invoke`.
- Watcher `issue-triage-watch`: Device Group(s) `issue-triage-ReadAndWriteDeviceGroup`; configuration `{"folder":"issue-triage/inbox","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `issue-triage/processed/source.txt`, `issue-triage/summaries/result.json`.

## log-triage

[Bot instructions](configurations/log-triage/README.md) · [Bot definition](configurations/log-triage/bot.json) · [Directory grants/resources](configurations/log-triage/referenced-config.json)

- Workflow execution/observation resource: `workflow:log-triage`.
- Workflow service resources: `workflow-group:log-triage`.
- Human agent execution resources: `agent:log-triage-langchain-linux-agent`, `agent:log-triage-text-summarizer`.
- Bound Agent Groups: `log-triage-langchain-linux-agents`, `log-triage-summary-agents`.
- Model inference resources: `model-group:log-triage-general-models`, `model-group:log-triage-hotfolder-models`, `model-group:log-triage-local-ceiling`.
- Service/capability source grants to cover: `log-triage-configured-workflow-service`, `log-triage-langchain-linux-capability`, `log-triage-langchain-linux-service`.
- Declared reachable model deployments: `log-triage-local-lightweight → qwen3:0.6b`, `log-triage-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder@0.1.0`, `examples.log-watch@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `log-triage-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `log-triage-langchain-linux-devices`, action(s) `invoke`.
- Watcher `log-triage-watch`: Device Group(s) `log-triage-ReadAndWriteDeviceGroup`; configuration `{"file":"log-triage/logs/app.log","pattern":"ERROR|FATAL","threshold":2,"windowSeconds":60,"cooldownSeconds":60}`.
- Graph file paths: `log-triage/logs/app.log`, `log-triage/summaries/result.json`.

## multiagent-incident

[Bot instructions](configurations/multiagent-incident/README.md) · [Bot definition](configurations/multiagent-incident/bot.json) · [Directory grants/resources](configurations/multiagent-incident/referenced-config.json)

- Workflow execution/observation resource: `workflow:multiagent-incident`.
- Workflow service resources: `workflow-group:multiagent-incident`.
- Human agent execution resources: `agent:incident-summary-agent`, `agent:incident-triage-agent`.
- Bound Agent Groups: `multiagent-incident-agents`.
- Model inference resources: `model-group:multiagent-incident-general-models`, `model-group:multiagent-incident-local-ceiling`.
- Service/capability source grants to cover: `multiagent-incident-service`.
- Declared reachable model deployments: `multiagent-incident-local-lightweight → qwen3:0.6b`, `multiagent-incident-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## native-hotfolder

[Bot instructions](configurations/native-hotfolder/README.md) · [Bot definition](configurations/native-hotfolder/bot.json) · [Directory grants/resources](configurations/native-hotfolder/referenced-config.json)

- Workflow execution/observation resource: `workflow:native-hotfolder`.
- Workflow service resources: `workflow-group:native-hotfolder`.
- Human agent execution resources: `agent:native-hotfolder-langchain-linux-agent`, `agent:native-hotfolder-text-summarizer`.
- Bound Agent Groups: `native-hotfolder-langchain-linux-agents`, `native-hotfolder-summary-agents`.
- Model inference resources: `model-group:native-hotfolder-general-models`, `model-group:native-hotfolder-hotfolder-models`, `model-group:native-hotfolder-local-ceiling`.
- Service/capability source grants to cover: `native-hotfolder-configured-workflow-service`, `native-hotfolder-langchain-linux-capability`, `native-hotfolder-langchain-linux-service`.
- Declared reachable model deployments: `native-hotfolder-local-lightweight → qwen3:0.6b`, `native-hotfolder-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `native-hotfolder-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `native-hotfolder-langchain-linux-devices`, action(s) `invoke`.
- Watcher `native-hotfolder-watch`: Device Group(s) `native-hotfolder-ReadAndWriteDeviceGroup`; configuration `{"folder":"native-hotfolder/inbox","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `native-hotfolder/processed/source.txt`, `native-hotfolder/summaries/result.json`.

## native-log

[Bot instructions](configurations/native-log/README.md) · [Bot definition](configurations/native-log/bot.json) · [Directory grants/resources](configurations/native-log/referenced-config.json)

- Workflow execution/observation resource: `workflow:native-log`.
- Workflow service resources: `workflow-group:native-log`.
- Human agent execution resources: `agent:native-log-langchain-linux-agent`, `agent:native-log-text-summarizer`.
- Bound Agent Groups: `native-log-langchain-linux-agents`, `native-log-summary-agents`.
- Model inference resources: `model-group:native-log-general-models`, `model-group:native-log-hotfolder-models`, `model-group:native-log-local-ceiling`.
- Service/capability source grants to cover: `native-log-configured-workflow-service`, `native-log-langchain-linux-capability`, `native-log-langchain-linux-service`.
- Declared reachable model deployments: `native-log-local-lightweight → qwen3:0.6b`, `native-log-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder@0.1.0`, `examples.log-watch@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `native-log-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `native-log-langchain-linux-devices`, action(s) `invoke`.
- Watcher `native-log-watch`: Device Group(s) `native-log-ReadAndWriteDeviceGroup`; configuration `{"file":"native-log/logs/app.log","pattern":"ERROR|FATAL","threshold":2,"windowSeconds":60,"cooldownSeconds":60}`.
- Graph file paths: `native-log/logs/app.log`, `native-log/summaries/result.json`.

## ollama-summary

[Bot instructions](configurations/ollama-summary/README.md) · [Bot definition](configurations/ollama-summary/bot.json) · [Directory grants/resources](configurations/ollama-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:ollama-summary`.
- Workflow service resources: `workflow-group:ollama-summary`.
- Human agent execution resources: `agent:ollama-summarizer`.
- Bound Agent Groups: `ollama-summary-agents`.
- Model inference resources: `model-group:ollama-summary-general-models`, `model-group:ollama-summary-local-ceiling`.
- Service/capability source grants to cover: `ollama-summary-service`.
- Declared reachable model deployments: `ollama-summary-local-lightweight → qwen3:0.6b`, `ollama-summary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## portable-summary

[Bot instructions](configurations/portable-summary/README.md) · [Bot definition](configurations/portable-summary/bot.json) · [Directory grants/resources](configurations/portable-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:portable-summary`.
- Workflow service resources: `workflow-group:portable-summary`.
- Human agent execution resources: `agent:portable-summary-agent`.
- Bound Agent Groups: `portable-summary-agents`.
- Model inference resources: `model-group:portable-summary-general-models`, `model-group:portable-summary-local-ceiling`.
- Service/capability source grants to cover: `portable-summary-service`.
- Declared reachable model deployments: `portable-summary-local-lightweight → qwen3:0.6b`, `portable-summary-local-qlora → olo-qlora-hotfolder:e376fb40`, `portable-summary-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## publication-switch-a

[Bot instructions](configurations/publication-switch-a/README.md) · [Bot definition](configurations/publication-switch-a/bot.json) · [Directory grants/resources](configurations/publication-switch-a/referenced-config.json)

- Workflow execution/observation resource: `workflow:publication-switch`.
- Workflow service resources: `workflow-group:publication-switch`.
- Human agent execution resources: `agent:publication-switch-langchain-linux-agent`, `agent:publication-switch-text-summarizer`.
- Bound Agent Groups: `publication-switch-langchain-linux-agents`, `publication-switch-summary-agents`.
- Model inference resources: `model-group:publication-switch-a-general-models`, `model-group:publication-switch-a-hotfolder-models`, `model-group:publication-switch-a-local-ceiling`.
- Service/capability source grants to cover: `publication-switch-configured-workflow-service`, `publication-switch-langchain-linux-capability`, `publication-switch-langchain-linux-service`.
- Declared reachable model deployments: `publication-switch-a-local-lightweight → qwen3:0.6b`, `publication-switch-a-local-qlora → olo-qlora-hotfolder:e376fb40`, `publication-switch-a-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `publication-switch-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `publication-switch-langchain-linux-devices`, action(s) `invoke`.
- Watcher `publication-switch-a-watch`: Device Group(s) `publication-switch-ReadAndWriteDeviceGroup`; configuration `{"folder":"publication-switch/inbox-a","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `publication-switch/processed/source-a.txt`, `publication-switch/summaries/summary-a.txt`.

## publication-switch-b

[Bot instructions](configurations/publication-switch-b/README.md) · [Bot definition](configurations/publication-switch-b/bot.json) · [Directory grants/resources](configurations/publication-switch-b/referenced-config.json)

- Workflow execution/observation resource: `workflow:publication-switch`.
- Workflow service resources: `workflow-group:publication-switch`.
- Human agent execution resources: `agent:publication-switch-langchain-linux-agent`, `agent:publication-switch-text-summarizer`.
- Bound Agent Groups: `publication-switch-langchain-linux-agents`, `publication-switch-summary-agents`.
- Model inference resources: `model-group:publication-switch-b-general-models`, `model-group:publication-switch-b-hotfolder-models`, `model-group:publication-switch-b-local-ceiling`.
- Service/capability source grants to cover: `publication-switch-configured-workflow-service`, `publication-switch-langchain-linux-capability`, `publication-switch-langchain-linux-service`.
- Declared reachable model deployments: `publication-switch-b-local-lightweight → qwen3:0.6b`, `publication-switch-b-local-qlora → olo-qlora-hotfolder:e376fb40`, `publication-switch-b-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `publication-switch-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `publication-switch-langchain-linux-devices`, action(s) `invoke`.
- Watcher `publication-switch-b-watch`: Device Group(s) `publication-switch-ReadAndWriteDeviceGroup`; configuration `{"folder":"publication-switch/inbox-b","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `publication-switch/processed/source-b.txt`, `publication-switch/summaries/summary-b.txt`.

## starter-invoice

[Bot instructions](configurations/starter-invoice/README.md) · [Bot definition](configurations/starter-invoice/bot.json) · [Directory grants/resources](configurations/starter-invoice/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-invoice`.
- Workflow service resources: `workflow-group:starter-invoice`.
- Human agent execution resources: `agent:starter-invoice-analyst`, `agent:starter-invoice-reviewer`.
- Bound Agent Groups: `starter-invoice-agents`.
- Model inference resources: `model-group:starter-invoice-general-models`, `model-group:starter-invoice-local-ceiling`.
- Service/capability source grants to cover: `starter-invoice-processor-capability`, `starter-invoice-processor-service`, `starter-invoice-service`.
- Declared reachable model deployments: `starter-invoice-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-itsm

[Bot instructions](configurations/starter-itsm/README.md) · [Bot definition](configurations/starter-itsm/bot.json) · [Directory grants/resources](configurations/starter-itsm/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-itsm`.
- Workflow service resources: `workflow-group:starter-itsm`.
- Human agent execution resources: `agent:starter-itsm-analyst`, `agent:starter-itsm-reviewer`.
- Bound Agent Groups: `starter-itsm-agents`.
- Model inference resources: `model-group:starter-itsm-general-models`, `model-group:starter-itsm-local-ceiling`.
- Service/capability source grants to cover: `starter-itsm-processor-capability`, `starter-itsm-processor-service`, `starter-itsm-service`.
- Declared reachable model deployments: `starter-itsm-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-loan

[Bot instructions](configurations/starter-loan/README.md) · [Bot definition](configurations/starter-loan/bot.json) · [Directory grants/resources](configurations/starter-loan/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-loan`.
- Workflow service resources: `workflow-group:starter-loan`.
- Human agent execution resources: `agent:starter-loan-analyst`, `agent:starter-loan-reviewer`.
- Bound Agent Groups: `starter-loan-agents`.
- Model inference resources: `model-group:starter-loan-general-models`, `model-group:starter-loan-local-ceiling`.
- Service/capability source grants to cover: `starter-loan-processor-capability`, `starter-loan-processor-service`, `starter-loan-service`.
- Declared reachable model deployments: `starter-loan-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-medical

[Bot instructions](configurations/starter-medical/README.md) · [Bot definition](configurations/starter-medical/bot.json) · [Directory grants/resources](configurations/starter-medical/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-medical`.
- Workflow service resources: `workflow-group:starter-medical`.
- Human agent execution resources: `agent:starter-medical-analyst`, `agent:starter-medical-reviewer`.
- Bound Agent Groups: `starter-medical-agents`.
- Model inference resources: `model-group:starter-medical-general-models`, `model-group:starter-medical-local-ceiling`.
- Service/capability source grants to cover: `starter-medical-processor-capability`, `starter-medical-processor-service`, `starter-medical-service`.
- Declared reachable model deployments: `starter-medical-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-ocr

[Bot instructions](configurations/starter-ocr/README.md) · [Bot definition](configurations/starter-ocr/bot.json) · [Directory grants/resources](configurations/starter-ocr/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-ocr`.
- Workflow service resources: `workflow-group:starter-ocr`.
- Human agent execution resources: `agent:starter-ocr-analyst`, `agent:starter-ocr-reviewer`.
- Bound Agent Groups: `starter-ocr-agents`.
- Model inference resources: `model-group:starter-ocr-general-models`, `model-group:starter-ocr-local-ceiling`.
- Service/capability source grants to cover: `starter-ocr-processor-capability`, `starter-ocr-processor-service`, `starter-ocr-service`.
- Declared reachable model deployments: `starter-ocr-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-onboarding

[Bot instructions](configurations/starter-onboarding/README.md) · [Bot definition](configurations/starter-onboarding/bot.json) · [Directory grants/resources](configurations/starter-onboarding/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-onboarding`.
- Workflow service resources: `workflow-group:starter-onboarding`.
- Human agent execution resources: `agent:starter-onboarding-analyst`, `agent:starter-onboarding-reviewer`.
- Bound Agent Groups: `starter-onboarding-agents`.
- Model inference resources: `model-group:starter-onboarding-general-models`, `model-group:starter-onboarding-local-ceiling`.
- Service/capability source grants to cover: `starter-onboarding-processor-capability`, `starter-onboarding-processor-service`, `starter-onboarding-service`.
- Declared reachable model deployments: `starter-onboarding-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-support

[Bot instructions](configurations/starter-support/README.md) · [Bot definition](configurations/starter-support/bot.json) · [Directory grants/resources](configurations/starter-support/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-support`.
- Workflow service resources: `workflow-group:starter-support`.
- Human agent execution resources: `agent:starter-support-analyst`, `agent:starter-support-reviewer`.
- Bound Agent Groups: `starter-support-agents`.
- Model inference resources: `model-group:starter-support-general-models`, `model-group:starter-support-local-ceiling`.
- Service/capability source grants to cover: `starter-support-processor-capability`, `starter-support-processor-service`, `starter-support-service`.
- Declared reachable model deployments: `starter-support-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## starter-vlsic

[Bot instructions](configurations/starter-vlsic/README.md) · [Bot definition](configurations/starter-vlsic/bot.json) · [Directory grants/resources](configurations/starter-vlsic/referenced-config.json)

- Workflow execution/observation resource: `workflow:starter-vlsic`.
- Workflow service resources: `workflow-group:starter-vlsic`.
- Human agent execution resources: `agent:starter-vlsic-analyst`, `agent:starter-vlsic-reviewer`.
- Bound Agent Groups: `starter-vlsic-agents`.
- Model inference resources: `model-group:starter-vlsic-general-models`, `model-group:starter-vlsic-local-ceiling`.
- Service/capability source grants to cover: `starter-vlsic-processor-capability`, `starter-vlsic-processor-service`, `starter-vlsic-service`.
- Declared reachable model deployments: `starter-vlsic-local-lightweight → qwen3:4b`.
- Installation model secret references: `ollama-local-key`.
- Packages: `olo.business@0.1.0`.
- Tool IDs: `olo.business/process-intake`.
- Execution binding `business-processor-binding`: Tool Group `business-processor-tools`, Device Group `business-processor-hosts`, action(s) `document.process`.
- Graph file paths: None.

## tenant-incident-triage

[Bot instructions](configurations/tenant-incident-triage/README.md) · [Bot definition](configurations/tenant-incident-triage/bot.json) · [Directory grants/resources](configurations/tenant-incident-triage/referenced-config.json)

- Workflow execution/observation resource: `workflow:tenant-incident-triage`.
- Workflow service resources: `workflow-group:tenant-incident-triage`.
- Human agent execution resources: `agent:tenant-incident-triage-analyzer`, `agent:tenant-incident-triage-handover`.
- Bound Agent Groups: `tenant-tenant-incident-triage-analyzers`.
- Model inference resources: `model-group:tenant-incident-triage-general-models`, `model-group:tenant-incident-triage-local-ceiling`.
- Service/capability source grants to cover: `tenant-incident-triage-service`.
- Declared reachable model deployments: `tenant-incident-triage-local-lightweight → qwen3:0.6b`, `tenant-incident-triage-local-qlora → olo-qlora-hotfolder:e376fb40`, `tenant-incident-triage-premium-openrouter → openai/gpt-4.1-mini`.
- Installation model secret references: `ollama-local-key`, `openrouter-key`.
- Tool packages, tool-execution devices and file paths: none in this configuration.
- Trigger assignments: none.

## text-summary

[Bot instructions](configurations/text-summary/README.md) · [Bot definition](configurations/text-summary/bot.json) · [Directory grants/resources](configurations/text-summary/referenced-config.json)

- Workflow execution/observation resource: `workflow:text-summary`.
- Workflow service resources: `workflow-group:text-summary`.
- Human agent execution resources: `agent:text-summary-langchain-linux-agent`, `agent:text-summary-text-summarizer`.
- Bound Agent Groups: `text-summary-langchain-linux-agents`, `text-summary-summary-agents`.
- Model inference resources: `model-group:text-summary-general-models`, `model-group:text-summary-hotfolder-models`, `model-group:text-summary-local-ceiling`.
- Service/capability source grants to cover: `text-summary-configured-workflow-service`, `text-summary-langchain-linux-capability`, `text-summary-langchain-linux-service`.
- Declared reachable model deployments: `text-summary-local-lightweight → qwen3:0.6b`, `text-summary-local-qlora → olo-qlora-hotfolder:e376fb40`.
- Installation model secret references: `ollama-local-key`.
- Packages: `examples.hotfolder-watch@0.1.0`, `examples.hotfolder@0.1.0`.
- Tool IDs: `examples.hotfolder/move`, `examples.hotfolder/read_text`, `examples.hotfolder/write_text`.
- Execution binding `text-summary-langchain-linux-binding`: Tool Group `langchain-package-tools`, Device Group `text-summary-langchain-linux-devices`, action(s) `invoke`.
- Watcher `text-summary-watch`: Device Group(s) `text-summary-ReadAndWriteDeviceGroup`; configuration `{"folder":"text-summary/inbox","extension":".txt"}`.
- Graph file paths: `input path resolved from {"$path":"/message"}`, `text-summary/processed/source.txt`, `text-summary/summaries/result.json`.

## Configure and verify

Use [run/import guidance](../docs/help/run-bots.md), [model setup](../docs/help/models.md),
[device/file requirements](../docs/help/device.md) and the
[external API/Postman guide](../deploy/docker/quickstart/dev/externa-workflow-integration/postman/README.md).
Obtain actual published profile digests/generations, trigger UIDs and device IDs
from the destination. Review permissions again after changing a bot or role.

Regenerate this matrix with `python tools/workflows/bot_permissions.py`;
verify source agreement with `python tools/workflows/bot_permissions.py --check`.
