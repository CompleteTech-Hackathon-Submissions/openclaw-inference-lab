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
  const result = await tools.get('inference_lab_' + action).execute('offline', args);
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
    const systems = ['inference_lab_trial', 'inference_lab_status'].includes(tool.name);
    assert.deepEqual(tool.parameters.properties.lane.enum,
      ['cpu', 'report', 'inference', ...(systems ? ['systems'] : [])]);
    if (tool.parameters.properties.choice) {
      assert.deepEqual(tool.parameters.properties.choice.enum,
        ['2', '3', '4', 'narrow', 'cover', 'pooled', 'packed', 'dense_pin', 'packed_pin',
          ...(tool.name === 'inference_lab_trial' ? ['cuda_compare', 'guest_compare'] : [])]);
    }
  }
});

test('rejects arbitrary command/path, extra action, unbounded count and malformed run', async () => {
  for (const args of [{lane:'cpu', path:'a'}, {lane:'cpu', command:'x'}, {lane:'report', action:'job'}, {lane:'other'}]) {
    assert.match((await invoke('status', args)).error, /Invalid/);
  }
  assert.match((await invoke('trial', {lane:'cpu', run:'a'.repeat(16), choice:'99'})).error, /Invalid/);
  assert.match((await invoke('restore', {lane:'report', run:'not-a-run'})).error, /Invalid/);
  const run = 'a'.repeat(16);
  for (const [lane, choice] of [['inference','cover'], ['inference','2'], ['inference','dense'],
                                ['cpu','packed'], ['report','packed_pin']]) {
    assert.match((await invoke('trial', {lane, run, choice})).error, /Invalid/);
  }
  for (const extra of [{seed:32}, {run}, {min_pct:81}, {allow_pin:true}]) {
    assert.match((await invoke('baseline', {lane:'inference', min_pct:10, ...extra})).error, /Invalid/);
  }
});

test('systems: guarded status and trial only, matching the installed skill', async t => {
  sandbox(t); // both local roots configured, no boundary
  const lane = 'systems', run = '1'.repeat(16), choice = 'cuda_compare';
  const skill = readFileSync(new URL('../skills/inference-lab/SKILL.md', import.meta.url), 'utf8');
  const branch = skill.split('## Guarded systems only')[1].split('\n## ')[0];
  assert.deepEqual([...new Set(branch.match(/inference_lab_\w+/g))].sort(), ['inference_lab_status', 'inference_lab_trial']);
  for (const word of ['lane: systems', 'cuda_compare', 'guest_compare', 'boundary.bound=true', 'Never retry']) {
    assert.ok(branch.includes(word));
  }
  assert.match((await invoke('status', {lane})).error, /guarded route/);
  for (const offered of [choice, 'guest_compare']) {
    assert.match((await invoke('trial', {lane, run, choice:offered})).error, /guarded route/);
  }
  for (const [action, args] of [['keep', {run, choice}], ['restore', {run}], ['job', {run}],
      ['baseline', {min_pct:15}], ['status', {run}], ['trial', {run, choice:'packed'}],
      ['trial', {run, choice, device:0}], ['trial', {run, choice, lane:{toString:0}}],
      ['trial', {run, choice, lane:'inference'}]]) {
    assert.match((await invoke(action, {lane, ...args})).error, /Invalid/);
  }
  process.env.INFERENCE_LAB_BOUNDARY = join(process.env.INFERENCE_LAB_WORK, 'absent');
  assert.match((await invoke('status', {lane})).error, /Guarded route unavailable/);
});

function sandbox(t) {
  assert.notEqual(process.getuid(), 0, 'use a private non-root Linux sandbox');
  assert.equal(process.env.INFERENCE_LAB_BOUNDARY, undefined, 'local tests require an unset boundary');
  const dir = mkdtempSync(join(tmpdir(), 'lab-test-'));
  const saved = {INFERENCE_LAB_BOUNDARY: undefined};
  t.after(() => {
    for (const [key, value] of Object.entries(saved)) {
      if (value === undefined) delete process.env[key]; else process.env[key] = value;
    }
    rmSync(dir, {recursive:true, force:true});
  });
  for (const key of ['INFERENCE_LAB_GRANTS', 'INFERENCE_LAB_WORK']) {
    saved[key] = process.env[key];
    process.env[key] = join(dir, key);
    mkdirSync(process.env[key], {mode:0o700});
  }
  const setup = fileURLToPath(new URL('../tools/prepare_offline.py', import.meta.url));
  return () => execFileSync('/usr/bin/python3', ['-I', '-B', '-S', setup]);
}

test('real isolated Python bridge: grant, baseline, measured CPU branch, job, reopened status', async t => {
  const prepare = sandbox(t);
  assert.ok((await invoke('status', {lane:'cpu'})).error, 'missing grant must refuse');
  prepare();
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

test('inference: no fallback, real target decisions, checked job, private replay and undo', async t => {
  const prepare = sandbox(t);
  const lane = 'inference';
  assert.ok((await invoke('status', {lane})).error);
  prepare();
  process.env.INFERENCE_LAB_BOUNDARY = join(process.env.INFERENCE_LAB_WORK, 'missing.json');
  assert.ok((await invoke('baseline', {lane, min_pct:10})).error);
  delete process.env.INFERENCE_LAB_BOUNDARY;
  const call = async (action, args = {}) => {
    const result = await invoke(action, {lane, ...args});
    assert.equal(result.error, undefined);
    const text = JSON.stringify(result);
    assert.ok(Buffer.byteLength(text) < 8192);
    assert.doesNotMatch(text, /sha256|"id"|"records"|"readings"|"until"|"seed"/);
    return result;
  };
  const first = await call('status');
  assert.equal(first.initialized, false, 'broken guarded route must not initialize local study');
  assert.ok(first.capabilities.profiles.includes('packed'));
  const base = await call('baseline', {min_pct:10});
  const run = base.run;
  assert.equal(base.at_control, true);
  assert.ok((await invoke('baseline', {lane, min_pct:10})).error);
  let expected = base.control;
  if (base.offers.includes('packed')) {
    const attempt = {run, choice:'packed'};
    assert.ok((await invoke('keep', {lane, ...attempt})).error);
    const trial = await call('trial', attempt);
    assert.equal(trial.at_control, true);
    assert.equal(trial.event.outcome, 'rolled_back');
    assert.equal(trial.comparisons.at(-1).passed, trial.eligible.includes(attempt.choice));
    if (trial.eligible.includes(attempt.choice)) {
      const confirmed = await call('keep', attempt);
      const decision = confirmed.comparisons.at(-1);
      assert.equal(decision.action, 'keep');
      assert.equal(decision.passed, Object.values(decision.checks).every(Boolean));
      if (decision.passed) expected = attempt.choice;
    }
  }
  assert.equal((await call('status')).incumbent, expected);
  const job = (await call('job', {run})).last_job;
  assert.equal(job.profile, expected);
  assert.equal(job.correct, 128);
  assert.ok(job.output_verified && job.wall_ns > 0);
  assert.ok((await invoke('job', {lane, run})).error);
  assert.equal((await call('restore', {run})).at_control, true);
  const final = await call('status');
  assert.ok(final.restored && final.verified && final.at_control);
  assert.deepEqual(final.last_job, job);
  const py = ['-B', '-m', 'inference_lab.inference'];
  const root = fileURLToPath(new URL('../', import.meta.url));
  const input = execFileSync('/usr/bin/python3', [...py, '--lab', join(process.env.INFERENCE_LAB_WORK, lane), 'inspect'], {cwd:root});
  const replay = JSON.parse(execFileSync('/usr/bin/python3', [...py, 'replay'], {cwd:root, input}));
  assert.equal(replay.run, run);
  assert.equal(replay.state.original, replay.state.verified);
});
