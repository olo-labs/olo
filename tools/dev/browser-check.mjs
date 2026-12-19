// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// Contributor UI proof, using this installation's current credentials.
import { chromium, expect } from '@playwright/test';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const root = fileURLToPath(new URL('../../', import.meta.url));
const origin = 'http://127.0.0.1:8080';
const password = readFileSync(join(root, '.dev/contributor/credentials/admin/password.txt'), 'utf8')
  .replace(/^\uFEFF/u, '').replace(/[\r\n]+$/u, '');
const output = join(root, 'build/devcontainer');
mkdirSync(output, { recursive: true });
const report = join(output, 'browser-check.json');
// An unsuccessful run must not leave a previous passing report in place.
writeFileSync(report, JSON.stringify({ passed: false, origin }) + '\n');
rmSync(join(output, 'console.png'), { force: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(origin + '/console/');
  await expect(page.getByLabel('Password', { exact: true })).toBeVisible();
  await page.getByLabel('Username', { exact: true }).fill('admin');
  await page.getByLabel('Password', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Connect to workspace', exact: true }).click();
  const dashboard = page.getByRole('heading', { name: 'Your organization, at a glance', exact: true });
  await expect(dashboard).toBeVisible({ timeout: 30000 });
  await page.reload();
  await expect(dashboard).toBeVisible({ timeout: 30000 });
  await page.screenshot({ path: join(output, 'console.png'), fullPage: true });
  await page.getByRole('button', { name: 'Disconnect', exact: true }).click();
  await expect(page.getByLabel('Password', { exact: true })).toHaveValue('');
  writeFileSync(report, JSON.stringify({ passed: true, origin,
    checks: ['real Admin password login', 'dashboard', 'session refresh', 'logout clears password'] }, null, 2) + '\n');
  console.log('PASS contributor console: real login, dashboard, refresh and logout');
} finally {
  await browser.close();
}
