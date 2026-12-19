<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# HTML text escape

Escape `&` as `&amp;`, `<` as `&lt;`, `>` as `&gt;`, double quotes as `&quot;` and apostrophes as `&#x27;` in plain text. Existing entities are escaped again.

Tool ID: `examples.community.html-text-escape/html_text_escape`. Package version: `0.1.0`.

Input:

```json
{"text": "<b>A&B</b>"}
```

Output:

```json
{"text": "&lt;b&gt;A&amp;B&lt;/b&gt;"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `html_text_escape` in [the handler](src/examples_community_html_text_escape/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
