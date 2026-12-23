import { execFile } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const localBridge = fileURLToPath(new URL('./native_bridge.py', import.meta.url));
const guardedBridge = fileURLToPath(new URL('./boundary_bridge.py', import.meta.url));
const profiles = {
  cpu: ['2', '3', '4'], report: ['narrow', 'cover'],
  inference: ['pooled', 'packed', 'dense_pin', 'packed_pin'],
};
const lane = { type: 'string', enum: Object.keys(profiles), description: 'Parallel gzip, grouped CSV report or synthetic meter inference.' };
const run = { type: 'string', pattern: '^[0-9a-f]{16}$', description: 'Current run from status, never a grant ID.' };
const choice = { type: 'string', enum: Object.values(profiles).flat(), description: 'One offered worker count, report index or inference profile. For keep use a passing choice only.' };
const min_pct = { type: 'integer', minimum: 10, maximum: 95, description: 'Required latency reduction, frozen for the grant. Inference: 10–80.' };
const actions = {
  status: ['Inspect grant, capabilities, offers, proofs and decisions. Reconcile an interrupted experiment first.', {lane}],
  baseline: ['Establish a baseline once. Only after a successful CPU keep, supply its run to start the next control round.', {lane, min_pct, run}],
  trial: ['Measure exactly one offered choice against the current control. Always roll back; inspect evidence before deciding.', {lane, run, choice}],
  keep: ['Only with operator permission and a passing trial: confirm afresh. Persist only on a second measured pass.', {lane, run, choice}],
  restore: ['Undo retained tuning, verify the original profile or report schema. Does not erase evidence or completed outputs.', {lane, run}],
  job: ['Use the active profile for the granted gzip input, report or separate meter readings. Return a receipt, not private output. One inference job per grant.', {lane, run}],
};

function response(value) {
  return { content: [{type: 'text', text: JSON.stringify(value)}], details: value };
}

function valid(action, args, properties, required) {
  if (!args || typeof args !== 'object' || Array.isArray(args)) return false;
  if (!required.every(k => Object.hasOwn(args, k))) return false;
  if (action === 'baseline' && args.lane === 'inference' &&
      (Object.hasOwn(args, 'run') || !Number.isInteger(args.min_pct) || args.min_pct > 80)) return false;
  if (Object.hasOwn(args, 'choice') && (!lane.enum.includes(args.lane) || !profiles[args.lane].includes(args.choice))) return false;
  return Object.entries(args).every(([k, v]) => {
    if (!Object.hasOwn(properties, k)) return false;
    const s = properties[k];
    if (s.enum) return s.enum.includes(v);
    if (s.pattern) return typeof v === 'string' && v.length === 16 && new RegExp(s.pattern).test(v);
    return Number.isInteger(v) && v >= s.minimum && v <= s.maximum;
  });
}

function invoke(action, args, signal) {
  // Presence selects the guarded route, even when empty or broken. Never retry locally.
  const guarded = Object.hasOwn(process.env, 'DEVICE_LAB_BOUNDARY');
  const bridge = guarded ? guardedBridge : localBridge;
  const env = guarded ? { DEVICE_LAB_BOUNDARY: process.env.DEVICE_LAB_BOUNDARY } :
    { DEVICE_LAB_GRANTS: process.env.DEVICE_LAB_GRANTS ?? '',
      DEVICE_LAB_WORK: process.env.DEVICE_LAB_WORK ?? '' };
  if (!guarded && (!env.DEVICE_LAB_GRANTS || !env.DEVICE_LAB_WORK)) {
    return response({error: 'Operator roots are not configured.'});
  }
  return new Promise(resolve => {
    // Fixed interpreter and reviewed entry only. Never invoke a shell or inherit secrets.
    const child = execFile('/usr/bin/python3', ['-I', '-B', '-S', bridge],
      { env, timeout: 60000, killSignal: 'SIGKILL', maxBuffer: 131072, signal: signal ?? undefined },
      (err, stdout) => {
        const failed = {error: 'Bridge unavailable or interrupted. Check status before proceeding.'};
        try {
          const value = JSON.parse(stdout);
          resolve(response(err && !(err.code === 2 && value.error) ? failed : value));
        } catch {
          resolve(response(failed));
        }
      });
    child.stdin.on('error', () => {}); // callback handles a failed/aborted child
    child.stdin.end(JSON.stringify({...args, action}));
  });
}

export default {
  id: 'device-lab',
  name: 'Device Lab',
  description: 'Granted experiments for CPU compression, CSV reports and synthetic meter inference.',
  register(api) {
    for (const [action, [description, properties]] of Object.entries(actions)) {
      const required = Object.keys(properties).filter(k => !(action === 'baseline' && k === 'run'));
      api.registerTool({
        name: `device_lab_${action}`,
        label: `Device Lab: ${action}`,
        description,
        parameters: {type: 'object', properties, required, additionalProperties: false},
        async execute(_toolCallId, params, signal) {
          if (!valid(action, params, properties, required)) return response({error: 'Invalid Device Lab arguments.'});
          return invoke(action, params, signal);
        },
      });
    }
  },
};
