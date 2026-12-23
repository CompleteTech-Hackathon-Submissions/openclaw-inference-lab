// Offline registration harness, not a substitute for loading in real OpenClaw.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import plugin from '../index.mjs';

const tools = new Map();
plugin.register({registerTool(tool) {
  assert(!tools.has(tool.name));
  tools.set(tool.name, tool);
}});
const load = name => JSON.parse(readFileSync(new URL('../' + name, import.meta.url), 'utf8'));
async function invoke(action, args) {
  const result = await tools.get('device_lab_' + action).execute('offline', args);
  assert.deepEqual(result.details, JSON.parse(result.content[0].text));
  return result.details;
}

test('package, manifest and registered contracts agree', () => {
  const manifest = load('openclaw.plugin.json');
  const pkg = load('package.json');
  assert.equal(manifest.id, plugin.id);
  assert.equal(pkg.main, './index.mjs');
  assert.deepEqual(pkg.openclaw.extensions, [pkg.main]);
  assert.equal(tools.size, 6);
  assert.deepEqual([...tools.keys()].sort(), [...manifest.contracts.tools].sort());
  for (const tool of tools.values()) {
    assert.equal(tool.parameters.additionalProperties, false);
    assert.deepEqual(tool.parameters.properties.lane.enum, ['cpu', 'report']);
  }
});

test('rejects arbitrary command/path, extra action, unbounded count and malformed run', async () => {
  for (const args of [{lane:'cpu', path:'a'}, {lane:'cpu', command:'x'}, {lane:'report', action:'job'}, {lane:'other'}]) {
    assert.match((await invoke('status', args)).error, /Invalid/);
  }
  assert.match((await invoke('trial', {lane:'cpu', run:'a'.repeat(16), choice:'99'})).error, /Invalid/);
  assert.match((await invoke('restore', {lane:'report', run:'not-a-run'})).error, /Invalid/);
});

test('real isolated Python bridge: grant, baseline, measured CPU branch, job, reopened status', async t => {
  assert.notEqual(process.getuid(), 0, 'use a private non-root Linux sandbox');
  const dir = mkdtempSync(join(tmpdir(), 'lab-test-'));
  const saved = {};
  t.after(() => {
    for (const [key, value] of Object.entries(saved)) {
      if (value === undefined) delete process.env[key]; else process.env[key] = value;
    }
    rmSync(dir, {recursive:true, force:true});
  });
  for (const key of ['DEVICE_LAB_GRANTS', 'DEVICE_LAB_WORK']) {
    saved[key] = process.env[key];
    process.env[key] = join(dir, key);
    mkdirSync(process.env[key], {mode:0o700});
  }
  assert.ok((await invoke('status', {lane:'cpu'})).error, 'missing grant must refuse');
  const setup = fileURLToPath(new URL('../tools/prepare_offline.py', import.meta.url));
  execFileSync('/usr/bin/python3', ['-I', '-B', '-S', setup]);
  const lane = 'cpu';
  assert.equal((await invoke('status', {lane})).initialized, false);
  const initial = await invoke('baseline', {lane, min_pct:10});
  assert.equal(initial.error, undefined);
  assert.equal(initial.baseline.samples_ns.length, 12);
  const run = initial.run;
  const attempt = {lane, run, choice:'2'};
  assert.ok((await invoke('keep', attempt)).error, 'no retention without a trial');
  if (initial.baseline.offers.includes('2')) {
    const result = await invoke('trial', attempt);
    assert.equal(result.error, undefined);
    const evidence = result.trials['2'];
    assert.equal(evidence.control_ns.length, 12);
    assert.equal(evidence.candidate_ns.length, 12);
    assert.equal(evidence.passed, Object.values(evidence.checks).every(Boolean));
    assert.equal(result.event.before, result.event.after);
    if (evidence.passed) {
      const confirmed = await invoke('keep', attempt);
      assert.equal(confirmed.error, undefined);
      assert.equal(confirmed.workers, confirmed.confirmation.passed ? 2 : 1);
    }
  } else {
    assert.ok(['unstable_baseline', 'no_unused_worker_counts'].includes(initial.baseline.stop));
  }
  const state = await invoke('status', {lane});
  const receipt = await invoke('job', {lane, run});
  assert.equal(receipt.workers, state.workers);
  assert.notEqual(receipt.input_sha256, initial.sample_sha256);
  assert.ok(receipt.output_bytes > 0);
  if (state.workers !== 1) assert.equal((await invoke('restore', {lane, run})).workers, 1);
  assert.equal((await invoke('status', {lane})).verified, initial.original);
  const report = await invoke('baseline', {lane:'report', min_pct:20});
  assert.equal(report.baseline.samples_ns.length, 12);
  assert.equal((await invoke('job', {lane:'report', run:report.run})).answer_sha256, report.answer_sha256);
});
