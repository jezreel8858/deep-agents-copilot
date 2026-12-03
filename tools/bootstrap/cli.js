#!/usr/bin/env node
'use strict';

const path = require('node:path');
const { spawnSync } = require('node:child_process');

const python = process.env.DAC_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const root = path.resolve(__dirname, '..', '..');
const result = spawnSync(python, ['-B', '-X', 'utf8', '-m', 'tools.bootstrap', ...process.argv.slice(2)], {
  cwd: root,
  stdio: 'inherit',
});

if (result.error) {
  const output = {
    schema_version: 1,
    status: 'BLOCKED',
    issues: [{ code: 'PYTHON_UNAVAILABLE' }],
  };
  process.stdout.write(JSON.stringify(output) + '\n');
}
process.exitCode = result.status ?? 1;
