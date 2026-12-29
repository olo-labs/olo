<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Base64 text

Encode UTF-8 bytes with the standard padded Base64 alphabet. This reversible encoding provides no confidentiality.

Tool ID: `examples.community.base64.text/base64_text`. Package version: `0.1.0`.

Input:

```json
{"text": "hello"}
```

Output:

```json
{"encoded": "aGVsbG8="}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `base64_text` in [the handler](src/examples_community_base64_text/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
