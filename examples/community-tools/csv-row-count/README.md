<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# CSV row count

Count CSV records after the header, preserving quoted newlines and checking record widths.

Tool ID: `examples.community.csv-row-count/csv_row_count`. Package version: `0.1.0`.

Input:

```json
{"text": "id,name\n1,Ada\n2,Lin"}
```

Output:

```json
{"rows": 2}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `csv_row_count` in [the handler](src/examples_community_csv_row_count/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
