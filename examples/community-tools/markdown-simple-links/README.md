<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Extract simple Markdown links

`examples.community.markdown.simple-links/markdown_simple_links` (version `0.1.0`)

Extract single-line HTTPS links in order, including duplicates. Ignore images, plain URLs and nested syntax. No URL is fetched.
Inputs over 64 KiB and results over 1,000 items return `INVALID_ARGUMENT`.

Input: `{"text":"Read [Guide](https://example.com/guide)."}`

Output: `{"links":[{"label":"Guide","url":"https://example.com/guide"}]}`

With JDK 21 and the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run from this directory:

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/markdown-simple-links-0.1.0.olotool
```

Set a breakpoint in `MarkdownSimpleLinksTools.parse` and debug `MarkdownSimpleLinksToolsTest.checksExamplesAndLimits`
to inspect the example input and result.
