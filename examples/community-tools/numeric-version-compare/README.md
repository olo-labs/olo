<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Numeric version comparison

Compare exactly three numeric components, each from 0 through 999999. Only the decimal triplet format is supported.

Tool ID: `examples.community.numeric-version-compare/numeric_version_compare`. Package version: `0.1.0`.

Input:

```json
{"left": "1.2.10", "right": "1.2.3"}
```

Output:

```json
{"comparison": 1}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `numeric_version_compare` in [the handler](src/examples_community_numeric_version_compare/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
