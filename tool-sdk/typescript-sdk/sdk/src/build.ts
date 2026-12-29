// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
/** Descriptor build tooling. Loading a project executes trusted local author code. */
export { prepare, describeCommand, checkCommand } from "./authoring-build/commands";
export { readProject, BuildError } from "./authoring-build/project";
export { analyse } from "./authoring-build/analysis";
