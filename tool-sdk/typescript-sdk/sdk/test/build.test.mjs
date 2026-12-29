// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import { test } from "node:test";
import assert from "node:assert/strict";
import * as fs from "node:fs";
import * as path from "node:path";
import { spawnSync } from "node:child_process";
import build from "../dist/cjs/build.js";
import { SDK, PACKAGE, project } from "./helpers.mjs";

const source = { "src/package.ts": PACKAGE, "src/tool.ts": `
import { serverTool } from "@olo-labs/toolgate-sdk";
export const list = serverTool({ name: "items.list", title: "Items", description: "Lists items", run: () => ({ count: 1 }) });
` };
const cli = path.join(SDK, "bin", "toolgate-ts.cjs");

test("checkAndDescribeInspectDeclarationsWithoutExecutingHandlers", () => {
  const dir = project({ ...source, "src/handler.ts": `
import { serverTool } from "@olo-labs/toolgate-sdk";
export const fail = serverTool({ name: "items.fail", title: "Fail", description: "Must not run while describing", run: (): { ok: boolean } => { throw new Error("handler ran"); } });
` });
  const checked = spawnSync(process.execPath, [cli, "check", dir], { encoding: "utf8" });
  assert.equal(checked.status, 0, checked.stderr);
  const saved = JSON.parse(fs.readFileSync(path.join(dir, ".toolgate", "descriptors.json"), "utf8"));
  const described = spawnSync(process.execPath, [cli, "describe", dir], { encoding: "utf8" });
  assert.equal(described.status, 0, described.stderr);
  assert.deepEqual(JSON.parse(described.stdout), saved);
  assert.equal(saved.tools.length, 2);
  const runtime = spawnSync(process.execPath, [path.join(dir, ".toolgate", "descriptor-preview.mjs")], { encoding: "utf8" });
  assert.equal(runtime.status, 78);
  assert.match(runtime.stderr, /runtime support is pending/);
});

test("unsupportedCommandsAndFlagsReturnUsage", () => {
  for (const args of [["dev"], ["pack"], ["package"], ["check", "--no-pack"], ["describe", "a", "b"]]) {
    const result = spawnSync(process.execPath, [cli, ...args], { encoding: "utf8" });
    assert.equal(result.status, 2, result.stderr);
    assert.match(result.stderr, /usage:/);
  }
});

test("projectVersionsAndDescriptorGenerationsAreValidated", async () => {
  for (const version of ["01.0.0", "1.0.0-01", "latest"]) {
    await assert.rejects(build.prepare(project(source, { version })), /SemVer/);
  }
  await assert.rejects(build.prepare(project(source, { toolgate: {} })), /descriptorGeneration/);
  await assert.rejects(build.prepare(project(source, { generation: 2 })), /is not supported/);
});

test("trackedDevelopmentConfigurationIsRejected", async () => {
  const dir = project({ ...source, "toolgate.dev.json": "{}\n" });
  for (const args of [["init", "--quiet"], ["add", "--force", "toolgate.dev.json"]]) {
    const result = spawnSync("git", args, { cwd: dir, encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr);
  }
  await assert.rejects(build.checkCommand(dir), /must not be tracked/);
});
