<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Byte size

Format a byte count up to one tebibyte using B, KiB, MiB or GiB.

Tool ID: `examples.community.byte.size/byte_size`. Package version: `0.1.0`.

Input:

```json
{"bytes": 1536}
```

Output:

```json
{"text": "1.50 KiB"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `byte_size` in [the handler](src/examples_community_byte_size/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
