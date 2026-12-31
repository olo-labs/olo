#!/usr/bin/env bash
# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
#
# Builds, tests and packs every Java example tool (java-tools and mocked-tools) against the SDK in this checkout, then
# proves each package's fat jar lists its tools with `java -jar` and an isolated environment, or, for
# a package of triggers alone, starts and stops its trigger in trigger mode. Needs a JDK and cargo.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/.." && pwd)"
out="$root/build/java-tool-examples"

(cd "$root" && python3 tools/ci/gradle_build.py --log-directory build/ci/gradle/java-examples-bootstrap -- ./gradlew -q --configure-on-demand -I tools/ci/sdk-isolation.init.gradle :publishJavaSdkLocally && cargo build -q -p toolgate-cli)
export TOOLGATE_CLI="${CARGO_TARGET_DIR:-$root/target}/debug/toolgate"
builds=("$here/java-tools" "$here/mocked-tools" "$root/bot/tools")
expected=0
for build in "${builds[@]}"; do
  (cd "$root" && ./gradlew -p "$build" -q --console=plain "-PtoolgateSdkRepo=$root/build/sdk-repo" check toolgatePackage >/dev/null)
  expected=$((expected + $(ls "$build"/*/build.gradle.kts | wc -l)))
done

rm -rf "$out"
mkdir -p "$out"
java="$(command -v java)"
request='{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
count=0
for package in "$here"/java-tools/*/build/toolgate/*.olotool "$here"/mocked-tools/*/build/toolgate/*.olotool "$root"/bot/tools/*/build/toolgate/*.olotool; do
  name="$(basename "$package" .olotool)"
  "$TOOLGATE_CLI" verify "$package" >/dev/null
  mkdir -p "$out/$name"
  (cd "$out/$name" && jar xf "$package" artifacts/tool.jar)
  (cd "$out/$name" && echo "$request" | env -i "$java" -jar artifacts/tool.jar >"$out/$name.txt" 2>"$out/$name.log") || true
  dev="$(dirname "$package")/../../toolgate.dev.example.json"
  if [ -f "$dev" ] && grep -Eq 'needs a verified identity|CONFIGURATION: global .+ is required;' "$out/$name.txt" "$out/$name.log"; then
    # Discovery can require globals or a verified caller. Use only the checked-in fictional development fixture.
    (cd "$out/$name" && echo "$request" | env -i TOOLGATE_MODE=development "TOOLGATE_DEV_JSON=$dev" "$java" -jar artifacts/tool.jar \
      >"$out/$name.txt" 2>"$out/$name.log") || true
  fi
  if (cd "$out/$name" && jar xf "$package" toolgate-package.json && grep -q '"tools":\[\]' toolgate-package.json && grep -q '"triggers":\[' toolgate-package.json); then
    # A package of triggers alone has no MCP tools; prove the jar runs its first trigger in trigger mode instead (ADR 058).
    trigger="$(grep -o '"triggerId":"[^"]*"' "$out/$name/toolgate-package.json" | head -1 | cut -d'"' -f4)"
    target=SERVER; grep -q '"kind":"CLIENT_TRIGGER"' "$out/$name/toolgate-package.json" && target=CLIENT
    config="$(dirname "$package")/../../trigger-config.example.json"
    start="{\"kind\":\"TRIGGER_START\",\"triggerId\":\"$trigger\",\"instanceId\":\"examples\",\"configRevision\":1,\"leaseEpoch\":1,\"config\":$(cat "$config")}"
    (cd "$out/$name" && printf '%s\n%s\n' "$start" '{"kind":"STOP","reason":"Examples","graceMs":100}' \
      | env -i TOOLGATE_PROTOCOL=2 TOOLGATE_EXECUTION_MODE=TRIGGER "TOOLGATE_EXECUTION_TARGET=$target" "$java" -jar artifacts/tool.jar \
      >"$out/$name.txt" 2>"$out/$name.log") || true
    grep -q '"kind":"READY"' "$out/$name.txt" && grep -q '"kind":"EXIT"' "$out/$name.txt" \
      || { echo "examples: $name did not run its trigger"; cat "$out/$name.txt" "$out/$name.log"; exit 1; }
    count=$((count + 1))
    continue
  fi
  if grep -q 'CLIENT_TOOLS_UNAVAILABLE' "$out/$name.txt" "$out/$name.log"; then
    # Only devices broker ClientTools (ADR 027), so a package of ClientTools alone refuses to run standalone; its
    # examples ran in the build's toolgate check. Any ServerTool in the package would have been listed.
    if (cd "$out/$name" && jar xf "$package" toolgate-package.json && ! grep -q '"kind":"SERVER"' toolgate-package.json); then
      count=$((count + 1))
      continue
    fi
  fi
  grep -q '"tools":\[{' "$out/$name.txt" || { echo "examples: $name did not list its tools"; cat "$out/$name.txt" "$out/$name.log"; exit 1; }
  count=$((count + 1))
done
[ "$count" = "$expected" ] || { echo "examples: expected $expected packages, found $count"; exit 1; }
echo "examples: passed ($count packages)"
