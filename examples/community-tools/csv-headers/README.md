<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# CSV headers

Read the first CSV record and report duplicate header names once, in the order their repeats occur.

Tool ID: `examples.community.csv.headers/csv_headers`. Package version: `0.1.0`.

Input:

```json
{"text": "name,city,name\nAda,Leeds,A"}
```

Output:

```json
{"headers": ["name", "city", "name"], "duplicates": ["name"]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `csv_headers` in [the handler](src/examples_community_csv_headers/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
