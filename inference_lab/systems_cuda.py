"""Fixed CUDA child and CPU-only verification of its private evidence."""

import os
from pathlib import Path
import selectors
import subprocess
import sys
import time

from . import encode, grants, require


def _output(child, limit):
    deadline = time.monotonic() + 30
    data = bytearray()
    with selectors.DefaultSelector() as ready:
        ready.register(child.stdout, selectors.EVENT_READ)
        while True:
            require(ready.select(deadline - time.monotonic()), 'CUDA child timeout')
            chunk = os.read(child.stdout.fileno(), limit + 1 - len(data))
            if not chunk:
                break
            data.extend(chunk)
            require(len(data) <= limit, 'oversized CUDA report')
    require(child.wait(timeout=deadline - time.monotonic()) == 0, 'CUDA child failed')
    return grants.strict_json(data)


def launch():
    from .cuda import MAX_JSON
    source = Path(__file__).resolve(strict=True).parents[1]
    require(Path(sys.executable).is_absolute(), 'trusted interpreter required')
    argv = [sys.executable, '-EsSB', '-m', 'inference_lab.cuda', '--run-private-disconnected']
    with subprocess.Popen(argv, cwd=source, env={'CUDA_CACHE_DISABLE': '1'},
                          stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          stdout=subprocess.PIPE) as child:
        try:
            return _output(child, MAX_JSON)
        finally:
            if child.poll() is None:
                child.kill()


def _equal(actual, expected):
    # In particular, true is not a count and 1 is not a verified gate.
    require(encode(actual) == encode(expected), 'inconsistent CUDA evidence')


def _ns(value):
    from .cuda.layout import LIMIT_NS
    require(grants.integer(value, 1, LIMIT_NS), 'invalid CUDA timing')
    return value


def _phase(phase, reference, seed):
    from .cuda import policy
    verdict = policy.decide(reference, phase['pairs'], seed)
    warmup = {arm: _ns(phase['warmup_ns'][arm]) for arm in 'AB'}
    _equal(phase, dict(state='passed' if verdict['passed'] else 'rejected', seed=seed,
                       pairs=phase['pairs'], warmup_ns=warmup, decision=verdict))
    return {k: verdict[k] for k in ('passed', 'failed', 'paired_median_bp', 'interval_bp')}


def verify(report):
    # Only Python constants, fixture contracts and arithmetic. No Driver, run or probe.
    from .cuda import _report, layout, policy
    from .inference import model

    ref = report['reference']
    samples = ref['samples_ns']
    reference = dict(state='measured', seed=3201, samples_ns=samples,
                     summary=policy.summary(samples), warmup_ns=_ns(ref['warmup_ns']))
    trial = _phase(report['trial'], samples, 3201)
    confirmation = None
    if trial['passed']:
        confirmation = _phase(report['confirmation'], samples, 3203)
    else:
        _equal(report['confirmation'], dict(state='not_run', reason='trial_rejected'))
    qualified = confirmation is not None and confirmation['passed']
    decision = 'qualified' if qualified else 'rejected'
    launches = 87 if trial['passed'] else 53
    labels = layout.MAX_ROWS * (launches - 1) + 128
    job = dict(state='verified', seed=3202, arm='B' if qualified else 'A', correct=128,
               wall_ns=_ns(report['job']['wall_ns']))
    restore = dict(state='verified', seed=3201, arm='A', wall_ns=_ns(report['restore']['wall_ns']))

    hardware = {key: report[key] for key in ('driver_api', 'multiprocessors',
                'free_after_workspace_mib', 'minimum_free_mib')}
    require(all(type(n) is int and n > 0 for n in hardware.values())
            and hardware['driver_api'] >= 11080
            and hardware['free_after_workspace_mib'] >= hardware['minimum_free_mib'] >= 768
            and encode(report['compute_capability']) in ('[8,0]', '[8,6]', '[8,9]'),
            'invalid CUDA admission')
    expected = _report()
    expected.update(status='complete', candidate=decision, cleanup='released', device_count=1,
                    compute_capability=report['compute_capability'], **hardware,
                    model={k: model.MODEL[k] for k in ('name', 'weights_sha256')},
                    fixtures=[model.MODEL['tune'], model.fixture(3203, 320, False).contract(),
                              model.MODEL['job']], prepack_ns=_ns(report['prepack_ns']),
                    elapsed_ns=_ns(report['elapsed_ns']), launches_attempted=launches,
                    verified_readbacks=launches, labels_checked=labels, logits_checked=10 * labels,
                    reference=reference, trial=report['trial'], confirmation=report['confirmation'],
                    job=job, restore=restore)
    _equal(report, expected)
    return dict(decision=decision, trial=trial, confirmation=confirmation, launches=launches,
                job=dict(profile='packed' if qualified else 'dense', correct=128, verified=True))
