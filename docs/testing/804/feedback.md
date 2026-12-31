<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->

# Manual Testing Feedback: About Page (#804)

## Test Environment
- **Ticket:** #804 — Manual testing: Install OLO and review the About page
- **Page / Route:** About (`/console/#about`)
- **Date:** 2026-12-31
- **OS:** Windows
- **Browser / Version:** Google Chrome (`159.0.8154.113 (Official Build) (64-bit)`)
- **Viewport Sizes:**
  - Desktop: `1920 × 1080` (`snapshot.png`)
  - Narrow: `393 × 852` (Chrome DevTools, iPhone 16 preset) (`snapshot-narrow.png`)
- **Repository Revision:** `c4a8764f`
- **Displayed Application Version:** `3.0.0-dev.97`
- **Displayed Build:** `97`
- **Displayed License:** `OLO Labs · Licensed under Apache-2.0`
- **Docker Image Digests:**
  - `ololab/olo-toolgate-quickstart:dev`: `sha256:2dccfb728f7d46b20db3d1761b7ba69b9c7d102ccb171b38d6b8bd8244c8059f`
  - `ololab/olo-toolgate-device:dev`: `sha256:9911311ac6fc3a2d1671aac73e758f32bdfd947742ec7740e2a50823061b9e23`
  - `ololab/olo-toolgate-langgraph-runtime:dev`: `sha256:5fdc0df5e5137996bccadb1493de8e718e7cc978b628c392bd4fe537e19e9843`

## Installation & Startup
- **Commands Used:**
  ```powershell
  cd deploy\docker\quickstart\dev
  .\start.bat
  ```
- **Choices Selected:** `0` (None) for bots, `n` for Ollama, `n` for observability collector.
- **Startup Result:** Passed (`157.265 seconds`; all containers up and `quickstart-1` healthy).
- **Console URL:** `http://127.0.0.1:18090/console/`
- **Login Result:** Passed using locally generated `admin` credentials (credentials omitted).

## Page Checks

| Check | Expected | Observed | Result |
| --- | --- | --- | --- |
| Open About from bottom of sidebar | Navigates to `/console/#about` | Navigated cleanly to `/console/#about` | Pass |
| OLO identification displayed | Displays OLO branding/description | Displays `OLO Admin Portal`, `About OLO`, and description (`OLO Orchestration builds and runs bots. OLO ToolGate governs tools, devices and access.`) | Pass |
| Version displayed | Exact version shown | `3.0.0-dev.97` (also `v3.0.0-dev.97` in sidebar footer) | Pass |
| Build displayed | Build value shown | `97` | Pass |
| License information displayed | License shown | `OLO Labs · Licensed under Apache-2.0` | Pass |
| Readable at narrower browser width | Text remains readable without critical loss | Readable at `393 × 852`; however, the left sidebar remains open and wraps `Administration` to `Administrati` / `on` | Pass |

## Observations
- **What worked:** Desktop layout is crisp, clear, and easy to scan. All required fields (identification, version, build, license) are immediately visible.
- **Usability / Narrow Viewport:** At `393 × 852`, the expanded left sidebar leaves limited horizontal room for the About content and causes the `Administration` menu item to wrap mid-word (`Administrati` / `on`). A collapsible sidebar/drawer at narrow widths would improve mobile readability.
- **Limitations / Unexecuted Checks:** This review covers only the manual About page visual/content check in the published quickstart Docker image. No runtime bot execution, security testing, or end-to-end tests were performed.

## Screenshots
- Desktop view:
  ![About page desktop view](snapshot.png)
- Narrow view (`393 × 852`):
  ![About page narrow view](snapshot-narrow.png)

## Related Defects / Enhancements
- No defects or enhancements were found blocking this check. (The narrow-width sidebar wrapping note above is recorded as a minor usability observation.)