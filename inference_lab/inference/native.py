"""Granted adapter shared by the isolated local bridge and the forced SSH command."""

from dataclasses import dataclass
from pathlib import Path
import time

from .. import digest, grants, require, store
from . import envelope, lab, ledger, model


def spent(view, action):
    # Count durable admissions, not just successes or the current incumbent's epoch.
    return sum(row['event'].get('action') == action for row in view['records'])


@dataclass(frozen=True)
class Admission:
    inputs: Path
    grant: dict
    binding: str
    action: str

    def guard(self, recovery=False):
        # Under the lane lock, immediately before intent and again before publication.
        current, binding, _ = grants.load(self.inputs, 'inference')
        require(binding == self.binding, 'inference grant changed')
        grants.authorize(current, 'status' if recovery else self.action)

    def check(self, view, request):
        spec, g = view['spec'], self.grant
        require(spec['seed'] == g['seed'] and digest(spec['model']) == g['model_sha256']
                and spec['min_pct'] >= g['min_pct'], 'study does not match grant')
        if self.action == 'status':
            return
        require(not view['state']['pending'], 'unfinished intent; use status first')
        require(request['run'] == spec['run'], 'stale inference run')
        if self.action in ('trial', 'keep'):
            require(g['allow_pin'] or not model.PROFILES[request['choice']][1], 'pinning not granted')
        if self.action == 'trial':
            require(spent(view, 'trial') < g['max_trials'], 'trial budget exhausted')
        if self.action == 'job':
            require(not spent(view, 'job'), 'inference job already admitted')


def pick(obj, *keys):
    return {k: obj[k] for k in keys if k in obj}


def event(decision):
    return pick(decision, 'action', 'choice', 'before', 'after', 'outcome', 'passed')


def comparison(decision):
    result = event(decision)
    if 'checks' in decision:
        result.update(pick(decision, 'checks', 'wins', 'paired_median_bp', 'interval_bp', 'sign_tail'))
        for side in ('A', 'B'):
            result[side] = pick(decision[side], 'median_ns', 'cpu_median_ns', 'mad_ns')
    return result


def receipt(view):
    for decision in view['decisions']:
        if decision['action'] == 'job' and decision['outcome'] == 'completed':
            raw = view['records'][decision['seq'] - 1]['event']['raw']
            return {**pick(decision, 'profile', 'correct', 'digits', 'digits_per_second'),
                    **pick(raw['sample'], 'wall_ns', 'cpu_ns'), 'meters': len(raw['readings']),
                    'output_verified': True}
    return None


def compact(grant, env, view=None):
    # Explicit projection. No raw ledger, readings, fingerprints, grant IDs or dates.
    limits = pick(grant, 'min_pct', 'max_trials', 'allow_keep', 'allow_job', 'allow_pin')
    limits['expired'] = time.time() >= grant['until']
    caps = pick(env, 'os', 'arch', 'affinity_cpus', 'cpu_upper_mcpu', 'quota_mcpu', 'cpu_v2',
                'memory_max_bytes', 'memory_v2', 'address_limit_bytes', 'pin_conditional',
                'display_pci', 'display_driver_links', 'drm_render_nodes', 'gpu_compute',
                'driver_changes', 'kernel_changes')
    caps['profiles'] = [name for name, (_, pin) in model.PROFILES.items()
                        if not pin or (grant['allow_pin'] and env['pin_conditional'])]
    caps.update(tuning_digits=len(model.TUNE.rows), job_digits=len(model.JOB.rows))
    reply = dict(lane='inference', initialized=view is not None, grant=limits, capabilities=caps)
    if view is None:
        return reply
    spec, state, live = view['spec'], view['state'], view['live']
    verified = live['verified'] == state['active'] == state['verified']
    usable = verified and live['same_envelope'] and not limits['expired']
    remaining = grant['max_trials'] - spent(view, 'trial')
    reply.update(run=spec['run'], goal={'min_pct': spec['min_pct']}, verified=verified,
                 at_control=verified and state['original'] == state['active'],
                 same_envelope=live['same_envelope'], trials_remaining=remaining,
                 offers=[p for p in state['offers'] if p in caps['profiles']] if usable and remaining > 0 else [],
                 eligible=state['eligible'] if usable and grant['allow_keep'] else [],
                 job_available=usable and grant['allow_job'] and not spent(view, 'job'),
                 last_job=receipt(view), event=event(view['decisions'][-1]),
                 comparisons=[comparison(d) for d in view['decisions'] if d['action'] in ('trial', 'keep')],
                 **pick(state, 'control', 'incumbent', 'baseline', 'reference', 'restored'))
    return reply


def dispatch(inputs, work, grant, binding, request):
    action = request['action']
    admission = Admission(inputs, grant, binding, action)
    core = {k: v for k, v in request.items() if k != 'lane'}
    if action == 'status':
        core['action'] = 'inspect'
    if action == 'baseline':
        core['seed'] = grant['seed']
    ledger.validate_request(core)
    directory = grants.directory(work / 'inference')
    new = not any(directory.iterdir())
    with store.private_lab(directory, create=new) as path:
        admission.guard()
        require(new or action != 'baseline', 'inference baseline already admitted')
        require(not new or action in ('status', 'baseline'), 'need an inference baseline')
        snapshot = envelope.capture()
        if new and action == 'status':
            return compact(grant, snapshot[0])
        if new:
            view = lab.baseline(path, core, snapshot, admission)
        else:
            with store.connect(path) as db:
                view = lab.operate(db, core, snapshot, admission)
        return compact(grant, snapshot[0], view)
