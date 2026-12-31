<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Changelog section

Return the lines under one exact level-two heading until the next level-two heading.

The Java package exports `examples.community.changelog.section/changelog_section` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "## Added\nNew tool\n## Fixed\nBug", "heading": "Added"}` | `{"text": "New tool"}` |

The heading match is exact, blank lines at the section edges are trimmed and inner blank lines
are kept. A missing or duplicated level-two heading is refused. Full Markdown parsing is outside
this sample.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/changelog-section-0.1.0.olotool
```

To trace the example, set a breakpoint in `changelogSection` in [the handler](src/main/java/examples/community/changelog/section/ChangelogSectionTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/changelog/section/ChangelogSectionToolsTest.java), inspect the arguments and continue to the output assertion.
