# OLO images, slideshows and videos

These demonstrations show a configured development installation. Imported bots,
sample grants and model settings are not fresh-install defaults. Captures and
collector traces are illustrations, not production or security certification.

The root README leads with the [tools and access](console-tools-tour.gif)
slideshow and also embeds [bot execution](orchestration-flow.gif) and
[device operation](device-flow.gif). Additional media belongs here.

## Illustrated capability guides

Each guide pairs screenshots with an explanation and links to the maintained
setup/API instructions.

| Capability | Screenshot-rich guide |
|---|---|
| Bot bundles, manual runs, models and agents | [Bots, models and execution](bots-and-models.md) |
| Enrollment, groups, package delivery and trigger assignments | [Devices, packages and triggers](devices-and-packages.md) |
| Tools, MCP servers, workload identities, grants and policy | [Tools and runtime access](tools-and-access.md) |
| Requests, configuration review, outcomes and audit | [Review and audit evidence](audit-and-approvals.md) |
| Users, teams, roles, settings, backup and vault | [Workspace administration](administration.md) |
| Workflow/cloud traces and collector dashboards | [Monitoring screenshots](../help/observability.md#screenshots) |
| Tenant analytics and Operator Insights charts | [Performance screenshots](../operations/performance.md#screenshots) |

## Flagship demo and social preview

[Watch the 30-second demo](flagship-demo.mp4) · [Poster](flagship-demo-poster.png) ·
[Captions](flagship-demo.vtt) · [Social preview image](social-preview.png)

The silent, captioned clip tells one story: provide incident context, follow
two-agent execution, then review the generated summary and triage. It uses the
unaltered `multiagent-input.jpg`, `multiagent-running.jpg` and
`multiagent-output.jpg` captures from the
[November development run](olo-2026-11/README.md). The renderer verifies their
checksums against [the capture inventory](screenshots.json). This is an edited
slideshow, not a continuous recording or a newly executed acceptance test.
The model output needs human review; no remediation, tool effects or independent
approval interaction is shown.

Transcript:

- **0–4 seconds:** Two agents. One incident handover. Open-source, self-hosted AI orchestration.
- **4–11 seconds:** Start with an incident. Provide the context your published bot needs.
- **11–17 seconds:** Follow the run. Watch runtime-reported agent progress in the console.
- **17–25 seconds:** Review the handover. Read the generated summary and triage. Human review is required.
- **25–30 seconds:** Try OLO at `ololabs.org/demos`. Like what you see? Star OLO on GitHub.

Rebuild the clip and poster with Python and `imageio-ffmpeg` installed:

```sh
python tools/docs/build_flagship_demo.py
```

The renderer needs Segoe UI (Windows) or DejaVu Sans (Linux), creates a 1280 × 720
H.264 MP4 at 24 fps with no audio, and decodes the finished file to check encoding
integrity. Temporary segments stay under ignored `build/media`.

The 1280 × 640 PNG social preview is an AI-generated brand illustration using
the existing OLO logo as a reference; it is not a console capture. Its copy is
“Build AI bots. Govern tool access.” with “Open source. Self hosted.” and the
project website. To activate it, upload `social-preview.png` in the GitHub
repository's **Settings → General → Social preview → Edit**. Committing this
file alone does not change GitHub's repository preview.

## Overview video

[Watch the overview](toolgate-overview.mp4) · [GIF preview](toolgate-overview.gif) ·
[Poster](toolgate-overview.png) · [Captions](toolgate-overview.vtt)

This silent captioned explainer uses diagrams; it is not a live installation recording.

[![Overview video poster](toolgate-overview.png)](toolgate-overview.mp4)

![Animated overview preview](toolgate-overview.gif)

## Console and monitoring slideshows

- [Bot input, execution and result](orchestration-flow.gif)
- [Devices and package delivery](device-flow.gif)
- [Tools and access](console-tools-tour.gif)
- [Audit and approvals](audit-flow.gif)
- [Administration](console-administration.gif)
- [Langfuse, LangSmith and Phoenix views](monitoring-flow.gif)

Use [monitoring setup](../help/observability.md) for actual destination configuration
and [performance guidance](../operations/performance.md) for measurement scope.

## Capture sources and rebuild

[Tour steps](TOURS.md), [source inventory](screenshots.json),
[capture scope](capture-status.json) and [source captures](olo-2026-11/README.md)
describe the available frames. Monitoring views show structural observations;
absence of prompt/content or cost fields does not imply missing execution.

With Python, Pillow and imageio-ffmpeg installed:

```sh
python tools/docs/render_overview.py
python tools/docs/build_console_tours.py
```

The generators verify their input inventories and source checksums. Keep source
frames unmodified; captions/scaling belong in generated media. Runtime credentials
and local user state are never media inputs.

[Back to OLO capabilities](../../README.md#what-olo-supports)
