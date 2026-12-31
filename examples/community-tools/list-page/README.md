<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# List page

Return one page of an in-memory string list together with the total item count. Page numbers are
one-based and the page size is 1 to 100; a page after the end returns no items.

The Java package exports `examples.community.list.page/list_page` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"items": ["a", "b", "c"], "page": 2, "pageSize": 2}` | `{"items": ["c"], "total": 3}` |
| `{"items": ["a", "b", "c"], "page": 3, "pageSize": 2}` | `{"items": [], "total": 3}` |
| `{"items": [], "page": 1, "pageSize": 2}` | `{"items": [], "total": 0}` |

Page zero and a page size outside 1 to 100 are rejected. The list holds at most 1,000 items of at
most 64 KiB of UTF-8 each. There is no database or network pagination.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/list-page-0.1.0.olotool
```

To trace the example, set a breakpoint in `listPage` in [the handler](src/main/java/examples/community/list/page/ListPageTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/list/page/ListPageToolsTest.java), inspect the arguments and continue to the output assertion.
