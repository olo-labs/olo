<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# JSON pretty

Parse bounded JSON and return it with two-space indentation, object keys in lexical order, no trailing newline and Unicode preserved. Duplicate object keys and invalid JSON are rejected.

Tool ID: `examples.community.json.pretty/json_pretty`. Package version: `0.1.0`.

Input:

```json
{"text": "{\"b\":2,\"a\":1}"}
```

Output:

```json
{"text": "{\n  \"a\": 1,\n  \"b\": 2\n}"}
```

Invalid JSON fails with an input error; nothing is evaluated or templated.

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `json_pretty` in [the handler](src/examples_community_json_pretty/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
