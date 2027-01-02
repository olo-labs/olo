<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Become an OLO tester

Help improve OLO by reviewing one page, taking a screenshot and sharing what
worked or confused you. No application coding is required. You can install
with one Docker command and submit through GitHub without cloning the repository.

[Join the manual-testing discussion](https://github.com/olo-labs/olo/discussions/892)
to introduce yourself, ask setup questions and find the invitation to participate.
Claim a page in its testing ticket so other contributors can see who is working on it.

## 1. Choose one testing ticket

Browse [open manual-testing tickets](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Atesting+%22Manual+testing%22+in%3Atitle)
or [unassigned beginner testing tickets](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Atesting+label%3A%22good+first+issue%22+no%3Aassignee+%22Manual+testing%22+in%3Atitle).
For example, look at [Users #844](https://github.com/olo-labs/olo/issues/844),
[Teams #845](https://github.com/olo-labs/olo/issues/845) or
[Tool builder #878](https://github.com/olo-labs/olo/issues/878).
Check their current state, comments, assignees and linked PRs before choosing;
these examples may already be taken or completed.

Take only one manual-testing ticket per person, as requested in these tickets.
Comment: “I'd like to test this page on [OS/browser].” Read its page checks and
acceptance criteria first. Operator Insights has separate operator-certificate
setup; choose a beginner console ticket for this walkthrough.

## 2. Start a test installation

### Test in a disposable Codespace

[**Create an OLO tester Codespace**](https://codespaces.new/olo-labs/olo?devcontainer_path=.devcontainer%2Ftester%2Fdevcontainer.json).
Check that **Dev container configuration** is **OLO tester**
(`.devcontainer/tester/devcontainer.json`), then select **Create codespace**.
If the link does not preselect it, use **Code → Codespaces → … → New with
options** on the repository and choose that configuration. You need a GitHub
account with Codespaces access and available quota; compute and retained storage
count toward that account's or sponsoring organization's allowance.

The tester profile uses Docker-in-Docker in a privileged development container
and runs the existing standalone tester launcher against published
`ololab/olo-toolgate-quickstart:dev`. Use a trusted checkout. It does not install
application development toolchains or compile the selected branch. To test
application changes in a PR, use the source-building contributor configuration
in the [development guide](../development/README.md) instead.

First setup downloads the development container and application image and can
take several minutes. The lifecycle command waits for Docker health readiness;
on attachment it opens the exact `/console/` path through the Codespaces browser
helper. A popup/browser-helper failure leaves a clickable console URL. GitHub
still opens its web editor during setup; there is no editor-free creation flow.
If needed, open **Ports → 8080 → Open in Browser**, then append `/console/`.
Keep its visibility **Private**; do not expose the Admin console publicly.
The HTTPS API port is not automatically forwarded.

Sign in as `admin`. In the Codespaces terminal, read the generated initial
password privately:

```sh
docker exec olo-tester cat /data/bootstrap-password
```

After changing it, use your current password. Never share credential output.
Open **About**, record the actual **Version** and **Build**, and continue with
the page checks below. This is the single-container console: no LangGraph,
enrolled Device, model or sample bots are configured. Bot runs, package deployment
and device execution require the [full installation](../../deploy/docker/quickstart/dev/README.md).
A healthy installation is not a completed page test.

Stopping and resuming the same Codespace reuses its matching `olo-tester`
container and `olo-tester-data` volume without resetting data or updating its
image. `dev` is mutable; this profile tests the image recorded in **About**,
not necessarily the selected Git revision. Failed startup preserves existing
state and stops readiness. Inspect the lifecycle error and sanitized diagnostics;
after resolving it, retry explicitly:

```sh
sh tools/testing/start-olo-tester.sh --http-port 8080 --https-port 8443 --no-browser
sh .devcontainer/tester/open-console.sh
```

#### Destroy the tester instance

1. Save screenshots, the tested version/build and sanitized feedback outside the
   Codespace, for example in the testing issue. Never save passwords in feedback.
2. Open [Your Codespaces](https://github.com/codespaces). Identify this instance
   by repository, branch and the Codespace name shown in the editor. If there
   are several, check the instance name before deleting.
3. Select its **… → Delete** action and confirm. This discards its workspace,
   test database and credentials; they cannot be recovered by resuming it.
4. Confirm that the instance no longer appears in your Codespaces list. A new
   test session should create a new **OLO tester** instance.

Closing the console/editor tab does not destroy the Codespace. **Stop codespace**
stops compute but retains storage. In your
[Codespaces settings](https://github.com/settings/codespaces), choose a short
idle timeout and retention period as a cleanup fallback; these are account or
organization policies, not enforced by this repository. A retention period of
zero deletes stopped/timed-out instances, so save feedback before stopping.
See GitHub's [deletion guide](https://docs.github.com/en/codespaces/developing-in-a-codespace/deleting-a-codespace)
and [retention settings](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces).
Removing a Docker container alone does not delete the Codespace or its storage.

### Install with one file or Docker command

**Prefer a browser with no local installation?** Use
[Test in GitHub Codespaces](../development/README.md#test-in-github-codespaces).
It builds the selected branch and starts the full contributor stack automatically;
the guide covers PR selection, console sign-in and stopping the environment.
GitHub Codespaces access and quota are required.

Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/)
on Windows/macOS, or Docker Engine on Linux. Use Linux containers and allow
network access for the image download. Have at least 2 CPU cores and 1536 MiB
available to the container, plus space for the image and persistent data.

**Prefer one downloaded file on Windows?** Open
[`start-olo-tester.ps1`](../../tools/testing/start-olo-tester.ps1), select
**Download raw file**, save it in Downloads, and run this from that folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-olo-tester.ps1
```

The file uses only Docker: it checks the Linux engine, starts the container,
waits for its health check and opens the console. It displays the command to
read your password privately rather than printing the password itself.
The execution-policy option applies only to this PowerShell process. No other
repository files are needed. Rerunning the file resumes its matching installation;
it refuses to replace a different container or reset stored data. To choose
unused ports, append `-HttpPort 18091 -HttpsPort 18451`. Append `-NoBrowser` to
open the printed URL yourself. This convenience script needs Windows PowerShell
5.1+; the direct Docker command below also works without PowerShell.

**Linux or macOS:** Open
[`start-olo-tester.sh`](../../tools/testing/start-olo-tester.sh), select
**Download raw file**, save it in Downloads, and run this from that folder:

```sh
sh start-olo-tester.sh
```

This single file checks Docker, starts/resumes the matching installation, waits
for readiness and opens the console when a desktop browser launcher is available.
No Python, Git checkout or other repository file is needed. For unused ports,
append `--http-port 18091 --https-port 18451`; append `--no-browser` to open the
printed URL yourself. On Linux, use an account already authorized to use Docker.
For either script, keep using the same container/volume and port choices when
resuming; a mismatch is reported without replacing the installation.

**Direct Docker alternative:** Paste this **single line** into PowerShell on
Windows or a terminal on Linux/macOS:

```sh
docker run -d --name olo-tester --pull always --label io.ololabs.manual-testing=true --read-only --cap-drop ALL --security-opt no-new-privileges:true --tmpfs /tmp:rw,noexec,nosuid,size=128m,uid=65532,gid=65532 --memory 1536m --cpus 2 --stop-timeout 35 -p 127.0.0.1:18090:8080 -p 127.0.0.1:18450:8443 -v olo-tester-data:/data ololab/olo-toolgate-quickstart:dev
```

This downloads the published Quickstart image and starts a local, single-node
console with persistent data in the Docker volume `olo-tester-data`. It needs
no Git checkout, host Java/Node/Python, model account or Docker socket mount.
It is the [standalone Quickstart](../deployment/quickstart.md), with no separate
LangGraph runtime or enrolled Device container. Page inspection and honest empty
states are the scope here; bot runs, package deployment and device execution
need their [full installation setup](../../deploy/docker/quickstart/dev/README.md).
If a ticket needs that setup, report the limitation or follow its instructions.

The `dev` image tag changes. Record the actual version and image used below;
downloading an image or starting a container does not establish a passing test.
This command binds both ports to your own computer. It is a local evaluation
installation; see [production requirements](../deployment/production.md) for
other deployments.

Wait for startup. This command prints `starting`, `healthy` or `unhealthy`:

```sh
docker inspect --format '{{.State.Health.Status}}' olo-tester
```

When healthy, open [the console](http://127.0.0.1:18090/console/). Sign in as
`admin`; read your generated initial password privately with:

```sh
docker exec olo-tester cat /data/bootstrap-password
```

Do not include that output in screenshots, issues or feedback. Use your current
password after changing it; restarting does not reset it.

| If you see | What to do |
|---|---|
| Docker cannot connect | Start Docker and confirm its Linux engine is running. |
| Container name already exists | Resume your existing test installation with `docker start olo-tester`. |
| Host port already in use | Choose unused host ports in both `-p` arguments before creating the container; use your chosen HTTP port in the console URL. |
| Image download fails | Check registry/network access and report the actual error; no source build is needed. |
| Startup stays unhealthy | Inspect `docker logs --tail 100 olo-tester` privately, then report a sanitized error and image identity. Do not share raw logs. |
| Existing data is unsupported | Preserve it and report the error; the current breaking build does not convert or delete unsupported stores. |

For later sessions, `docker stop olo-tester` stops the container and retains
data; `docker start olo-tester` resumes it. Running the installation command
again does not update an existing container. Image changes and recovery follow
the [Quickstart operating guide](../deployment/quickstart.md).

## 3. Review the page and capture your version

Open **About** at the bottom of the sidebar (`/console/#about`). Copy the full
**Version** value, including any prerelease suffix. Record **Build** separately.
For a sign-in-page ticket, collect these after checking login.

The [completed About submission #804](https://github.com/olo-labs/olo/issues/804)
recorded Version `3.0.0-dev.97` and Build `97`. That is an example from an earlier
run, not a promise about today's image. If your About screen displays that
Version, a submission for ticket #844 would use:

```text
docs/testing/manual-testing/3.0.0-dev.97/844/
  snapshot.png
  feedback.md
```

The general pattern is `docs/testing/manual-testing/<version>/<issue-number>/`.
Replace both placeholders; do not create literal angle-bracket directories or
use the Build number alone. Record the image ID and registry digest, when present:

```sh
docker inspect --format '{{.Config.Image}} {{.Image}}' olo-tester
```

Use the returned `sha256:...` image ID in this next command instead of `IMAGE_ID`:

```sh
docker image inspect IMAGE_ID --format '{{json .RepoDigests}}'
```

Now open your ticket's page. Perform only its named checks, including a narrower
browser width and keyboard navigation where requested. Empty lists and unavailable
dependencies are useful observations. Record pass, fail, blocked or not tested
for each check. Inspect forms without saving and close them with **Cancel**.
Do not grant access, reveal secrets, publish configuration, activate a kill switch,
restore data or execute a tool to populate a screenshot. Never replay an uncertain
effect. If the page is missing or access is denied, record that rather than
changing permissions to bypass it.

Capture at least one real screenshot as `snapshot.png` or `snapshot.jpg`.
Additional images such as `snapshot-narrow.png` are welcome. Use your own local
installation and synthetic data. Review images for passwords, tokens, personal
details and sensitive host/device identifiers before uploading. A screenshot
review covers only the checks you actually performed, not runtime, security or
end-to-end qualification.

## 4. Copy the feedback template

Save this as `feedback.md` beside your screenshot. Replace every placeholder,
add one row per actual check, and remove instructions that do not apply.

````markdown
<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Manual testing feedback: PAGE (#ISSUE)

## Environment

- Ticket: ISSUE_URL
- Page and route: PAGE, /console/#ROUTE
- Test date: YYYY-MM-DD
- OS: OS_AND_VERSION
- Browser: BROWSER_AND_VERSION
- Viewports: DESKTOP_SIZE; NARROW_SIZE
- About Version: EXACT_VERSION
- About Build: EXACT_BUILD_OR_NOT_DISPLAYED
- Container image reference and ID: IMAGE_REFERENCE; IMAGE_ID
- Registry digest: DIGEST_OR_UNAVAILABLE
- Installation: direct Docker command from the tester guide
- Launcher/source revision: not applicable (published image, no source checkout)
- Startup/login: ACTUAL_RESULT

## Checks performed

| Check / action | Expected | Observed | Result |
|---|---|---|---|
| SPECIFIC_ACTION | EXPECTED_BEHAVIOR | WHAT_ACTUALLY_HAPPENED | Pass / Fail / Blocked / Not tested |

## Feedback and limitations

- What worked: YOUR_OBSERVATIONS
- What was confusing or inaccessible: YOUR_OBSERVATIONS_OR_NONE
- Checks not performed and why: CHECKS_AND_REASONS
- Missing services/data or other limitations: DETAILS_OR_NONE
- This submission covers only the manual page checks recorded above.

## Screenshots

![PAGE in my local installation](snapshot.png)

## Related reports

- Bug/Enhancement issue URLs, or: No defects or enhancements found in these checks.

## PR verification

- Markdown and screenshot preview: ACTUAL_RESULT
- Commands/CI checks run and results: ACTUAL_COMMANDS_AND_RESULTS
- Checks not run: LIST_AND_REASON
````

If you used a different installation command, record that exact command without
credentials. Use `snapshot.jpg` in the image link if that is your file format.
Do not invent a failure to complete the template. Search for an existing report
before opening a [Bug report](https://github.com/olo-labs/olo/issues/new?template=bug.yml)
or [Enhancement request](https://github.com/olo-labs/olo/issues/new?template=feature.yml).
Link related reports both here and in your testing ticket. For a suspected
vulnerability, use [private security reporting](../../SECURITY.md).

## 5. Submit through GitHub

You need a GitHub account, but no local checkout to submit:

1. [Fork OLO](https://github.com/olo-labs/olo/fork). In your fork, create a branch
   from current `main`, such as `manual-testing-844` with your own issue number.
2. Use **Add file → Create new file**. Enter the complete versioned path ending
   in `feedback.md`, paste your filled template and commit it to that branch.
3. Open that new folder, then **Add file → Upload files** to add your screenshot(s).
   Keep only this ticket's evidence in the PR. Do not upload container data,
   credentials, `.env` files, private configuration or raw logs.
4. Preview `feedback.md` and confirm every screenshot and issue link opens.
5. Open a PR from your branch to `olo-labs/olo`, base `main`. Fill in the
   [PR template](../../.github/PULL_REQUEST_TEMPLATE.md), link your testing ticket,
   and summarize the page, version and observations. Use `Fixes #ISSUE` only
   when its acceptance criteria are met. Respond to review on the same PR.

Follow [CONTRIBUTING](../../CONTRIBUTING.md), the
[documentation verification requirements](../contributors/documentation-guide.md)
and your ticket's acceptance criteria. With a browser-only submission, state
“Local documentation commands not run; submitted through GitHub” and report CI
results separately. Do not mark `make docs`, `make check` or any other check as
passed unless it actually ran successfully. Required repository checks still apply.
For a local Git submission instead, use the
[fork-to-PR walkthrough](../contributors/good-first-contributions.md#your-first-documentation-pr-step-by-step).

## Example submission and help

Read [#804's submitted feedback and screenshots](https://github.com/olo-labs/olo/blob/17848416/docs/testing/804/feedback.md)
for a real example of environment details, expected/observed checks and screenshot
links. Its historical folder predates the versioned layout; follow the new folder
pattern above for your submission. Copy the structure, not somebody else's
results, screenshots or attribution.

For installation trouble, comment on your testing ticket with the command,
sanitized error, OS and image identity. You can report a blocker before preparing
a PR. See [Support](../../SUPPORT.md) for other questions.
