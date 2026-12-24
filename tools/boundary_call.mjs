// Verifier only: invoke ONE registered tool with JSON from stdin. No planning here.
import plugin from '../index.mjs';
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';

assert.ok(Object.hasOwn(process.env, 'INFERENCE_LAB_BOUNDARY'));
const tools = new Map();
plugin.register({registerTool: tool => tools.set(tool.name, tool)});
assert.equal(tools.size, 6);
const {action, ...params} = JSON.parse(readFileSync(0, 'utf8'));
const result = await tools.get('inference_lab_' + action).execute('boundary-test', params);
assert.deepEqual(result.details, JSON.parse(result.content[0].text));
console.log(JSON.stringify(result.details));
