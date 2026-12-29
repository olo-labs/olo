# Health and Inventory

## Purpose

Report client version, OS/arch, runtime availability, installed package versions and health—never user file contents.

The Clients table joins these reports with the [device registry](../control-plane/device-registry.md),
including names, registered users and pending requests. Connected requires an
authenticated report within two minutes and current registry access; approval
alone is insufficient. Server-managed Quickstart devices use composition readiness.
Unknown availability is not green. Check-ins update report revision independently
of approval revision and cannot override disablement, deapproval or expiry.

## Owner power switch

The device's user may switch the client off and on locally: **Power off / Power on**
in the Windows tray (the status window shows `Power: Off`), or
`olo-toolgate-client power on|off|status` on Linux and macOS. Secured Docker devices
use the same command from the host: `docker exec <container> olo-toolgate-client power off`.

- The switch is on after installation and must persist across restarts and upgrades
  (`power.json` in the device state directory; a purge resets it to on).
- Off sends one final report with `power: OFF`, then stops check-ins for the focused
  gateway and every background connection, refuses queued and new tool requests,
  and starts no local runtime. Enrollment and keys are kept; **on** resumes without
  re-enrollment.
- Only the authenticated local IPC peer can change it. No gateway, console or
  policy reply can switch a device on.
- Control records the report: the Clients table shows **Powered off by owner**
  instead of Offline, placement skips the device at once, direct requests to it
  are refused, and the audit log records `DEVICE_POWER_OFF` / `DEVICE_POWER_ON`.
  Reports from clients without the switch carry no `power` and count as on.

Power-switch clients require Control with power-report support. Upgrade Control
before installing these clients: older closed `ClientReport` readers reject the
`power` field, even when its value is `ON`. Current Control continues to accept
older clients' reports without `power`. Downgrading Control requires rolling back
power-switch clients first; there is no power-report capability negotiation.

## FAQ: an approved device cannot run tools

A green status or device approval alone never authorizes execution. Each check
below is read-only. Do not disable TLS verification or approval checks to work
around a failure; every path fails closed.

1. **The device is connected, but is it approved and enabled?** Connected means
   only a recent authenticated check-in. Approval and directory enablement are
   independent, and neither replaces the other. In **Devices → Clients**, read the
   row's status label and details (hover, keyboard or the information button): an
   expired approval shows **Approval required**. See
   [Approval and enablement](../control-plane/device-registry.md#approval-and-enablement).
2. **Does a group grant connect the user, agent, tool and device?** Execution needs
   a complete current path through Tool and Device Groups plus the actor's grants;
   approval of the device does not create one. Inspect the device's, tool's and
   actor's memberships in the console, or run **Audit → Access simulation** for the
   exact request. See [release initial configuration](../../config/initial/README.md).
3. **Is the tool profile installed with the approved package pin?** A package
   assignment or READY status does not authorize a call. Check the installed
   package version and digest in the device's inventory against the digest approved
   for its Tool Group in `bindings.json`. A missing or different pin denies access.
   See [package deployment](package-deployment.md).
4. **What did the policy decide?** Open **Audit → Audit log** (and **Effect
   outcomes** for effects) and find the request. A denied or unknown outcome is
   final; do not replay an uncertain effect. Ask an administrator to change the
   grant or policy through reviewed configuration if the denial is wrong.
5. **Is the Gateway unavailable?** Protected calls block when Gateway authorization
   is unavailable. On the device run the installed client `health` command and
   check the service log named in [installers](installers.md) (Windows
   Event Viewer, `journalctl -u olo-toolgate-client`, or `launchctl print`), then
   see [production debugging](../operations/debugging.md) for TLS and enrollment
   errors.
