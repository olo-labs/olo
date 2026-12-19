// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import * as fs from "node:fs";
import * as path from "node:path";
import { spawnSync } from "node:child_process";
import { build } from "esbuild";
import { readProject, BuildError } from "./project";
import { analyse, checkCalls } from "./analysis";

export interface Description extends Record<string, unknown> {
  tools: Array<{ name: string; descriptor: Record<string, unknown>; facts: import("../descriptor/describe").Facts }>;
  routes: import("../descriptor/describe").DeclaredRoute[];
}

export async function prepare(directory: string): Promise<{ bundle: string; description: Description }> {
  const project = readProject(directory);
  const analysis = analyse(project);
  const output = path.join(project.dir, ".toolgate", "descriptor-preview.mjs");
  const imports = project.sources.map((file, i) => `import * as m${i} from ${JSON.stringify("./" + path.relative(project.dir, file).replaceAll("\\", "/"))};`);
  const modules = project.sources.map((file, i) => `${JSON.stringify(path.relative(project.dir, file).replaceAll("\\", "/"))}: m${i}`);
  const entry = imports.join("\n") + `
import { runProject } from "@olo-labs/toolgate-sdk/internal";
await runProject({descriptorGeneration: ${JSON.stringify(project.descriptorGeneration) ?? "undefined"},
projectName: ${JSON.stringify(project.name)}, projectVersion: ${JSON.stringify(project.version)},
modules: {${modules.join(",")}}, inferredOutputs: ${JSON.stringify(analysis.outputs)}});
`;
  try {
    await build({ stdin: { contents: entry, resolveDir: project.dir, sourcefile: "toolgate-entry.mjs", loader: "js" },
      absWorkingDir: project.dir, outfile: output, bundle: true, platform: "node", format: "esm", target: "node20",
      banner: { js: 'import { createRequire as __toolgateCreateRequire } from "node:module"; const require = __toolgateCreateRequire(import.meta.url);' },
      sourcemap: false, legalComments: "none", logLevel: "silent" });
  } catch (e) { throw new BuildError("cannot bundle project: " + (e as Error).message); }
  const result = spawnSync(process.execPath, [output, "--toolgate-describe"], { cwd: project.dir, encoding: "utf8", timeout: 30_000, maxBuffer: 16 * 1024 * 1024 });
  if (result.status !== 0 || result.error) throw new BuildError(result.stderr.trim() || "descriptor process failed or timed out");
  let description: Description;
  try { description = JSON.parse(result.stdout); }
  catch { throw new BuildError("project wrote non-descriptor data to stdout"); }
  checkCalls(analysis, description);
  return { bundle: output, description };
}

export async function describeCommand(directory: string): Promise<number> {
  process.stdout.write(JSON.stringify((await prepare(directory)).description, null, 2) + "\n");
  return 0;
}

export async function checkCommand(directory: string): Promise<number> {
  const project = readProject(directory);
  const tracked = spawnSync("git", ["ls-files", "--error-unmatch", "--", "toolgate.dev.json"], { cwd: project.dir, encoding: "utf8" });
  if (tracked.status === 0 && tracked.stdout.trim()) throw new BuildError("toolgate.dev.json must not be tracked");
  const { description } = await prepare(directory);
  fs.mkdirSync(path.join(project.dir, ".toolgate"), { recursive: true });
  fs.writeFileSync(path.join(project.dir, ".toolgate", "descriptors.json"), JSON.stringify(description, null, 2) + "\n");
  process.stdout.write(`Validated ${description.tools.length} tool declarations\n`);
  return 0;
}
