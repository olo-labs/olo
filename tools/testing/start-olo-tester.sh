#!/bin/sh
# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
# Standalone Linux/macOS launcher; no checkout or host language runtime needed.
set -eu

container=olo-tester
volume=olo-tester-data
http_port=18090
https_port=18450
image=ololab/olo-toolgate-quickstart:dev
timeout=240
browser=true

fail() { printf '%s\n' "$*" >&2; exit 1; }
usage() {
    printf '%s\n' 'Usage: sh start-olo-tester.sh [--name NAME] [--data-volume VOLUME] [--http-port PORT] [--https-port PORT] [--image IMAGE] [--timeout SECONDS] [--no-browser]'
}
while [ "$#" -gt 0 ]; do
    case "$1" in
        --no-browser) browser=false; shift ;;
        --help|-h) usage; exit 0 ;;
        --name|--data-volume|--http-port|--https-port|--image|--timeout)
            [ "$#" -ge 2 ] || fail "Missing value for $1"
            case "$1" in
                --name) container=$2 ;; --data-volume) volume=$2 ;;
                --http-port) http_port=$2 ;; --https-port) https_port=$2 ;;
                --image) image=$2 ;; --timeout) timeout=$2 ;;
            esac
            shift 2 ;;
        *) usage >&2; fail "Unknown option: $1" ;;
    esac
done
for name in "$container" "$volume"; do
    case "$name" in
        ''|[!a-zA-Z0-9]*|*[!a-zA-Z0-9_.-]*) fail 'Names must start with a letter/digit and contain only letters, digits, underscores, dots or hyphens.' ;;
    esac
done
for port in "$http_port" "$https_port"; do
    case "$port" in ''|*[!0-9]*) fail 'Ports must be integers between 1024 and 65535.' ;; esac
    [ "$port" -ge 1024 ] && [ "$port" -le 65535 ] || fail 'Ports must be between 1024 and 65535.'
done
[ "$http_port" != "$https_port" ] || fail 'HTTP and HTTPS need different host ports.'
case "$timeout" in ''|*[!0-9]*) fail 'Timeout must be an integer between 1 and 1800 seconds.' ;; esac
[ "$timeout" -ge 1 ] && [ "$timeout" -le 1800 ] || fail 'Timeout must be between 1 and 1800 seconds.'
case "$image" in ''|-*) fail 'Supply a Docker image reference.' ;; esac
command -v docker >/dev/null 2>&1 || fail 'Install/start Docker Desktop or Docker Engine with Linux containers, then retry.'
[ "$(docker info --format '{{.OSType}}')" = linux ] || fail 'OLO requires a running Docker Linux engine.'

existing=$(docker container ls --all --filter "name=^/$container$" --format '{{.Names}}')
if [ "$existing" = "$container" ]; then
    owned=$(docker inspect --format '{{index .Config.Labels "io.ololabs.manual-testing"}}' "$container")
    actual_image=$(docker inspect --format '{{.Config.Image}}' "$container")
    actual_volume=$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Type}}:{{.Name}}{{end}}{{end}}' "$container")
    actual_http=$(docker inspect --format '{{range index .HostConfig.PortBindings "8080/tcp"}}{{.HostIp}}:{{.HostPort}}{{end}}' "$container")
    actual_https=$(docker inspect --format '{{range index .HostConfig.PortBindings "8443/tcp"}}{{.HostIp}}:{{.HostPort}}{{end}}' "$container")
    [ "$owned" = true ] && [ "$actual_image" = "$image" ] &&
        [ "$actual_volume" = "volume:$volume" ] &&
        [ "$actual_http" = "127.0.0.1:$http_port" ] &&
        [ "$actual_https" = "127.0.0.1:$https_port" ] ||
        fail "Container '$container' does not match this tester setup. Choose another --name and --data-volume with unused ports. Nothing has been replaced."
    printf 'Reusing %s and %s; no image update or data reset.\n' "$container" "$volume"
    if [ "$(docker inspect --format '{{.State.Running}}' "$container")" != true ]; then
        docker start "$container" >/dev/null
    fi
else
    printf '%s\n' 'Downloading the Quickstart image and starting the local test installation...'
    docker run -d --name "$container" --pull always --label io.ololabs.manual-testing=true \
        --read-only --cap-drop ALL --security-opt no-new-privileges:true \
        --tmpfs /tmp:rw,noexec,nosuid,size=128m,uid=65532,gid=65532 \
        --memory 1536m --cpus 2 --stop-timeout 35 \
        -p "127.0.0.1:$http_port:8080" -p "127.0.0.1:$https_port:8443" \
        -v "$volume:/data" "$image" >/dev/null
fi

printf '%s\n' 'Waiting for Docker health readiness...'
deadline=$(($(date +%s) + timeout))
while :; do
    running=$(docker inspect --format '{{.State.Running}}' "$container")
    [ "$running" = true ] || fail "Container stopped before readiness. Inspect 'docker logs --tail 100 $container' privately; do not share raw logs. Data is retained."
    health=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}' "$container")
    [ "$health" != healthy ] || break
    [ "$health" != unhealthy ] && [ "$(date +%s)" -lt "$deadline" ] ||
        fail "Readiness failed or timed out. Inspect 'docker logs --tail 100 $container' privately. The container and data are retained; no retry or reset was performed."
    sleep 2
done

url="http://127.0.0.1:$http_port/console/"
printf 'Console ready: %s\n' "$url"
printf '%s\n' 'Sign in as admin. Read the initial password privately with:'
printf '  docker exec %s cat /data/bootstrap-password\n' "$container"
printf '%s\n' 'After a password change, use your current password. Do not share credentials.'
printf '%s\n' 'Open About and record the complete Version and separate Build values.'
printf 'Stop and retain data: docker stop %s\nResume later: docker start %s\n' "$container" "$container"
printf '%s\n' 'Ready means the health check passed, not that your page checks passed.'
if [ "$browser" = true ]; then
    case "$(uname -s)" in
        Darwin) if command -v open >/dev/null 2>&1; then open "$url" || printf 'Open %s manually.\n' "$url"; fi ;;
        Linux) if command -v xdg-open >/dev/null 2>&1; then xdg-open "$url" >/dev/null 2>&1 & fi ;;
    esac
fi
