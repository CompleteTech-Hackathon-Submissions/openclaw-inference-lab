"""Synthetic regressions using the registered tools, real supervisor and real SSH."""

from collections import Counter
import csv
import hashlib
import json

from inference_lab import require
from .checks import Tools, negative_controls


def check_output(target, receipt):
    source = target.directory / 'grants/report.csv'
    with source.open(encoding='utf-8', newline='') as stream:
        counts = Counter(r['outcome'] for r in csv.DictReader(stream)
                         if r['office'] == 'O07' and r['queue'] == 'support')
    raw = (target.directory / 'work/out/report.json').read_bytes()
    require(json.loads(raw) == {'group': 'outcome', 'counts': [list(x) for x in sorted(counts.items())]},
            'independent counts differ')
    require(receipt['outcome'] == 'published' and receipt['output_verified']
            and receipt['input_sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
            and receipt['output_sha256'] == hashlib.sha256(raw).hexdigest(), 'wrong job binding')


async def inference_exercise(supervisor, tools):
    # Verifier-only branch coverage. --serve never calls this or selects a profile.
    status = {'lane': 'inference', 'action': 'status'}
    baseline = {'lane': 'inference', 'action': 'baseline', 'min_pct': 10}
    initial = await tools.allowed(status)
    require(not initial['initialized'] and 'dense' in initial['capabilities']['profiles'],
            'missing inference capabilities')
    await tools.denied(baseline)
    await supervisor.switch('tune')
    base = await tools.allowed(baseline)
    require(base['at_control'] and base['verified'], 'unverified inference baseline')
    current = {'lane': 'inference', 'run': base['run']}
    job = {**current, 'action': 'job'}
    bad = '0' * 16 if base['run'] != '0' * 16 else '1' * 16
    await tools.inference_refused({**job, 'run': bad})
    expected = base['control']
    if base['offers']:
        attempt = {**current, 'choice': base['offers'][0]}
        keep = {**attempt, 'action': 'keep'}
        await tools.inference_refused(keep)
        trial = await tools.allowed({**attempt, 'action': 'trial'})
        require(trial['event']['outcome'] == 'rolled_back' and trial['at_control']
                and trial['comparisons'][-1]['passed'] == bool(trial['eligible']),
                'unproven inference trial')
        if trial['eligible']:
            await supervisor.switch('recover')
            await tools.denied(keep)
            await supervisor.switch('tune')
            confirmation = await tools.allowed(keep)
            result = confirmation['comparisons'][-1]
            require(result['action'] == 'keep' and result['passed'] == all(result['checks'].values()),
                    'missing fresh inference decision')
            if result['passed']:
                expected = attempt['choice']
    reopened = await tools.allowed(status)
    require(reopened['incumbent'] == expected and reopened['verified'], 'wrong inference incumbent')
    receipt = (await tools.allowed(job))['last_job']
    require(receipt['output_verified'] and receipt['profile'] == expected and receipt['wall_ns'] > 0
            and receipt['meters'] == 32 and receipt['digits'] == receipt['correct'] == 128,
            'bad inference receipt')
    await tools.inference_refused(job)
    await supervisor.switch('recover')
    await tools.allowed({**current, 'action': 'restore'})
    final = await tools.allowed(status)
    require(final['at_control'] and final['restored'] and final['verified'] and final['last_job'] == receipt
            and final['incumbent'] == base['control'], 'missing inference recovery proof')
    print('Inference job verified; recovery restored' if expected != base['control'] else
          'Inference job verified on control; no inference retention demonstrated', flush=True)


async def exercise(supervisor, decoy):
    await negative_controls(supervisor)
    tools = Tools(supervisor, decoy)
    status = {'lane': 'report', 'action': 'status'}
    baseline = {'lane': 'report', 'action': 'baseline', 'min_pct': 10}
    require(not (await tools.allowed(status))['initialized'], 'target was not disposable')
    await tools.denied(baseline)
    await supervisor.switch('tune')
    state = await tools.allowed(baseline)  # same body as the denied operation
    original = state['original']
    current = {'lane': 'report', 'run': state['run']}
    confirmed = False
    if 'cover' in state['baseline']['offers']:
        trial = await tools.allowed({**current, 'action': 'trial', 'choice': 'cover'})
        evidence = trial['trials']['cover']
        require(trial['event']['outcome'] == 'rolled_back' and trial['event']['after'] == original
                and trial['event']['before'] == original, 'trial did not restore control')
        print('Trial:', evidence, flush=True)
        if evidence['passed']:
            keep = {**current, 'action': 'keep', 'choice': 'cover'}
            await supervisor.switch('recover')
            await tools.denied(keep)  # valid passing choice, not a grant or schema refusal
            require((await tools.allowed(status))['verified'] == original, 'denied keep changed control')
            await supervisor.switch('tune')
            confirmation = (await tools.allowed(keep))['confirmation']
            print('Confirmation:', confirmation, flush=True)
            confirmed = confirmation['passed']
            if confirmed:
                for result in (evidence, confirmation):
                    require(len(result['control_ns']) == len(result['candidate_ns']) == 12
                            and result['winning_pairs'] >= 10 and all(result['checks'].values()),
                            'incomplete comparison evidence')
    else:
        print('No covering offer:', state['baseline'].get('stop'), flush=True)
    live = await tools.allowed(status)
    require(live['verified'] == live['active'] and live['answer_sha256'] == state['answer_sha256'],
            'reopen proof mismatch')
    if confirmed:
        require(live['installed'] == 'cover' and live['verified'] != original
                and 'lab_cover' in ' '.join(live['current_plan']), 'confirmed index not active')
    else:
        require(live['installed'] is None and live['verified'] == original, 'unverified retention')
    job = await tools.allowed({**current, 'action': 'job'})
    require(job['active'] == live['verified'] and job['installed'] == live['installed'], 'job profile mismatch')
    check_output(tools.target, job)
    await supervisor.switch('recover')
    await tools.denied({'lane': 'cpu', 'action': 'baseline', 'min_pct': 10})
    if confirmed:
        undo = await tools.allowed({**current, 'action': 'restore'})
        require(undo['event']['before'] == live['active'] and undo['event']['after'] == original,
                'undo did not restore control')
    final = await tools.allowed(status)
    require(final['installed'] is None and final['verified'] == original
            and final['current_plan'] == state['baseline']['plan'] and final['pending'] is None
            and final['last_job']['job_id'] == job['job_id'], 'final recovery proof mismatch')
    check_output(tools.target, final['last_job'])
    await inference_exercise(supervisor, tools)
    await tools.outage()
    if not confirmed:
        print('INCONCLUSIVE: no confirmed change; no retained-index undo exercised')
        return 3
    print('PASS: real proxy denials, forced SSH tuning, checked report and recovery-only undo')
    return 0
