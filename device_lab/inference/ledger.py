"""Versioned public evidence. Journal only observations and intents, never trust saved verdicts."""

import re

from .. import digest, encode, require
from . import envelope, fields, integer, measure, model, policy

SCHEMA = 'device-lab.inference.v1'
FAILURES = ('interrupted', 'recovered', 'oracle_mismatch', 'placement_failed', 'envelope_changed', 'failure')


def validate_request(request):
    require(type(request) is dict, 'invalid request')
    action = request.get('action')
    require(type(action) is str and action in ('inspect', 'baseline', 'trial', 'keep', 'restore', 'job'),
            'invalid action')
    if action == 'inspect':
        fields(request, 'action')
    elif action == 'baseline':
        fields(request, 'action', 'seed', 'min_pct')
        require(integer(request['seed'], 0, 2**32 - 1) and integer(request['min_pct'], 5, 80),
                'invalid seed or goal')
    else:
        if action in ('trial', 'keep'):
            fields(request, 'action', 'run', 'choice')
            choice = request['choice']
            require(type(choice) is str and choice in model.PROFILES and choice != model.CONTROL,
                    'unknown challenger')
        else:
            fields(request, 'action', 'run')
        require(type(request['run']) is str and re.fullmatch('[0-9a-f]{16}', request['run']), 'invalid run')
    return action


def seal(spec, records, event):
    previous = records[-1]['head'] if records else digest(spec)
    seq = len(records) + 1
    return dict(seq=seq, event=event, head=digest([previous, seq, event]))


def initialize(spec, baseline):
    fields(spec, 'schema', 'run', 'seed', 'min_pct', 'model', 'rule', 'envelope')
    validate_request(dict(action='baseline', seed=spec['seed'], min_pct=spec['min_pct']))
    validate_request(dict(action='job', run=spec['run']))
    require(spec['schema'] == SCHEMA and encode(spec['model']) == encode(model.MODEL)
            and encode(spec['rule']) == encode(policy.RULE), 'different inference contract')
    env = spec['envelope']
    envelope.validate(env)
    require(env['os'] == 'linux', 'unsupported study platform')
    fields(baseline, 'action', 'samples', 'verified')
    control = model.CONTROL
    original = measure.fingerprint(control)
    require(baseline['action'] == 'baseline' and baseline['verified'] == original, 'bad control proof')
    ref = policy.summary(baseline['samples'], control)
    offers = [name for name, (_, pin) in model.PROFILES.items()
              if name != control and (not pin or env['pin_conditional']) and ref['stable']]
    return dict(control=control, original=original, incumbent=control, active=original, verified=original,
                baseline=ref, reference=ref, offers=offers, eligible=[], pending=None, restored=False, job_done=False)


def begin(spec, state, intent):
    action = validate_request(intent)
    require(action in ('trial', 'keep', 'job', 'restore') and intent['run'] == spec['run'], 'stale run')
    if action == 'trial':
        require(intent['choice'] in state['offers'], 'trial not offered or consumed')
        state['offers'].remove(intent['choice'])
    elif action == 'keep':
        require(intent['choice'] in state['eligible'], 'need a passing trial against this incumbent')
        state['eligible'] = []
    elif action == 'restore':
        require(not state['restored'], 'already restored')
    else:
        require(not state['job_done'] and state['verified'], 'job consumed or unverified')
        state['job_done'] = True
    state['pending'] = intent


def result(spec, state, raw):
    intent = state['pending']
    action, choice = intent['action'], intent.get('choice')
    current = state['incumbent']
    if action == 'restore':
        require(raw is None, 'unexpected restore data')
        return model.CONTROL, {'outcome': 'restored'}
    if action == 'job':
        return current, {'outcome': 'completed', **policy.job(raw, current)}
    verdict = policy.decide(raw, current, choice, spec['seed'], action == 'keep',
                            state['reference'], spec['min_pct'])
    retain = action == 'keep' and verdict['passed']
    return (choice if retain else current), {'outcome': 'kept' if retain else 'rolled_back', **verdict}


def finish(spec, state, event):
    fields(event, 'status', 'raw', 'verified')
    intent, before = state['pending'], state['incumbent']
    action = intent['action']
    if event['status'] == 'complete':
        after, decision = result(spec, state, event['raw'])
        require(event['verified'] == measure.fingerprint(after), 'profile proof mismatch')
        if action == 'trial' and decision['passed']:
            state['eligible'].append(intent['choice'])
        if decision['outcome'] == 'kept':
            state.update(reference=decision['B'], job_done=False)
        if action == 'restore':
            state.update(offers=[], eligible=[], restored=True, job_done=False, reference=state['baseline'])
    else:
        require(event['status'] in FAILURES and event['raw'] is None
                and event['verified'] in (None, state['active']), 'invalid recovery')
        after, decision = before, {'outcome': event['status']}
        if event['verified'] is None:
            state.update(offers=[], eligible=[])
    if action == 'keep' and decision['outcome'] != 'kept':
        state.update(offers=[], eligible=[])
    state.update(incumbent=after, active=measure.fingerprint(after), pending=None, verified=event['verified'])
    return {**intent, 'before': before, 'after': after, 'verified': event['verified'], **decision}


def build(spec, records):
    require(type(records) is list and records, 'missing baseline')
    state, decisions = None, []
    for i, row in enumerate(records):
        fields(row, 'seq', 'head', 'event')
        event = row['event']
        require(integer(row['seq'], 1, len(records)) and row == seal(spec, records[:i], event),
                'journal chain mismatch')
        if i == 0:
            state = initialize(spec, event)
            decisions.append(dict(seq=1, action='baseline', profile=model.CONTROL,
                                  outcome='ready' if state['offers'] else 'inconclusive', **state['reference']))
        elif state['pending'] is None:
            begin(spec, state, event)
        else:
            decisions.append(dict(seq=i + 1, **finish(spec, state, event)))
    return dict(spec=spec, records=records, decisions=decisions, state=state)


def replay(report):
    """Offline consistency, not proof of provenance or verification on the replay host."""
    fields(report, 'spec', 'records', 'decisions', 'state', 'live')
    view = build(report['spec'], report['records'])
    live = report['live']
    fields(live, 'same_envelope', 'verified')
    require(type(live['same_envelope']) is bool and live['verified'] in (None, view['state']['active'])
            and view['state']['pending'] is None and encode(report) == encode(dict(view, live=live)),
            'report does not replay')
    return dict(replayed=True, head=view['records'][-1]['head'], run=view['spec']['run'],
                decisions=view['decisions'], state=view['state'])
