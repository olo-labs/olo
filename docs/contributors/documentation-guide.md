# Documentation contributions

Keep one maintained guide per topic and link it from the [documentation home](../README.md).

- Describe current behavior, prerequisites, commands, failure handling and limits.
  Check names/defaults against source, schemas and tests.
- Keep genuinely unfinished proposals and acceptance tasks only in `docs/plans/`.
  Remove implemented tasks; do not retain progress percentages, delivery diaries,
  used prompts, dated test inventories or superseded architecture copies.
- Review trust, cryptography, persistence and public-contract changes in an issue.
  Update the owning architecture/operator guide with the implementation.
- Consolidate duplicate pages and repair incoming links, release asset paths
  and documentation tests when moving or deleting files.
- Preserve license notices, generated release snapshots and immutable fixtures
  consumed by tooling. Git history retains earlier designs and release changes.
- Keep secrets out of examples. Use relative links and current executable commands.
- Use absolute documentation URLs in the changelog: release tooling embeds it
  unchanged in both root and language-package release notes. Check freshly
  rendered notes at each destination, not just the tracked release snapshots.
- Record actual checks in PRs/CI artifacts; keep generated evidence under ignored
  build output. A local demo or structural check is not production qualification.
- Run `make docs` after changing documentation (see [`tools/dev/docs-check.sh`](../../tools/dev/docs-check.sh), the script behind it). If Make is unavailable, for
  example on Windows, run the link checker tests and the link check from the
  repository root.

  ```sh
  python -m unittest discover -s tests/ci -p test_docs_link_checker.py -v
  python tools/docs/check_links.py
  ```

  These commands omit the separate check for required files in `make docs`.
  The link checker treats consecutive spaces and tabs in Markdown reference
  labels as a single space when matching links to their definitions.

For a first one-file edit, follow the [fork-to-PR walkthrough](good-first-contributions.md#your-first-documentation-pr-step-by-step).
Use Mermaid fenced blocks for flow diagrams in maintained Markdown; keep commands,
sample payloads and directory layouts in their appropriate code blocks. Preview
changed diagrams as well as prose. Rendering a diagram verifies its presentation,
not the runtime behavior it describes.

Report checks precisely in your PR. For example, the following is an illustrative
record for a prose-only edit, not evidence of an executed test:

| Check | Result to record |
|---|---|
| `python tools/docs/check_links.py` | Passed only if actually executed with exit code zero; otherwise include the failure or say not run |
| Runtime / E2E | Not run for this prose-only edit; no runtime behavior changed |

The root README leads with the tools and access slideshow and includes bot
execution and device operation slideshows. Put additional images/videos in [media documentation](../media/README.md).
Keep detailed performance and monitoring guidance in their dedicated guides.
