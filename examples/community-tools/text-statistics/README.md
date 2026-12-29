<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Text statistics

Count Unicode code points, UTF-8 bytes and logical lines. Combining characters count separately even when they form one visible grapheme.

Tool ID: `examples.community.text.statistics/text_statistics`. Package version: `0.1.0`.

Input:

```json
{"text": "hi\nall"}
```

Output:

```json
{"characters": 6, "utf8Bytes": 6, "lines": 2}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `text_statistics` in [the handler](src/examples_community_text_statistics/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
