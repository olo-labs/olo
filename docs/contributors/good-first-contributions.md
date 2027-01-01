<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Make your first contribution

Choose one small task and finish it in one focused PR. Documentation corrections,
one pure tool handler and one text-only bot configuration are useful contributions.
You do not need to build the whole platform to begin a documentation edit.

## Choose your path

| Path | Your small change | Start here | Focused verification |
|---|---|---|---|
| Documentation | One paragraph, broken link or worked example in an existing guide | [Documentation tasks](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Adocumentation+label%3A%22good+first+issue%22) and the walkthrough below | `python tools/docs/check_links.py` |
| Python tool | One pure handler, its examples and tests in a separate module | [Python tool tasks](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Apython+label%3Atool-creation+label%3A%22good+first+issue%22), [Python SDK](../../tool-sdk/python-sdk/README.md) | `toolgate check <your-project-directory>` |
| Java tool | One annotated method and its tests in a separate module | [Java tool tasks](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Ajava+label%3Atool-creation+label%3A%22good+first+issue%22), [SDK guide](../../TOOL-SDK-GUIDE.md) | `toolgate check <your-project-directory>` |
| Text-only bot | One copied configuration, prompt and synthetic samples | [Bot tasks](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3Abot-creation+label%3A%22good+first+issue%22), [bot authoring](../help/author-bots.md) | `python bot/build.py --configuration YOUR-CONFIGURATION --output build/my-first-bot` |

Replace command placeholders with your own module/configuration name. The tool
paths need the SDK and shared CLI setup in their guides. A bot bundle build
checks packaging; model readiness, import, publication and a real run are
separate checks. Record what you actually executed.

The [copyable starter PR #505](https://github.com/olo-labs/olo/pull/505)
provides independent Python/Java tools and a text-only bot. Its
[pinned walkthrough](https://github.com/olo-labs/olo/blob/b16c5205fab22e99ffb6bbb8af1c8f6116645a62/examples/community-starters/README.md)
can be read before the PR merges. It is a reference to copy, not a prerequisite
PR to stack your work on. Keep your own change based on current main.

## Ten places to start

These are a short selection from the
[full beginner backlog](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
Open the issue to check its current state, assignee, comments and linked PRs
before choosing it. A listed task may already have been claimed or completed.

| Path | Task | Scope |
|---|---|---|
| Docs | [#455: correct the SDK language table](https://github.com/olo-labs/olo/issues/455) | One table row |
| Docs | [#456: repair the Insights report self-link](https://github.com/olo-labs/olo/issues/456) | One link and its explanation |
| Docs / Python | [#460: explain one ToolHarness assertion](https://github.com/olo-labs/olo/issues/460) | One annotated example |
| Docs / Java | [#461: explain one ToolHarness assertion](https://github.com/olo-labs/olo/issues/461) | One annotated example |
| Python | [#355: count words](https://github.com/olo-labs/olo/issues/355) | One in-memory handler and tests |
| Python | [#357: normalize whitespace](https://github.com/olo-labs/olo/issues/357) | One in-memory handler and tests |
| Java | [#356: deduplicate lines](https://github.com/olo-labs/olo/issues/356) | One in-memory handler and tests |
| Java | [#358: create an ASCII slug](https://github.com/olo-labs/olo/issues/358) | One in-memory handler and tests |
| Bot | [#405: organize meeting actions](https://github.com/olo-labs/olo/issues/405) | One text-only configuration |
| Bot | [#406: separate decisions from discussion](https://github.com/olo-labs/olo/issues/406) | One text-only configuration |

A well-scoped first PR fixes the one row in #455 and reports its source/link
checks. A separate tool PR implements one requested transformation with its
normal, boundary and invalid-input tests. A new framework, external integration,
website or unrelated cleanup belongs in separate work.

## Check availability and ask for help

Read the issue's acceptance checklist and existing discussion. If someone is
actively working on it, coordinate there or choose another task. Otherwise,
leave a short comment such as: “I'd like to work on this. I plan to update the
named paragraph and run the documentation checks.” Do not assume the issue is
reserved permanently by an old comment; ask when its status is unclear.

Ask a specific question in the issue, including the step you tried and a
sanitized error. Use [Discussions](https://github.com/olo-labs/olo/discussions)
for broader setup/use-case questions and [Support](../../SUPPORT.md) for what
to include in a report. Never attach credentials, private prompts or user files.
Report suspected vulnerabilities through [Security](../../SECURITY.md).
Discuss large or security-boundary changes before implementation.

## Your first documentation PR, step by step

This exercise uses #455 as an example: check that it is still open and available
first. If it is complete, use another one-file documentation task and substitute
its file, branch name and issue number. The commands below do not make the edit
for you.

```mermaid
flowchart LR
    accTitle: Your first contribution
    accDescr: Choose a task, fork and branch, edit one passage, preview and check it, commit and push, then open a pull request and respond to review.
    choose["Choose one available task"] --> fork["Fork and create a branch"]
    fork --> edit["Edit one passage"]
    edit --> check["Preview and run focused checks"]
    check --> commit["Commit and push"]
    commit --> review["Open PR and respond to review"]
```

### 1. Fork and create a branch

You need Git, an editor with Markdown preview and Python 3.12+ for the checks.
In a fresh clone, no Docker, model, tool upload or running OLO installation is
needed for this prose-only exercise; if you commit from an existing checkout
with installed Git hooks, see step 4.

Open [olo-toolgate](https://github.com/olo-labs/olo), select **Fork**,
and create a fork under your GitHub account. Copy your fork's HTTPS clone URL
from **Code**. Replace `YOUR-USERNAME` below before running these commands in
PowerShell or a POSIX shell:

```sh
git clone https://github.com/YOUR-USERNAME/olo.git
cd olo
git switch -c codex/docs-sdk-language-table
```

If you already have a clone, preserve existing changes, update your branch from
the repository's current main, then create a new branch. Do not discard work or
push directly to main to follow this exercise.

### 2. Edit one passage

Open `TOOL-SDK-GUIDE.md` and find the `--lang` row in the project-options table.
Compare it with the implemented [Python SDK](../../tool-sdk/python-sdk/README.md)
and the surrounding Java/Python instructions. Correct only the outdated row
and its supporting link. Keep specified-but-unimplemented SDKs clearly separate.

Use your editor's Markdown preview and open the changed link. Do not rewrite
the whole guide, regenerate release notes or add a runtime feature.

### 3. Run the focused checks

From the repository root, in either shell:

```sh
python -m unittest discover -s tests/ci -p test_docs_link_checker.py -v
python tools/docs/check_links.py
git diff --check
git diff -- TOOL-SDK-GUIDE.md
```

The first two commands exercise the link checker and check repository-relative
Markdown links. They do not start OLO or establish runtime correctness. If a
check fails, read its filename/error and ask in the issue if needed. State an
unrelated failure explicitly rather than removing a check or claiming success.
Follow [verification requirements](../testing/README.md) and the issue's own
acceptance criteria; focused checks do not replace required component/CI gates.

### 4. Commit and push your change

The focused prose and link checks in step 3 need only Git and Python. They do not
run the repository's Git hooks or replace the full repository gate.

A checkout where `npm ci` installed the repository hooks (or where you ran
`npm run hooks:install`) runs those hooks on `git commit`. Those hooks need
Docker and the browser tooling listed under
[Before committing](../development/foundation.md#before-committing) in the
foundation guide; on Windows they also run the browser proof in the Playwright
Linux container. A fresh clone for this exercise has no hooks installed until
you run `npm ci`, so the lightweight path above needs none of this tooling.
Install the foundation guide's prerequisites when a hook reports missing
tooling in an existing development checkout.

Ensure Git uses your own name and GitHub-associated email. If Git asks for
identity setup, configure your own identity before retrying; do not copy a
maintainer's name. Stage just the intended file:

```sh
git add TOOL-SDK-GUIDE.md
git diff --cached
git commit -m "docs: correct supported SDK language options"
git push -u origin codex/docs-sdk-language-table
```

Inspect the staged diff before committing so local files and unrelated work are
not included. Ordinary fixes do not require a contributor YAML fragment.

### 5. Open your PR and respond to review

Use GitHub's **Compare & pull request** link after pushing, or select **Pull
requests > New pull request > compare across forks**. Set the base repository
to `olo-labs/olo`, base branch `main`, and compare branch to your fork's
new branch. Verify the diff contains only your intended change, fill in the
repository's PR template and select **Create pull request** when it is ready.

Explain the problem and resulting behavior in one or two sentences. Add
`Fixes #455` only when your PR meets that issue's acceptance criteria. List the
exact checks you ran, their results and checks not run; do not check the full
repository gate box unless you executed it successfully.

In your fork, open **Actions** and enable workflows once. Push a branch containing
`.github/workflows/fork-ci.yml` to start **Contributor CI** in your fork. Open
**Actions > Contributor CI** there to see the result. For an older branch, merge
the latest upstream `main` into it before pushing.

Open the **Checks** tab and select **PR contribution policy / contribution-policy**
to see the failed step and its log. This check runs when a PR opens or receives
new commits, including PRs from forks. It checks source license headers, npm
licenses, obvious secrets, attribution, generated release notes, and Markdown
links. Keep the copyright and SPDX comments when copying the release-note
sample. If your bot changes the generated permission guide, run
`python tools/workflows/bot_permissions.py` and commit the updated
`bot/PERMISSIONS.md`. The job also runs the same regression tests as
CI preflight, including the bot Quickstart catalog and wrappers. Fix the path
or configuration named in the log and push to the same branch to run it again.

CodeRabbit reviews draft and ready PRs targeting the default branch. It checks
new changes when you push to the PR branch, subject to its review limits.
Read the feedback in the PR conversation and reply on the relevant thread.

Respond to review questions in the PR. Make requested edits locally, rerun the
affected checks, commit and push to the same branch; the PR updates automatically.
You do not need to open another PR for each review correction. A merge requires
maintainer review and the applicable checks. If you need help before completion,
say which step is blocking you. Draft PRs are welcome under
[CONTRIBUTING](../../CONTRIBUTING.md): use the arrow beside **Create pull request**
and choose **Create draft pull request** when you want feedback before review.

## Credit and your next contribution

Use your own Git identity and PR so your work has its actual author attached.
Contributor release-note fragments are [optional](../../.changes/README.md);
if adding one, use your own name and the current collection instructions.
Do not edit generated `RELEASE-NOTES.md` files. Opening a PR does not guarantee
acceptance or a merge.

After one small change, try another example/test or a narrowly scoped
[help-wanted task](https://github.com/olo-labs/olo/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22).
Documentation, testing and runnable examples count as contributions alongside
application code.

## For maintainers reviewing newcomer work

Keep the starter selection useful: replace closed or expanded tasks, check
that a `good first issue` has concrete files and acceptance criteria, and split
work that grows beyond one small module. Avoid duplicates and identify active
work so newcomers do not unknowingly repeat it.

Acknowledge first PRs, explain requested changes with a concrete example, and
help distinguish environment blockers from defects. Thank the actual author
when their change merges and suggest an appropriate next task. Use current
contributor-credit policy without inventing attribution or promising response
times the project cannot sustain.
