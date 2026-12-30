<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Jenkins diagnostics

This [Java SDK example](../README.md) uses the Jenkins Remote Access API at the
controller root. It makes one read-only GET per successful invocation. It cannot
start builds, run scripts or change job configuration.

| MCP tool | Input | Output |
| --- | --- | --- |
| `jenkins.jobs.list` | Optional `limit` (default 20, maximum 50) and `cursor` | Approved jobs sorted by name, Jenkins color and latest build number when available |
| `jenkins.builds.get` | `jobName`, positive integer `buildNumber` | Number, building flag, result if known, epoch timestamp in ms, duration in ms and display name |
| `jenkins.builds.logs` | Same job and build, optional `maxChars` (default and maximum 8000) and `cursor` | Literal UTF-8 console text, bounded by Unicode code points |

A running build may have no result. Never infer success from a missing value.
When `truncated` is true, pass the returned cursor to the same tool with the
same job and build or list filter. Each call reads the resource again. Restart
paging if jobs change or the log is replaced. Cursors grant no access.

## Configure Jenkins

Use a dedicated service account with Overall/Read and Job/Read only on the
approved jobs. Verify that its job list does not expose unrelated projects.
Provision these settings outside the model and tool arguments.

| Setting | Kind | Value |
| --- | --- | --- |
| `JenkinsApiHost` | Destination | HTTPS controller hostname, for example `ci.example.org` |
| `AllowedJobNames` | Global | Comma-separated, case-sensitive top-level names, e.g. `orders-demo,shipping-demo`. An empty list permits no jobs. |
| `JenkinsAuthorization` | Secret | Complete Basic authorization value built outside the tool from the service user and API token |

Use an administrator-managed token. Before expiry or on rotation, provision the
new value, verify access, then revoke the previous token in Jenkins. Never check
a live credential into a development file. The logs tool masks complete Basic credentials
(Base64 user and password pairs) before paging. Other sensitive data, including
bare tokens, can still appear in logs. Restrict access to the logs tool and
treat log text as untrusted data.

The implementation targets the unversioned [Remote Access API](https://www.jenkins.io/doc/book/using/remote-access-api/)
with JSON tree selection and `consoleText`. It assumes a root-mounted controller
and plain job names (1–128 ASCII letters, digits, dots, underscores or hyphens,
excluding dot-only names). Folders and multibranch paths would require separate
route declarations. No particular Jenkins LTS release has been certified.

All routes have a 10-second timeout and a 32 KiB request cap. JSON responses
must fit in 256 KiB and the entire console in 64 KiB before paging. Oversized
responses fail. Unknown jobs outside the allowlist return `RESOURCE_NOT_ALLOWED`
without a lookup. A Jenkins 404 maps to `NOT_FOUND`. Other HTTP failures retain
the upstream status, including 401, 403 and 429.

## Build and test

From the repository root with JDK 21 and the repository Rust toolchain installed:

```sh
./gradlew --configure-on-demand :publishJavaSdkLocally
cargo install --path tool-sdk/cli --locked
export ORG_GRADLE_PROJECT_toolgateSdkRepo="$PWD/build/sdk-repo"
cd examples/java-tools/jenkins-tools
./gradlew check toolgatePackage
pkg=build/toolgate/jenkins-tools-0.1.0.olotool
toolgate validate "$pkg"
toolgate verify "$pkg"
unzip -o "$pkg" artifacts/tool.jar -d build/standalone
```

The check prepares the ignored `toolgate.dev.json` from the fictional example
only when missing. Use a clean checkout for offline tests. They use recorded
exchanges and require no controller. The example destination is loopback for
development only. No local fixture server is started by the build.

## Standalone smoke test

For a local mock, serve the corresponding response bodies from
`src/main/resources/exchanges/` on `127.0.0.1:18089`. Map `/api/json` to
`jobs.json`, `/job/orders-demo/42/api/json` to `running.json` and
`/job/orders-demo/42/consoleText` to the plain text in `console.json`.
Run `./gradlew -q --console=plain toolgateDev` from this directory. Repeat
with the extracted jar using this stdio client configuration, replacing
both paths with absolute ones:

```json
{
  "mcpServers": {
    "jenkins": {
      "command": "java",
      "args": ["-jar", "/absolute/path/to/build/standalone/artifacts/tool.jar"],
      "env": {
        "TOOLGATE_MODE": "development",
        "TOOLGATE_DEV_JSON": "/absolute/path/to/toolgate.dev.example.json"
      }
    }
  }
}
```

Use MCP 2026-07-28 discovery (`server/discover`) and `tools/list`. Call
`jenkins.builds.get` with `{"jobName":"orders-demo","buildNumber":42}`.
Expect `building=true`, no result, timestamp 1700000000000, duration 0 and
display name `#42`. Check the job list and console for the same job. Confirm
that a different job is denied locally and that a mock 403 remains an error.

## Governed use

Follow the [deployment guide](../../../TOOL-SDK-GUIDE.md#13-run-it-under-toolgate).
Upload the verified archive to Server packages, deploy the same digest to a
Java-capable Tool Host, set the destination, global and secret there and enable
the deployment. Allow the verified digest and grant the test group only
`examples.jenkins/jobs.list`, `examples.jenkins/builds.get` and, if needed,
`examples.jenkins/builds.logs`. Use a test controller with a known build.
Discover the granted tools from the client, compare its build state against
Jenkins, then check a denied job and verify no outbound request occurred.
Remove the logs grant and confirm the client can no longer call it.
