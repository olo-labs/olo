<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Ascii slug

Convert ASCII text into a lowercase hyphen-separated slug.

The Java package exports `examples.community.ascii.slug/ascii_slug` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"text": "Hello, OLO World!"}` | `{"slug": "hello-olo-world"}` |

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/ascii-slug-0.1.0.olotool
```

To trace the example, set a breakpoint in `asciiSlug` in [the handler](src/main/java/examples/community/ascii/slug/AsciiSlugTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/ascii/slug/AsciiSlugToolsTest.java), inspect the arguments and continue to the output assertion.
