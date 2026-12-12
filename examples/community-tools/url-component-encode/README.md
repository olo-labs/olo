<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Url component encode

Percent-encode one UTF-8 component using RFC 3986 unreserved characters.

The Java package exports `examples.community.url-component-encode/url_component_encode` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "a b/c"}` | `{"encoded": "a%20b%2Fc"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/url-component-encode-0.1.0.olotool
```

To trace the example, set a breakpoint in `urlComponentEncode` in [the handler](src/main/java/examples/community/url_component_encode/UrlComponentEncodeTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/url_component_encode/UrlComponentEncodeToolsTest.java), inspect the arguments and continue to the output assertion.
