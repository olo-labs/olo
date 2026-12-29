<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Markdown headings

Collect column-zero ATX headings with one to six hashes and a space. Skip backtick and tilde fenced blocks.

Tool ID: `examples.community.markdown.headings/markdown_headings`. Package version: `0.1.0`.

Input:

```json
{"text": "# Intro\nBody\n## Setup"}
```

Output:

```json
{"headings": [{"level": 1, "text": "Intro"}, {"level": 2, "text": "Setup"}]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `markdown_headings` in [the handler](src/examples_community_markdown_headings/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
