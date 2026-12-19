// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
/** Pinned Zod 4 schemas and SDK metadata helpers for descriptor generation 1. */
import { z } from "zod";
export { z };
export type { ValueType } from "./context";

declare const BINARY: unique symbol;
export type ZodBinary = z.ZodCustom<Uint8Array> & { readonly [BINARY]: true };

const binaryValue = (value: unknown): value is Uint8Array => value instanceof Uint8Array;

/** Recognizes the SDK's validator, rather than an author-supplied metadata label. */
export function isBinarySchema(schema: unknown): boolean {
  const def = (schema as { _zod?: { def?: { type?: string; fn?: unknown } } } | null)?._zod?.def;
  return def?.type === "custom" && def.fn === binaryValue;
}

/** A BINARY value: base64 on the wire, a Uint8Array in the handler. */
export function binary(): ZodBinary {
  return z.custom<Uint8Array>(binaryValue)
    .meta({ toolgateBinary: true }) as ZodBinary;
}

/** Marks a property for runtime redaction without changing the caller's schema. */
export function sensitive<T extends z.ZodType>(schema: T): T {
  return schema.meta({ ...schema.meta(), toolgateSensitive: true });
}

export type ZodObjectLike = z.ZodObject<z.ZodRawShape>;
type Unwrap<T> = T extends z.ZodOptional<infer U> ? Unwrap<U>
  : T extends z.ZodDefault<infer U> ? Unwrap<U> : T;

export type ValueTypeOf<T> = Unwrap<T> extends z.ZodString
  ? "STRING" | "URI" | "DATE" | "DATE_TIME" | "DURATION"
  : Unwrap<T> extends z.ZodNumber ? "INT" | "LONG" | "NUMBER"
  : Unwrap<T> extends z.ZodBoolean ? "BOOLEAN"
  : Unwrap<T> extends z.ZodEnum<Record<string, string>> ? "ENUM"
  : Unwrap<T> extends z.ZodArray<z.ZodType> ? "ARRAY"
  : Unwrap<T> extends ZodBinary ? "BINARY" : "OBJECT";

export type InputMap<I> = I extends z.ZodObject<infer S> ? { [K in keyof S & string]: ValueTypeOf<S[K]> } : {};
