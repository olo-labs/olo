<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Endpoint check

Tools: `endpoints.check`. Part of the [Java Tool SDK examples](../README.md).

Calls a health endpoint on the service the administrator points `ServiceHost` at and reports up or down, the HTTP status, latency, and the status the service reports about itself: Spring Boot Actuator (`{"status":"UP"}`), health+json (`{"status":"pass"}`), or a short text body such as `ok`. A timeout, refused connection or 5xx is a *down* result, not a tool error, so a model can report it plainly. With `expectStatus` the endpoint counts as up only when it reports that status.

## Safety

- The tool reaches only `ServiceHost`, over HTTPS, on two declared route shapes (`/a` and `/a/b`) with plain-name segments.
- Answers are capped at 64 KiB and calls at 10 s.

## Settings

Globals unless marked. Set them in `toolgate.dev.json` for development, as `TOOLGATE_GLOBAL_<NAME>` (or `TOOLGATE_DESTINATION_<NAME>`, `TOOLGATE_SECRET_<NAME>`) for a standalone jar, or on the deployment under ToolGate.

| Setting | Default | Meaning |
|---|---|---|
| `ServiceHost` (destination) | none | Host of the service, such as `orders.internal.example.com`. |

One deployment checks one service. Deploy the package again with another `ServiceHost` for each service you want to watch, or add more `@Destination`s and routes.

## Try it

```sh
cp toolgate.dev.example.json toolgate.dev.json   # then edit it; never commit toolgate.dev.json
toolgate dev                                      # an MCP server over stdio
toolgate pack                                     # build/toolgate/endpoint-check-0.1.0.olotool
```

Things to ask a model connected to it:

- "Is the orders service up?"
- "Check actuator/health and tell me if it reports UP."

## Reading a health result

A finished check is a normal tool result, even when the service is down. The tool reports a failure of the endpoint itself as `up: false`. A tool error is different: it means the call was rejected before a health result existed, for example `INVALID_ARGUMENT` when `path` is not one or two plain segments.

| Case | Example result | How to read it |
|---|---|---|
| Healthy | `{"up":true,"path":"/actuator/health","httpStatus":200,"reportedStatus":"UP","reason":""}` | The endpoint answered 2xx. If `expectStatus` was set, the reported status matched it, ignoring case. |
| Degraded self-report | `{"up":false,"path":"/healthz","httpStatus":200,"reportedStatus":"degraded","reason":"reported degraded, expected ok"}` | HTTP succeeded, but `expectStatus` did not match the status in the body. |
| Server error | `{"up":false,"path":"/health","httpStatus":503,"reportedStatus":"DOWN","reason":"HTTP 503"}` | The service answered, and the HTTP status was not 2xx. 401 and 429 are down the same way, even if the body says `UP`. |
| No answer | `{"up":false,"path":"/health","httpStatus":0,"reason":"UPSTREAM_CONNECTION"}` | Nothing answered. `httpStatus` is 0, and `reason` is an `UPSTREAM_` code such as a refused connection or timeout. |

`latencyMs` is the time to the answer. `checkedAt` is when the check ran. Neither field decides whether the service is up.
