<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Prefix lines

Prepend the same single-line prefix to every string, retaining empty entries and input order.

Tool ID: `examples.community.prefix.lines/prefix_lines`. Package version: `0.1.0`.

Input:

```json
{"lines": ["one", "two"], "prefix": "> "}
```

Output:

```json
{"lines": ["> one", "> two"]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `prefix_lines` in [the handler](src/examples_community_prefix_lines/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
