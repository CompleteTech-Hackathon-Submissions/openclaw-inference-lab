"""One private target grant, one durable debit. Status never repairs or launches."""

import fcntl
import os
import re
import stat
import time

from . import Refused, digest, encode, grants, require

CHOICES = ('cuda_compare', 'guest_compare')
LIMIT = 20 * 1024


def _grant(inputs):
    g = grants.strict_json(grants.read_fixed(inputs / 'systems.json', 1024))
    require(type(g) is dict and set(g) == {'choice', 'run', 'until'}
            and type(g['choice']) is str and g['choice'] in CHOICES
            and type(g['run']) is str and re.fullmatch('[0-9a-f]{16}', g['run'])
            and grants.integer(g['until'], 1, int(time.time()) + 86400), 'invalid systems grant')
    return g


def _save(fd, name, body):
    data = (encode({'body': body, 'checksum': digest(body)}) + '\n').encode('ascii')
    require(len(data) <= LIMIT, 'systems evidence limit')
    scratch = name + '.next'
    out = os.open(scratch, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    with os.fdopen(out, 'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(out)
    os.replace(scratch, name, src_dir_fd=fd, dst_dir_fd=fd)
    os.fsync(fd)


def _load(path):
    record = grants.strict_json(grants.read_fixed(path, LIMIT))
    require(type(record) is dict and set(record) == {'body', 'checksum'}
            and type(record['body']) is dict and record['checksum'] == digest(record['body']),
            'invalid systems record')
    return record['body']


def _hold(reason):
    return dict(lane='systems', state='hold', reason=reason, offers=[], verified=False)


def _verify(lab, choice, debit, evidence):
    if choice == 'guest_compare':
        from . import systems_guest
        return systems_guest.verify(lab / 'guest', debit['baseline'], evidence)
    from . import systems_cuda
    require(debit['baseline'] is None, 'unexpected baseline')
    return systems_cuda.verify(evidence)


def _inspect(lab, grant):
    debit = _load(lab / 'debit.json')
    receipt = _load(lab / 'receipt.json')
    require(set(debit) == {'binding', 'baseline'} and debit['binding'] == digest(grant)
            and set(receipt) == {'debit', 'evidence'} and receipt['debit'] == digest(debit),
            'unbound systems evidence')
    if receipt['evidence'] is None:
        return _hold('unverified')
    checked = _verify(lab, grant['choice'], debit, receipt['evidence'])
    return dict(lane='systems', state='complete', choice=grant['choice'], offers=[],
                verified=True, restored=True, retained=False, **checked)


def _locked(fd, lab, inputs, request):
    grant = _grant(inputs)
    choice = grant['choice']
    trial = request['action'] == 'trial'
    if trial:
        require(request['choice'] == choice and request['run'] == grant['run'],
                'systems offer mismatch')
        grants.authorize(grant, 'trial')

    # Never clean up partial writes, replace an existing debit or adopt another study.
    files = set(os.listdir(fd))
    if choice == 'guest_compare':
        files.remove('guest')
    if files:
        require(not trial, 'systems grant spent or state uncertain')
        if files != {'debit.json', 'receipt.json'}:
            return _hold('incomplete')
        return _inspect(lab, grant)
    if time.time() >= grant['until']:
        return _hold('expired')

    baseline = None
    if choice == 'guest_compare':
        from . import systems_guest
        baseline = systems_guest.baseline(lab / 'guest')
    if not trial:
        return dict(lane='systems', state='ready', offers=[choice], run=grant['run'])

    debit = dict(binding=digest(grant), baseline=digest(baseline) if baseline else None)
    _save(fd, 'debit.json', debit)
    try:
        require(_grant(inputs) == grant and _load(lab / 'debit.json') == debit, 'binding changed')
        grants.authorize(grant, 'trial')
        if choice == 'guest_compare':
            evidence = systems_guest.launch(lab / 'guest', baseline)
        else:
            from . import systems_cuda
            evidence = systems_cuda.launch()
        _verify(lab, choice, debit, evidence)
    except Exception:
        # Never persist or forward driver, guest, process or filesystem diagnostics.
        evidence = None
    _save(fd, 'receipt.json', dict(debit=digest(debit), evidence=evidence))
    return _inspect(lab, _grant(inputs))


def dispatch(inputs, work, request):
    try:
        lab = grants.directory(work / 'systems')
        fd = os.open(lab, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o700, 'private writable study required')
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return _locked(fd, lab, inputs, request)
        finally:
            os.close(fd)
    except BlockingIOError:
        return _hold('busy')
    except Exception:
        if request['action'] == 'status':
            return _hold('unverified')
        raise Refused('systems trial refused or uncertain; inspect status, never retry') from None
