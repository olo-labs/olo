<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Matrix transpose

Transpose a rectangular matrix of strings with up to 25 rows and 25 columns.

Tool ID: `examples.community.matrix.transpose/matrix_transpose`. Package version: `0.1.0`.

Input:

```json
{"rows": [["a", "b"], ["c", "d"]]}
```

Output:

```json
{"rows": [["a", "c"], ["b", "d"]]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `matrix_transpose` in [the handler](src/examples_community_matrix_transpose/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
