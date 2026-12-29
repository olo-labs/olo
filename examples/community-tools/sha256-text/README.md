<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Sha256 text

Hash the exact UTF-8 bytes of a string with SHA-256.

The Java package exports `examples.community.sha256.text/sha256_text` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "abc"}` | `{"sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/sha256-text-0.1.0.olotool
```

To trace the example, set a breakpoint in `sha256Text` in [the handler](src/main/java/examples/community/sha256/text/Sha256TextTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/sha256/text/Sha256TextToolsTest.java), inspect the arguments and continue to the output assertion.
