<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Boolean Label

A small, in-memory ToolGate Python tool that converts a bounded string into a
boolean. It makes no network, file, secret or external-service calls.

## Input and output

Input:

```json
{
  "text": " YES "
}
```

Output:

```json
{
  "value": true
}
```

The accepted values are `true`, `yes`, and `1` for true, and `false`,
`no`, and `0` for false. Surrounding whitespace and letter case are ignored.
Empty, ambiguous and over-65,536-character values are rejected.

## Test

From this directory, with the repository's Python environment and Tool SDK
available:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
toolgate check
```

## Debug

Set a breakpoint inside `boolean_label` and run the focused test:

```powershell
python -m unittest tests.test_tools.BooleanLabelTest.test_yes_with_whitespace_is_true -v
```

## Package

From this directory:

```powershell
toolgate pack -o build/boolean-label.olotool
toolgate validate build/boolean-label.olotool
```

Keep generated archives in ignored build output, not in source control. The
package identifier is `examples.community.boolean.label`; the built package
version and digest should be taken from the actual build output, not guessed.
