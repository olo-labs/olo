<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# JSON field mask

Replace the values of exactly named top-level fields in a JSON object with `[MASKED]` and return compact JSON with sorted keys. Duplicate keys, invalid JSON and non-object input are rejected.

Nested fields are deliberately not traversed. This helper is not a secret scanner or a security boundary.

Tool ID: `examples.community.json-field-mask/json_field_mask`. Package version: `0.1.0`.

Input:

```json
{"text": "{\"name\":\"Ada\",\"token\":\"sample\"}", "fields": ["token"]}
```

Output:

```json
{"text": "{\"name\":\"Ada\",\"token\":\"[MASKED]\"}"}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `json_field_mask` in [the handler](src/examples_community_json_field_mask/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
