<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# List JSON root keys

`examples.community.json.root-keys/json_root_keys` (version `0.1.0`)

List object keys in lexical order. A root array, any other non-object root, duplicate keys and invalid JSON return INVALID_ARGUMENT.
Inputs over 64 KiB and results over 1,000 items return `INVALID_ARGUMENT`.

Input: `{"text":"{\"z\":1,\"a\":2}"}`

Output: `{"keys":["a","z"]}`

With JDK 21 and the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run from this directory:

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/json-root-keys-0.1.0.olotool
```

Set a breakpoint in `JsonRootKeysTools.parse` and debug `JsonRootKeysToolsTest.checksExamplesAndLimits`
to inspect the example input and result.
