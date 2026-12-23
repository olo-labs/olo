<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Length converter

Convert a decimal string with at most three fractional digits between metres and centimetres. Return a normalized decimal string.

Tool ID: `examples.community.length.converter/length_converter`. Package version: `0.1.0`.

Input:

```json
{"value": "1.25", "direction": "m_to_cm"}
```

Output:

```json
{"value": "125"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `length_converter` in [the handler](src/examples_community_length_converter/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
