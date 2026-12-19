// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { z as oldZod } from "zod/v3";
import { z, binary, sensitive, toolPackage, serverTool } from "@olo-labs/toolgate-sdk";
import internal from "../dist/cjs/internal.js";

function descriptor(input) {
  return internal.describeProject({ descriptorGeneration: 1, modules: { "tools.ts": {
    pkg: toolPackage({ id: "acme.demo", name: "Demo", publisher: "Acme" }),
    tool: serverTool({ name: "items.get", title: "Get", description: "Get", input, run: () => ({}) }),
  } } }).tools[0].descriptor;
}

test("zod4IntegerValidationAndDescriptorRangesAgree", () => {
  const input = z.object({ small: z.int32().describe("Int"), large: z.int().describe("Long") });
  const properties = descriptor(input).inputSchema.properties;
  assert.deepEqual(properties.small, { type: "integer", description: "Int", minimum: -2147483648, maximum: 2147483647 });
  assert.deepEqual(properties.large, { type: "integer", description: "Long", minimum: -9007199254740991, maximum: 9007199254740991 });
  assert.equal(input.safeParse({ small: 2147483647, large: 2 ** 40 }).success, true);
  assert.equal(input.safeParse({ small: 2147483648, large: 0 }).success, false);
  assert.equal(input.safeParse({ small: 0, large: 2 ** 53 }).success, false);
  const native = descriptor(z.object({ value: z.number().int().describe("Long") }));
  assert.equal(native.inputSchema.properties.value.maximum, 9007199254740991);
});

test("binaryAndSensitiveMetadataSurviveOptionalAndDescriptionWrappers", () => {
  const original = binary().describe("Bytes");
  const input = z.object({ bytes: sensitive(original.optional()) });
  assert.deepEqual(descriptor(input).inputSchema, { type: "object", additionalProperties: false, required: [], properties: {
    bytes: { type: "string", contentEncoding: "base64", description: "Bytes", "x-toolgate-sensitive": true },
  } });
  assert.equal(original.meta().toolgateSensitive, undefined);
  assert.equal(original.safeParse(new Uint8Array([1, 2])).success, true);
  assert.equal(original.safeParse("bytes").success, false);
});

test("oldZodSchemasAndUnrepresentableChecksAreRejected", () => {
  assert.throws(() => descriptor(oldZod.object({ value: oldZod.string().describe("Value") })), /Zod 4 object/);
  assert.throws(() => descriptor(z.object({ value: oldZod.string().describe("Value") })), /pinned Zod 4/);
  for (const input of [
    z.object({}).refine(() => true),
    z.object({ value: z.string().optional().refine(() => true).describe("Value") }),
    z.object({ value: binary().refine(() => true).describe("Bytes") }),
    z.object({ value: binary().overwrite(value => value).describe("Bytes") }),
  ]) assert.throws(() => descriptor(input), /refine/);
  assert.throws(() => descriptor(z.object({}).catchall(z.string())), /catchall/);
});

test("metadataCannotReplaceStructuralValidationOrForgeTheBinaryHelper", () => {
  const input = z.object({ value: z.string().meta({ type: "number", shape: {}, checks: [] }).describe("Value") });
  assert.equal(descriptor(input).inputSchema.properties.value.type, "string");
  assert.throws(() => descriptor(z.object({ value: z.custom(() => true).meta({ toolgateBinary: true }).describe("Fake bytes") })), /refine/);
});
