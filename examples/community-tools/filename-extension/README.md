<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Filename extension

Read the lowercase suffix after the last dot of one supplied filename. Single-dot hidden names have no suffix.

Tool ID: `examples.community.filename.extension/filename_extension`. Package version: `0.1.0`.

Input:

```json
{"filename": "report.CSV"}
```

Output:

```json
{"extension": "csv"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `filename_extension` in [the handler](src/examples_community_filename_extension/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
