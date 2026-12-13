<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Markdown table

Render a rectangular string table using LF row separators, escaped cell pipes and single-line cell text.

Tool ID: `examples.community.markdown.table/markdown_table`. Package version: `0.1.0`.

Input:

```json
{"headers": ["Name"], "rows": [["Ada"]]}
```

Output:

```json
{"text": "| Name |\n| --- |\n| Ada |"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `markdown_table` in [the handler](src/examples_community_markdown_table/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
