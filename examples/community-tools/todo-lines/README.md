<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# TODO lines

Return each original line containing the case-sensitive marker TODO: together with its one-based line number.

Tool ID: `examples.community.todo.lines/todo_lines`. Package version: `0.1.0`.

Input:

```json
{"text": "done\nTODO: add test\nTodo: later"}
```

Output:

```json
{"matches": [{"line": 2, "text": "TODO: add test"}]}
```

With the [Python SDK](../../../tool-sdk/python-sdk/README.md) and the shared CLI installed, run these commands in this directory:

```sh
toolgate check
toolgate pack -o build/sample.olotool
toolgate validate build/sample.olotool
```

To debug this example, set a breakpoint inside `todo_lines` in [the handler](src/examples_community_todo_lines/__init__.py). Start [the example tests](tests/test_tools.py) in a Python debugger with worker-thread debugging enabled. Inspect the sample arguments and continue to the output assertion.
