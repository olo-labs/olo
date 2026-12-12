<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# List chunks

Split ordered strings into chunks of the requested size, keeping a shorter final chunk.

Tool ID: `examples.community.list.chunks/list_chunks`. Package version: `0.1.0`.

Input:

```json
{"items": ["a", "b", "c"], "chunkSize": 2}
```

Output:

```json
{"chunks": [["a", "b"], ["c"]]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `list_chunks` in [the handler](src/examples_community_list_chunks/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
