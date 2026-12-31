<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# ToolGate Python SDK

Python 3.10+ authoring, descriptors, standalone MCP, governed execution, test
harness and deterministic packaging. The Java SDK is the behavioral reference.

From the checkout, install `python -m pip install -e tool-sdk/python-sdk`.
Install `toolgate-sdk[identity]` for standalone JWT verification or SPKI pins.

Build the shared Rust CLI from the repository root:

```bash
cargo build -p toolgate-cli --locked
```

The executable is written to `target/debug/toolgate` (or `target/debug/toolgate.exe` on Windows). Add its directory to `PATH` for the current terminal session before running the commands below.

**POSIX (Linux/macOS):**

```bash
export PATH="$(pwd)/target/debug:$PATH"
```

**PowerShell (Windows):**

```powershell
$cliDir = (Resolve-Path .\target\debug).Path
$env:PATH = "$cliDir;$env:PATH"
```

These examples preserve the existing `PATH` and remain effective after changing into the generated project directory. If you build with a custom `CARGO_TARGET_DIR`, use its `debug` subdirectory instead of `target/debug`.

```text
toolgate init orders --lang python
cd orders
python -m pip install -e .
toolgate check
toolgate dev
toolgate dev --http 127.0.0.1:8080
toolgate pack
```

For the `orders` command above, `toolgate init` generates these paths:

| File | What to edit |
|---|---|
| [`pyproject.toml`](../cli/starters/python/common/pyproject.toml.tmpl) | Project metadata and the SDK package list. The starter already declares `example_orders`. |
| `src/example_orders/__init__.py` | Add the pure handler beside `hello` and declare its example. |
| `tests/test_tools.py` | Add a harness test that calls the handler and checks the returned value. |

The CLI selects an interpreter in this order: `TOOLGATE_PYTHON` when it is
set, then the project virtual environment (`.venv/Scripts/python.exe` on
Windows, `.venv/bin/python` elsewhere) when that file exists, then `python`
on PATH on Windows or `python3` elsewhere. An explicit `TOOLGATE_PYTHON`
therefore overrides the project `.venv`. Direct equivalents are
`python -m toolgate check`, `dev`, `stage`,
and `pack`. The Python console command is `toolgate-python-sdk`; `toolgate`
belongs to the shared Rust CLI. `[tool.toolgate].descriptor_generation = 1`
is required, along with `packages` or `modules` naming the tool code.

For a rootless OCI pool, set `[tool.toolgate].runtime_image_digest` to the reviewed
`sha256:<manifest digest>`. Packaging binds it into the runtime declaration;
the host must have that exact image prepared. See the
[OCI pool guide](../../docs/operations/rootless-tool-host.md).

Decorators, context getters, error classes and route APIs follow
[the Python authoring API](../spec/authoring/python.md). Both normal and
`async def` handlers work; `async_=True` declares a protocol Task independently
of whether the handler is a coroutine. `device_file_access(write=True)` is the
Python equivalent of Java's DeviceFileAccess, only for ClientTools.

The [starter’s `hello` handler](../cli/starters/python/common/src/__PYTHON_PACKAGE__/__init__.py.tmpl) declares this example:

```python
@example(arguments={"name": "World"}, expected_output={"message": "Hello World"})
```

`arguments` uses the handler parameter name, `name`. `expected_output` uses the
returned `Greeting` field, `message`. With the default `Prefix` of `Hello`, the
example checks that calling `hello` with `World` returns `{"message": "Hello World"}`.

Standalone configuration uses the same `TOOLGATE_MODE`, `TOOLGATE_GLOBAL_*`,
`TOOLGATE_SECRET_*`, `TOOLGATE_DESTINATION_*`, `TOOLGATE_AUTH_*`,
`TOOLGATE_STATE_DB`, `TOOLGATE_TASK_STORE` and `TOOLGATE_BUSINESS_KEY_RETENTION`
settings as Java. Development reads `toolgate.dev.json`; keep it git-ignored.
Test mode is available only through `toolgate.testing.ToolHarness`. Production
claims come only from a verified identity. HTTP serves `/mcp`, checks routing
headers and loopback Host/Origin, supports progress/subscription SSE, and requires
identity verification before binding outside loopback.

`ToolHarness(modules_or_build, fixtures=..., exchanges=...)` is a context manager.
Use `call(local_name, arguments)`, `result.output`, `result.error_code`,
`route_calls()` and `run_examples(project_root)`. Test routes always use recorded
exchanges and never resolve credentials or contact an upstream.

The generated [starter test](../cli/starters/python/common/tests/test_tools.py.tmpl) imports the tool module as `tools`.
Inside its `unittest.TestCase` method:

```python
with ToolHarness([tools]) as harness:
    result = harness.call("hello")
    self.assertEqual({"message": "Hello World"}, result.output)
```

Calling `hello` without arguments uses the default name `World`. If the returned
`message` differs, `unittest` reports `FAIL: test_hello` and shows the expected and
actual values at the assertion in `tests/test_tools.py`.

To inspect this call, open the generated project in a Python debugger with the
SDK installed and the project’s `src` directory on the import path. Put a
breakpoint on the first statement inside `hello` in
`src/<your_package>/__init__.py`. Launch `tests/test_tools.py` under the
debugger with worker-thread debugging enabled. When `test_hello` calls the harness, inspect `name` (it defaults
to `"World"`) and `context.globals.get_str("Prefix")` (it defaults to
`"Hello"`). Continue to the assertion to compare the returned message.
Use the debugger’s variable inspector so the handler writes no debug output
to the MCP protocol stream.

The [starter `lookup` handler](../cli/starters/python/common/src/__PYTHON_PACKAGE__/__init__.py.tmpl) declares `id` with the pattern `^[0-9]+$`. In a starter test, use a value outside that pattern to exercise validation:

```python
with ToolHarness([tools]) as harness:
    result = harness.call("lookup", {"id": "abc"})
    self.assertEqual("INVALID_ARGUMENT", result.error_code)
    self.assertEqual([], harness.route_calls())
```

The first assertion checks the returned error code. The empty route log confirms that this rejected input never reached the lookup route.

Packaging emits one `artifacts/tool.pyz` containing the tool, SDK and generated
index, then delegates archive validation and digests to the Rust packager.
The executable works with only its declared Python interpreter. Third-party
tool dependencies require `[tool.toolgate].requirements_lock`: a pip requirements
file containing the full transitive wheel closure pinned with `==` and SHA-256
hashes. An optional `wheelhouse` directory allows offline resolution. Native
wheels must match the target interpreter and OS. At startup the executable
extracts its contents to a private temporary directory so native extensions work.
Sorted ZIP entries and fixed timestamps make repeated builds reproducible for
the same sources, lockfile, wheels, SDK and toolchain.
Install `toolgate-sdk[build]` when building projects with locked third-party dependencies.

For a Python starter named `hello` at version `0.1.0`, run `toolgate pack` in the
project directory. In **Server packages → Upload a package**, select
`build/toolgate/hello-0.1.0.olotool`. The sibling
`hello-0.1.0.tool-schema.json` describes the tool inputs and outputs for training.
`build/toolgate/staging/` holds intermediate files used to assemble the archive,
including its manifest and Python executable. See the [CLI packaging guide](../cli/README.md#packing).

With `TOOLGATE_PROTOCOL=2`, the executable runs one governed invocation with
the executor's ID/deadline. It emits LOG/PROGRESS/RESULT and exchanges
BROKER_REQUEST/BROKER_RESPONSE on stdio. Route authentication belongs to the
host broker; device files belong to the device broker. No socket broker or
local business-key reservation is used in governed mode. As with Java, TCP
under a Tool Host and the legacy MCP session protocol are outside this runtime.

Control's device-image release path requires a separately approved digest-pinned
Python base: set `TOOLGATE_CONTROL_CLIENT_IMAGES_PYTHON_BASE`, or Helm's
`control.clientImages.pythonBase`, to the mirrored image reference. The base
must expose `/usr/local/bin/python3` and declare `PYTHON_VERSION=3.10.x` or later.
Control creates a signed `PYTHON_SDK` registration; the device verifies the exact
interpreter version and uses the same no-network sandbox and files broker as Java.

Run SDK tests with `python -m unittest discover -s tool-sdk/python-sdk/tests`.
The e2e test additionally requires `TOOLGATE_CLI` pointing to the built Rust CLI.
