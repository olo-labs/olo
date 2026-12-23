<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Percentage Change

A pure, in-memory ToolGate Python tool for calculating percentage change.
It makes no network, file, secret or external-service calls.

## Input

```json
{
  "original": 100,
  "updated": 125
}
```

## Expected output

```json
{
  "percent": 25.0
}
```

The calculation is `100 * (updated - original) / abs(original)`, rounded
using Python's built-in `round(value, 2)`. Increases are positive and
decreases are negative. The original value cannot be zero. Both inputs must
be finite numbers in the inclusive range -1e12 through 1e12; booleans are
not accepted as numbers.

## Test

From this directory, with the repository's Python environment and Tool SDK
available:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
toolgate check
```

## Debug

Set a breakpoint in `percentage_change` and run its focused test:

```powershell
python -m unittest tests.test_tools.PercentageChangeTest.test_increase -v
```

## Package

From this directory:

```powershell
toolgate pack -o build/percentage-change.olotool
toolgate validate build/percentage-change.olotool
```

Keep generated archives in ignored build output, not in source control. The
package identifier is `examples.community.percentage.change`; use actual
build output for the package version and digest.
