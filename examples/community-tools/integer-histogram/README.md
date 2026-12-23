<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Integer histogram

Count integer scores from 0 through 99 in ten consecutive buckets of width ten.

Tool ID: `examples.community.integer.histogram/integer_histogram`. Package version: `0.1.0`.

Input:

```json
{"scores": [0, 9, 10, 99]}
```

Output:

```json
{"counts": [2, 1, 0, 0, 0, 0, 0, 0, 0, 1]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `integer_histogram` in [the handler](src/examples_community_integer_histogram/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
