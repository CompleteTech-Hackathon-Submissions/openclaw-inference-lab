"""Operator-local adapter. An incumbent is a recipe for later jobs, not a host setting."""

import os
import sys

from .. import Refused, digest, require, store
from . import envelope, fields, ledger, measure, model, policy


def binding(mask):
    return digest(sorted(mask) if mask else None)


def local_seal(head, private):
    # Keep OC-020 standalone seals compatible. Neither private binding enters public replay.
    parts = [head, private['mask_binding']]
    if 'grant_binding' in private:
        parts.append(private['grant_binding'])
    return digest(parts)


def load(db):
    require(db.execute('PRAGMA quick_check(1)').fetchone() == ('ok',), 'database check failed')
    definition = store.definition(db)
    if 'grant_binding' in definition:
        fields(definition, 'spec', 'mask_binding', 'grant_binding')
    else:
        fields(definition, 'spec', 'mask_binding')
    spec = definition.pop('spec')
    records = []
    for row in store.history(db):
        saved = row['state']
        fields(saved, 'head', 'event', 'local')
        require(saved['local'] == local_seal(saved['head'], definition),
                'private binding mismatch')
        records.append(dict(seq=row['seq'], head=saved['head'], event=saved['event']))
    return ledger.build(spec, records), definition


def extend(view, event):
    spec, records = view['spec'], view['records']
    return ledger.build(spec, records + [ledger.seal(spec, records, event)])


def save(db, view, bound):
    row = view['records'][-1]
    store.record(db, dict(head=row['head'], local=local_seal(row['head'], bound)), row['event'])


def live(view, same, proof):
    return dict(view, live=dict(same_envelope=same, verified=proof))


def baseline(path, request, snapshot, admission=None):
    env, mask = snapshot
    spec = dict(schema=ledger.SCHEMA, run=os.urandom(8).hex(), seed=request['seed'],
                min_pct=request['min_pct'], model=model.MODEL, rule=policy.RULE, envelope=env)
    raw = measure.collect('baseline', model.CONTROL, None, spec['seed'], mask)
    proof = measure.verify(model.CONTROL, mask)
    require(envelope.capture() == snapshot, 'execution envelope changed')
    view = extend(dict(spec=spec, records=[]), dict(action='baseline', verified=proof, **raw))
    bound = dict(mask_binding=binding(mask))
    if admission:
        bound['grant_binding'] = admission.binding
        admission.guard()
    store.reserve(path)
    with store.connect(path, new=True) as db:
        db.execute('BEGIN IMMEDIATE')
        store.create_tables(db, dict(spec=spec, **bound))
        save(db, view, bound)
        if admission:
            admission.guard()
        db.commit()
        return live(load(db)[0], True, proof)


def recheck(view, mask, same):
    state = view['state']
    if not same and model.PROFILES[state['incumbent']][1]:
        return None  # never pin on a different allocation
    try:
        proof = measure.verify(state['incumbent'], mask)
        return proof if proof == state['active'] else None
    except (Refused, OSError, RuntimeError):
        return None


def failure(exc):
    if isinstance(exc, KeyboardInterrupt):
        return 'interrupted'
    if isinstance(exc, Refused):
        if str(exc) == 'inference oracle mismatch':
            return 'oracle_mismatch'
        if 'affinity' in str(exc):
            return 'placement_failed'
        if str(exc) == 'execution envelope changed':
            return 'envelope_changed'
    return 'failure'


def reconcile(db, view, bound, mask, same, reason, admission=None):
    proof = recheck(view, mask, same)
    if view['state']['pending']:
        view = extend(view, dict(status=reason, verified=proof, raw=None))
        if admission:
            admission.guard(recovery=True)
        save(db, view, bound)
    return live(view, same, proof)


def operate(db, request, snapshot, admission=None):
    view, bound = load(db)
    spec, state = view['spec'], view['state']
    env, mask = snapshot
    same = env == spec['envelope'] and binding(mask) == bound['mask_binding']
    action = request['action']
    if admission:
        require(bound.get('grant_binding') == admission.binding, 'grant changed or unbound study')
        admission.check(view, request)
    elif 'grant_binding' in bound:
        require(action == 'inspect' and not state['pending'], 'use granted tools for changes or recovery')
    if action == 'inspect':
        return reconcile(db, view, bound, mask, same, 'recovered', admission)
    require(not state['pending'], 'unfinished intent; inspect first')
    pending = extend(view, request)  # validate and consume in memory before any mutation
    if action != 'restore':
        require(same, 'execution envelope changed')
        require(recheck(view, mask, same), 'incumbent verification failed')
    if admission:
        admission.guard()
    save(db, pending, bound)  # durable intent, no open write transaction during measurements
    try:
        raw = None if action == 'restore' else measure.collect(
            action, state['incumbent'], request.get('choice'), spec['seed'], mask)
        target, _ = ledger.result(spec, pending['state'], raw)
        proof = measure.verify(target, mask)
        if action != 'restore':
            require(envelope.capture() == snapshot, 'execution envelope changed')
        terminal = extend(pending, dict(status='complete', verified=proof, raw=raw))
        # One autocommitted row is both the decision and the only change of profile.
        if admission:
            admission.guard()
        save(db, terminal, bound)
        return live(load(db)[0], same, proof)
    except BaseException as exc:
        # A late signal may have arrived AFTER commit. Never overwrite a terminal result.
        db.rollback()
        durable, bound = load(db)
        if durable['state']['pending']:
            current, mask = envelope.capture()
            same = current == spec['envelope'] and binding(mask) == bound['mask_binding']
            reconcile(db, durable, bound, mask, same, failure(exc), admission)
        raise


def dispatch(directory, request):
    new = ledger.validate_request(request) == 'baseline'
    require(sys.platform == 'linux' and sys.version_info >= (3, 11), 'requires Linux and Python 3.11+')
    with store.private_lab(directory, create=new) as path:
        snapshot = envelope.capture()
        if new:
            return baseline(path, request, snapshot)
        with store.connect(path) as db:
            return operate(db, request, snapshot)
