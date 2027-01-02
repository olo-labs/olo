#!/bin/sh
# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
# Open the exact console path only after the tester container is healthy.
set -eu

running=$(docker inspect --format '{{.State.Running}}' olo-tester)
health=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}' olo-tester)
if [ "$running" != true ] || [ "$health" != healthy ]; then
    printf '%s\n' 'OLO is not ready. Inspect the startup error; existing data is retained.' >&2
    printf '%s\n' 'Retry explicitly: sh tools/testing/start-olo-tester.sh --http-port 8080 --https-port 8443 --no-browser' >&2
    exit 1
fi

url=http://127.0.0.1:8080/console/
if [ -n "${CODESPACE_NAME:-}" ] && [ -n "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]; then
    url="https://${CODESPACE_NAME}-8080.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/console/"
fi
printf 'Open OLO: %s\n' "$url"
printf '%s\n' 'Sign in as admin. Read the initial password privately in the Codespaces terminal:'
printf '%s\n' '  docker exec olo-tester cat /data/bootstrap-password'
printf '%s\n' 'Use your current password after changing it. Never include it in screenshots or feedback.'
printf '%s\n' 'Finished? Save sanitized feedback, then delete this instance at https://github.com/codespaces.'
printf '%s\n' 'Closing a browser tab or stopping the Codespace does not delete its stored data.'

# Codespaces supplies a browser helper after the web editor attaches. Do not
# evaluate shell text from BROWSER or require this helper for setup to succeed.
if [ -n "${BROWSER:-}" ] && command -v "$BROWSER" >/dev/null 2>&1; then
    if ! "$BROWSER" "$url"; then
        printf '%s\n' 'Browser opening was blocked. Open the URL above or use port 8080 in the Ports tab.'
    fi
else
    printf '%s\n' 'Open the URL above, or open port 8080 in the Ports tab and append /console/.'
fi
