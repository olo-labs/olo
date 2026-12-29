// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import * as path from "node:path";
import ts from "typescript";
import { withoutPatterns, type Facts } from "../descriptor/describe";
import { BuildError, type Project } from "./project";
import type { Description } from "./commands";

const declarations = new Set(["toolPackage", "serverTool", "clientTool", "destination", "httpAuth", "httpRoute", "tcpDestination", "global", "secret", "jwtClaim", "variable", "errorDecl", "example", "idempotency", "reconcile", "authorization", "deviceFileAccess"]);
const expressions = new Set(["run", "input", "output", "dataSchema", "arguments", "expectedOutput"]);
const methods = new Set(["get", "post", "put", "patch", "delete", "head", "route"]);
const getters: Record<string, string[]> = {
  getString: ["STRING", "ENUM", "URI", "DATE", "DATE_TIME", "DURATION"], getInt: ["INT"], getLong: ["INT", "LONG"],
  getNumber: ["INT", "LONG", "NUMBER"], getBoolean: ["BOOLEAN"], getDate: ["DATE"], getDateTime: ["DATE_TIME"],
  getDuration: ["DURATION"], getObject: ["OBJECT"], getList: ["ARRAY"], getBinary: ["BINARY"],
};
interface Call { at: string; tool?: string; method: string; args: Array<string | undefined>; kind: "http" | "input" | "global" | "secret" | "claim"; }
export interface Analysis { outputs: Record<string, Record<string, unknown> | null>; calls: Call[]; }

export function analyse(project: Project): Analysis {
  const program = ts.createProgram(project.sources, { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.NodeNext,
    moduleResolution: ts.ModuleResolutionKind.NodeNext, strict: true, noEmit: true, allowJs: true, checkJs: false,
    skipLibCheck: true, types: ["node"] });
  const checker = program.getTypeChecker();
  const diagnostics = ts.getPreEmitDiagnostics(program);
  if (diagnostics.length) throw new BuildError(ts.formatDiagnostics(diagnostics, {
    getCanonicalFileName: f => f, getCurrentDirectory: () => project.dir, getNewLine: () => "\n",
  }));
  const result: Analysis = { outputs: {}, calls: [] };
  const contexts = new Map<string, ts.Symbol | undefined>();
  const recursive = new Map<string, Set<ts.Type>>();
  const definitions = new Map<string, Record<string, unknown>>();
  const definitionTypes = new Map<string, Map<string, ts.Type>>();
  const location = (n: ts.Node): string => {
    const source = n.getSourceFile();
    const pos = source.getLineAndCharacterOfPosition(n.getStart());
    return `${path.relative(project.dir, source.fileName).replaceAll("\\", "/")}:${pos.line + 1}:${pos.character + 1}`;
  };
  const fail = (n: ts.Node, text: string): never => { throw new BuildError(location(n) + ": " + text); };
  const literal = (n: ts.Node | undefined): string | undefined => n && (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) ? n.text : undefined;
  const prop = (o: ts.ObjectLiteralExpression, name: string): ts.Expression | undefined => {
    const p = o.properties.find(p => p.name?.getText().replace(/^['"]|['"]$/g, "") === name);
    return p && ts.isPropertyAssignment(p) ? p.initializer : undefined;
  };
  const declName = (n: ts.CallExpression): string | undefined => {
    let symbol = checker.getSymbolAtLocation(ts.isPropertyAccessExpression(n.expression) ? n.expression.name : n.expression);
    if (symbol && symbol.flags & ts.SymbolFlags.Alias) symbol = checker.getAliasedSymbol(symbol);
    for (const candidate of [symbol, checker.getTypeAtLocation(n.expression).symbol]) {
      if (candidate && declarations.has(candidate.name) && candidate.declarations?.some(d => /[\\/]declarations\.(?:d\.)?ts$/.test(d.getSourceFile().fileName))) return candidate.name;
    }
    return undefined;
  };
  const validate = (node: ts.Expression, kind: string, member?: string): void => {
    if (member && expressions.has(member)) return;
    if (ts.isObjectLiteralExpression(node)) {
      for (const p of node.properties) {
        if (!ts.isPropertyAssignment(p) || ts.isComputedPropertyName(p.name)) return fail(p, kind + " cannot spread members or use computed/shorthand members");
        validate(p.initializer, kind, p.name.getText().replace(/^['"]|['"]$/g, ""));
      }
    } else if (ts.isArrayLiteralExpression(node)) {
      for (const element of node.elements) validate(element, kind, member);
    } else if (ts.isCallExpression(node) && declName(node)) {
      const object = node.arguments[0];
      if (!object && declName(node) === "deviceFileAccess") return;
      if (!object || !ts.isObjectLiteralExpression(object)) return fail(node, declName(node) + " takes an object literal");
      validate(object, declName(node)!);
    } else if (ts.isIdentifier(node) && member && ["globals", "secrets", "jwt", "errors", "examples", "idempotency", "reconcile", "authorization", "deviceFileAccess"].includes(member)) {
      // Exported declaration references are resolved and validated by describeProject.
    } else if (!(ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) || ts.isNumericLiteral(node)
      || node.kind === ts.SyntaxKind.TrueKeyword || node.kind === ts.SyntaxKind.FalseKeyword || node.kind === ts.SyntaxKind.NullKeyword
      || (ts.isPrefixUnaryExpression(node) && node.operator === ts.SyntaxKind.MinusToken && ts.isNumericLiteral(node.operand)))) {
      fail(node, `${kind} ${member ?? "argument"} must be a literal`);
    }
  };
  const infer = (type: ts.Type, tool: string, seen = new Set<ts.Type>(), nested = "output"): Record<string, unknown> => {
    const bad = (why: string): never => { throw new BuildError(`cannot infer the output schema of tool ${tool}: ${nested} ${why}; provide an explicit output schema`); };
    if (type.flags & (ts.TypeFlags.Any | ts.TypeFlags.Unknown)) return bad("has no concrete type");
    if (type.isUnion()) {
      const types = type.types.filter(t => !(t.flags & ts.TypeFlags.Undefined));
      if (types.every(t => t.isStringLiteral())) return { type: "string", enum: types.map(t => (t as ts.StringLiteralType).value) };
      if (types.every(t => t.flags & ts.TypeFlags.BooleanLiteral)) return { type: "boolean" };
      if (types.length === 1) return infer(types[0], tool, seen, nested);
      return bad("is a union");
    }
    if (type.flags & ts.TypeFlags.StringLike) return { type: "string" };
    if (type.flags & ts.TypeFlags.NumberLike) return { type: "number" };
    if (type.flags & ts.TypeFlags.BooleanLike) return { type: "boolean" };
    const typeName = type.aliasSymbol?.name ?? type.symbol?.name;
    const reference = (): Record<string, unknown> => {
      if (!typeName || typeName.startsWith("__") || checker.isArrayType(type)) return bad("has an unsupported recursive type");
      const names = definitionTypes.get(tool) ?? new Map<string, ts.Type>();
      if (names.has(typeName) && names.get(typeName) !== type) return bad("has colliding recursive type names");
      names.set(typeName, type);
      definitionTypes.set(tool, names);
      return { $ref: "#/$defs/" + typeName.replaceAll("~", "~0").replaceAll("/", "~1") };
    };
    if (seen.has(type)) {
      const types = recursive.get(tool) ?? new Set<ts.Type>();
      types.add(type);
      recursive.set(tool, types);
      return reference();
    }
    const next = new Set(seen).add(type);
    if (type.symbol?.name === "Uint8Array" || type.symbol?.name === "Buffer") return { type: "string", contentEncoding: "base64" };
    if (checker.isTupleType(type)) return bad("is a tuple");
    if (checker.isArrayType(type)) return { type: "array", items: infer(checker.getTypeArguments(type as ts.TypeReference)[0], tool, next, nested) };
    if (!(type.flags & ts.TypeFlags.Object)) return bad("is unsupported");
    const index = checker.getIndexTypeOfType(type, ts.IndexKind.String);
    if (index) return { type: "object", additionalProperties: index.flags & ts.TypeFlags.Unknown ? {} : infer(index, tool, next, nested) };
    if (type.getCallSignatures().length || checker.getIndexTypeOfType(type, ts.IndexKind.Number)) return bad("is unsupported");
    const properties: Record<string, unknown> = Object.create(null);
    const required: string[] = [];
    for (const p of checker.getPropertiesOfType(type)) {
      const declaration = p.valueDeclaration ?? p.declarations?.[0];
      if (!declaration) return bad("is unsupported");
      properties[p.name] = infer(checker.getTypeOfSymbolAtLocation(p, declaration), tool, next, p.name);
      if (!(p.flags & ts.SymbolFlags.Optional)) required.push(p.name);
    }
    const schema = { type: "object", properties, required: required.sort(), additionalProperties: false };
    if (recursive.get(tool)?.has(type)) {
      const ref = reference();
      const defs = definitions.get(tool) ?? Object.create(null);
      defs[typeName!] = schema;
      definitions.set(tool, defs);
      return ref;
    }
    return schema;
  };
  for (const file of project.sources) {
    const source = program.getSourceFile(file)!;
    const handlers = new Map<ts.Node, string>();
    const cjsExports = new Set<ts.Symbol>();
    const exportReference = (node: ts.Node): void => {
      if (ts.isIdentifier(node)) {
        const symbol = checker.getSymbolAtLocation(node);
        if (symbol) cjsExports.add(symbol);
      }
    };
    for (const statement of source.statements) {
      if (!ts.isExpressionStatement(statement) || !ts.isBinaryExpression(statement.expression)) continue;
      const assignment = statement.expression;
      if (assignment.operatorToken.kind !== ts.SyntaxKind.EqualsToken) continue;
      if (/^(exports\.[A-Za-z_$][\w$]*|module\.exports\.[A-Za-z_$][\w$]*)$/.test(assignment.left.getText())) exportReference(assignment.right);
      if (assignment.left.getText() === "module.exports" && ts.isObjectLiteralExpression(assignment.right)) {
        for (const property of assignment.right.properties) {
          if (ts.isShorthandPropertyAssignment(property)) {
            const symbol = checker.getShorthandAssignmentValueSymbol(property);
            if (symbol) cjsExports.add(symbol);
          } else if (ts.isPropertyAssignment(property)) exportReference(property.initializer);
        }
      }
    }
    const collect = (node: ts.Node): void => {
      if (ts.isCallExpression(node)) {
        const kind = declName(node);
        if (kind) {
          const object = node.arguments[0];
          if (!object && kind === "deviceFileAccess") return;
          if (!object || !ts.isObjectLiteralExpression(object)) return fail(node, kind + " takes an object literal");
          if (["toolPackage", "serverTool", "clientTool", "destination", "httpRoute", "httpAuth", "tcpDestination"].includes(kind)) {
            const parent = node.parent;
            const statement = ts.isVariableDeclaration(parent) ? parent.parent.parent : parent;
            const exportedConst = ts.isVariableDeclaration(parent) && ts.isVariableDeclarationList(parent.parent)
              && !!(parent.parent.flags & ts.NodeFlags.Const) && ts.isVariableStatement(statement)
              && (statement.modifiers?.some(m => m.kind === ts.SyntaxKind.ExportKeyword) || cjsExports.has(checker.getSymbolAtLocation(parent.name)!)) && ts.isSourceFile(statement.parent);
            const exportedDefault = kind === "toolPackage" && ts.isExportAssignment(parent) && ts.isSourceFile(parent.parent);
            if (!exportedConst && !exportedDefault) fail(node, kind + " must be an exported module-level constant");
          }
          validate(object, kind);
          if (kind === "serverTool" || kind === "clientTool") {
            const name = literal(prop(object, "name"));
            const run = prop(object, "run");
            if (name && run) {
              handlers.set(run, name);
              if (ts.isArrowFunction(run) || ts.isFunctionExpression(run)) {
                const parameter = run.parameters.at(-1);
                if (parameter) contexts.set(name, checker.getSymbolAtLocation(parameter.name));
              }
              if (!prop(object, "output")) {
                const signatures = checker.getTypeAtLocation(run).getCallSignatures();
                if (!signatures.length) fail(run, "tool handler must be callable");
                const output = checker.getAwaitedType(checker.getReturnTypeOfSignature(signatures[0]))!;
                result.outputs[name] = output.symbol?.name === "ToolResult" ? null : infer(output, name);
                if (result.outputs[name] && definitions.has(name)) result.outputs[name]!.$defs = definitions.get(name);
                const schema = result.outputs[name];
                if (schema && schema.type !== "object" && !schema.$ref) fail(run, "the return type must be an object, a Record<string, T> or ToolResult");
              }
            }
          }
        }
      }
      ts.forEachChild(node, collect);
    };
    collect(source);
    const scopeOf = (node: ts.Expression, tool: string | undefined, seen = new Set<ts.Node>()): string | undefined => {
      if (seen.has(node)) return undefined;
      seen.add(node);
      if (ts.isParenthesizedExpression(node) || ts.isAsExpression(node) || ts.isTypeAssertionExpression(node) || ts.isNonNullExpression(node)) return scopeOf(node.expression, tool, seen);
      if (ts.isIdentifier(node)) {
        const symbol = checker.getSymbolAtLocation(node);
        if (symbol && tool && symbol === contexts.get(tool)) return "input";
        const declaration = symbol?.valueDeclaration;
        if (declaration && ts.isVariableDeclaration(declaration) && declaration.initializer) return scopeOf(declaration.initializer, tool, seen);
      }
      if (ts.isPropertyAccessExpression(node) && scopeOf(node.expression, tool, seen) === "input") {
        return ({ global: "global", secret: "secret", jwt: "claim", http: "http" } as Record<string, string>)[node.name.text];
      }
      return undefined;
    };
    const visit = (node: ts.Node, tool?: string): void => {
      tool = handlers.get(node) ?? tool;
      if (ts.isCallExpression(node) && (ts.isPropertyAccessExpression(node.expression) || ts.isElementAccessExpression(node.expression))) {
        const access = node.expression;
        const receiver = access.expression;
        const type = checker.getTypeAtLocation(receiver);
        const typeName = type.aliasSymbol?.name ?? type.symbol?.name;
        const scope = scopeOf(receiver, tool);
        const http = typeName === "HttpClient" || scope === "http";
        const method = ts.isPropertyAccessExpression(access) ? access.name.text : literal(access.argumentExpression);
        if (http && ts.isElementAccessExpression(access)) fail(access, "computed access to HttpClient is unsupported");
        if (http && method && methods.has(method)) {
          if (!tool) fail(node, "HTTP call outside a tool handler");
          const args = node.arguments.map(literal);
          if (args[0] === undefined || (method !== "route" && args[1] === undefined)) fail(node, "HTTP destination and path must be string literals");
          result.calls.push({ at: location(node), tool, method, args, kind: "http" });
        } else if (method && getters[method] && scope && scope !== "http") {
          const kind = scope as "input" | "global" | "secret" | "claim";
          result.calls.push({ at: location(node), tool, method, args: node.arguments.map(literal), kind });
        }
      }
      ts.forEachChild(node, child => visit(child, tool));
    };
    visit(source);
  }
  return result;
}

export function checkCalls(analysis: Analysis, description: Description): void {
  for (const call of analysis.calls) {
    const tool = description.tools.find(t => t.name === call.tool);
    if (!tool) throw new BuildError(call.at + ": access outside a tool handler");
    const fail = (text: string): never => { throw new BuildError(call.at + ": " + text); };
    if (call.kind === "http") {
      const candidates = description.routes.filter(r => call.method === "route" ? r.id === call.args[0]
        : r.destination === call.args[0] && r.method === call.method.toUpperCase() && r.template === withoutPatterns(call.args[1]!));
      if (!candidates.length) fail("HTTP call matches no declared route; candidates: " + description.routes.map(r => r.id).join(", "));
      if (candidates.length > 1) fail("HTTP call matches more than one route: " + candidates.map(r => r.id).join(", "));
      if (!tool.facts.routes.includes(candidates[0].id)) fail(`tool ${tool.name} does not list route ${candidates[0].id}`);
    } else if (call.args[0] !== undefined) {
      const key = ({ input: "inputs", global: "globals", secret: "secrets", claim: "claims" } as const)[call.kind];
      const values = tool.facts[key] as Facts["inputs"];
      const name = call.args[0];
      if (!Object.hasOwn(values, name)) fail(`tool ${tool.name} declares no ${call.kind} ${name}; declared: ${Object.keys(values).join(", ")}`);
      if (!getters[call.method].includes(values[name])) fail(`${call.kind} ${name} of tool ${tool.name} is ${values[name]}; ${call.method} does not read it`);
    }
  }
}
