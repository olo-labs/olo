<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Whitespace normalizer

Replace each internal run of Unicode whitespace with one ASCII space and trim both ends.

Tool ID: `examples.community.whitespace.normalizer/whitespace_normalizer`. Package version: `0.1.0`.

Input:

```json
{"text": "  Hello\t world  "}
```

Output:

```json
{"text": "Hello world"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `whitespace_normalizer` in [the handler](src/examples_community_whitespace_normalizer/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
