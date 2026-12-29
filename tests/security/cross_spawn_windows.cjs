// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
// Run after npm ci --ignore-scripts in the current TypeScript compatibility pins.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const project = path.resolve(__dirname, '../../tool-sdk/spec/sdk-compat/2026-10-10/pins/typescript');
const spawn = require(path.join(project, 'node_modules/cross-spawn'));
const windows = { skip: process.platform !== 'win32' && 'Windows batch-file behavior requires Windows' };

function fixture(t) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'olo-cross-spawn-'));
  t.after(() => fs.rmSync(directory, { recursive: true, force: true }));
  fs.writeFileSync(path.join(directory, 'capture.cjs'), 'process.stdout.write(JSON.stringify(process.argv.slice(2)));\n');
  const command = path.join(directory, 'forward.cmd');
  fs.writeFileSync(command, `@"${process.execPath}" "%~dp0capture.cjs" %*\r\n`);
  return command;
}

function call(command, args) {
  return spawn.sync(command, args, { encoding: 'utf8', timeout: 5000, windowsHide: true });
}

test('ordinary batch arguments retain exact values and boundaries', windows, t => {
  const command = fixture(t);
  const args = ['plain', 'two words', '', 'double"quote', 'caret^amp&pipe|', '%OLO_FICTIONAL_VALUE%'];
  const result = call(command, args);
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), args);
});

test('quoted shell metacharacters remain one argument, never another command', windows, t => {
  const command = fixture(t);
  const args = ['" & echo OLO_UNEXPECTED_COMMAND & "'];
  const result = call(command, args);
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), args);
});

test('unrepresentable batch line breaks are refused before a child is started', windows, t => {
  const command = fixture(t);
  for (const value of ['one\ntwo', 'one\rtwo', 'one\r\ntwo']) {
    assert.throws(() => call(command, [value]), TypeError);
  }
});
