// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import * as fs from "node:fs";
import * as path from "node:path";
import { createRequire } from "node:module";

export class BuildError extends Error {
  constructor(message: string) { super(message); this.name = "BuildError"; }
}

export interface Project {
  dir: string;
  name: string;
  version: string;
  descriptorGeneration: unknown;
  sources: string[];
}

export function readProject(directory: string): Project {
  const dir = fs.realpathSync(directory);
  const manifestPath = path.join(dir, "package.json");
  let manifest;
  try { manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8")); }
  catch { throw new BuildError("cannot read project package.json"); }
  const semver = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(?:0|[1-9]\d*|\d*[A-Za-z-][\dA-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][\dA-Za-z-]*))*)?(?:\+[\dA-Za-z-]+(?:\.[\dA-Za-z-]+)*)?$/;
  if (typeof manifest.version !== "string" || !semver.test(manifest.version)) throw new BuildError("package version must be SemVer 2.0.0");
  const require = createRequire(manifestPath);
  try {
    const version = JSON.parse(fs.readFileSync(require.resolve("zod/package.json"), "utf8")).version;
    if (version !== "3.25.76") throw new BuildError(`project resolves zod ${version}; the SDK converts Zod 3 schemas only (pinned 3.25.76)`);
  } catch (e) {
    if (e instanceof BuildError) throw e;
    throw new BuildError("project must resolve zod@3.25.76");
  }
  const sources: string[] = [];
  const walk = (directory: string): void => {
    for (const entry of fs.readdirSync(directory, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0)) {
      const file = path.join(directory, entry.name);
      if (entry.isSymbolicLink()) throw new BuildError("symlinked project sources are unsupported: " + file);
      if (entry.isDirectory()) walk(file);
      else if (/\.[cm]?[jt]s$/.test(entry.name) && !/\.d\.[cm]?ts$/.test(entry.name)) sources.push(file);
    }
  };
  if (!fs.existsSync(path.join(dir, "src"))) throw new BuildError("project needs a src directory");
  walk(path.join(dir, "src"));
  if (!sources.length) throw new BuildError("project has no source modules");
  return { dir, name: manifest.name, version: manifest.version, descriptorGeneration: manifest.toolgate?.descriptorGeneration, sources };
}
