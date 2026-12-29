<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Sort labels

Return a sorted copy of the labels in Unicode code-point order, keeping duplicates.

Tool ID: `examples.community.sort.labels/sort_labels`. Package version: `0.1.0`.

Input:

```json
{"labels": ["z", "a", "a"]}
```

Output:

```json
{"labels": ["a", "a", "z"]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `sort_labels` in [the handler](src/examples_community_sort_labels/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
