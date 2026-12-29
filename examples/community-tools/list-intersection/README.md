<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# List Intersection

A small, in-memory ToolGate Python tool that returns the exact strings shared
by two lists. It makes no network, file, secret or external-service calls.

## Input

```json
{
  "left": ["a", "b", "b"],
  "right": ["b", "c"]
}
```

## Expected output

```json
{
  "items": ["b"]
}
```

Each exact common string appears once, in lexical order. Matching is
case-sensitive. Empty or disjoint lists return an empty `items` array.

Each input list is limited to 1,000 items, and each string is limited to
65,536 UTF-8 bytes.

## Test

From this directory, with the repository's Python environment and Tool SDK
available:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
toolgate check
```

## Debug

Set a breakpoint inside `list_intersection` and run its focused test:

```powershell
python -m unittest tests.test_tools.ListIntersectionTest.test_intersects_and_deduplicates_in_lexical_order -v
```

## Package

From this directory:

```powershell
toolgate pack -o build/list-intersection.olotool
toolgate validate build/list-intersection.olotool
```

Keep generated archives in ignored build output, not in source control. The
package identifier is `examples.community.list.intersection`; use the actual
build output for the package version and digest.
