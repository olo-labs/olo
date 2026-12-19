<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Date distance

Subtract the start date from the end date using Gregorian calendar days and strict YYYY-MM-DD input.

Tool ID: `examples.community.date.distance/date_distance`. Package version: `0.1.0`.

Input:

```json
{"start": "2026-12-01", "end": "2026-12-04"}
```

Output:

```json
{"days": 3}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `date_distance` in [the handler](src/examples_community_date_distance/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
