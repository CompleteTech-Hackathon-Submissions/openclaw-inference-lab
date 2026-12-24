"""One bounded phase on a disposable worker. No settings survive thread exit."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
import time

from .. import Refused, digest, require
from . import envelope, fields, integer, model

N = 16
LIMIT_NS = 20_000_000_000
OUTPUT = {name: digest((batch.scores, batch.labels))
          for name, batch in [('tune', model.TUNE), ('job', model.JOB)]}


def schedule(seed, choice, confirm):
    # Balance position exactly; independently time confirmation in the reverse order.
    first = int(digest([seed, choice])[:8], 16) ^ int(confirm)
    return ['BA' if (first + i) % 2 else 'AB' for i in range(N)]


@contextmanager
def placement(pin, mask):
    if not pin:
        yield
        return
    require(mask and len(mask) > 1 and envelope.affinity() == mask, 'affinity unavailable')
    target = {min(mask)}
    try:
        try:
            os.sched_setaffinity(0, target)  # Linux: calling thread only.
        except (AttributeError, OSError, NotImplementedError) as exc:
            raise Refused('affinity unavailable') from exc
        require(envelope.affinity() == target, 'affinity readback failed')
        yield
    finally:
        if envelope.affinity() != mask:
            os.sched_setaffinity(0, mask)
        require(envelope.affinity() == mask, 'affinity restoration failed')


def usage():
    try:
        r = envelope.resource
        return r.getrusage(r.RUSAGE_SELF)
    except (AttributeError, OSError, ValueError):
        return None


def sample(name, batch, mask):
    kernel, pin = model.PROFILES[name]
    before = usage()
    cpu = time.process_time_ns()
    start = time.perf_counter_ns()
    with placement(pin, mask):
        result = model.infer(kernel, batch.rows)
    elapsed = time.perf_counter_ns() - start
    cpu = time.process_time_ns() - cpu
    after = usage()
    output = model.verify(batch, result)
    costs = None
    if before is not None and after is not None:
        costs = dict(peak_rss_kib=after.ru_maxrss, minor_faults=after.ru_minflt - before.ru_minflt,
                     major_faults=after.ru_majflt - before.ru_majflt,
                     voluntary_switches=after.ru_nvcsw - before.ru_nvcsw,
                     involuntary_switches=after.ru_nivcsw - before.ru_nivcsw)
    return dict(wall_ns=elapsed, cpu_ns=cpu, costs=costs, output_sha256=output,
                placement='restored' if pin else 'unchanged'), result[1]


def validate_sample(raw, name, batch='tune'):
    fields(raw, 'wall_ns', 'cpu_ns', 'costs', 'output_sha256', 'placement')
    require(integer(raw['wall_ns'], 1, LIMIT_NS) and integer(raw['cpu_ns'], 1, LIMIT_NS)
            and raw['placement'] == ('restored' if model.PROFILES[name][1] else 'unchanged')
            and raw['output_sha256'] == OUTPUT[batch], 'invalid measurement or output')
    if raw['costs'] is not None:
        fields(raw['costs'], 'peak_rss_kib', 'minor_faults', 'major_faults',
               'voluntary_switches', 'involuntary_switches')
        require(all(integer(x, 0, 2**63 - 1) for x in raw['costs'].values()), 'invalid usage')


def _collect(action, incumbent, choice, seed, mask):
    require(envelope.affinity() == mask, 'worker affinity changed')
    deadline = time.monotonic_ns() + LIMIT_NS

    def take(profile):
        raw, _ = sample(profile, model.TUNE, mask)
        require(time.monotonic_ns() < deadline, 'phase time budget exceeded')
        return raw

    if action == 'job':
        raw, labels = sample(incumbent, model.JOB, mask)
        require(time.monotonic_ns() < deadline, 'phase time budget exceeded')
        result = {'sample': raw, 'readings': model.readings(labels)}
    elif action == 'baseline':
        take(incumbent)
        result = {'samples': [take(incumbent) for _ in range(N)]}
    else:
        require(action in ('trial', 'keep'), 'unknown comparison')
        order = schedule(seed, choice, action == 'keep')
        profiles = {'A': incumbent, 'B': choice}
        result = {'order': order, 'A': [], 'B': []}
        for side in order[0]:
            take(profiles[side])
        for pair in order:
            for side in pair:
                result[side].append(take(profiles[side]))
    require(envelope.affinity() == mask, 'worker affinity changed')
    return result


def isolated(fn, *args):
    # Even a failed restore cannot strand the controller on a different CPU.
    with ThreadPoolExecutor(max_workers=1) as worker:
        return worker.submit(fn, *args).result()


def collect(action, incumbent, choice, seed, mask):
    return isolated(_collect, action, incumbent, choice, seed, mask)


def fingerprint(name):
    return digest([model.MODEL, name, OUTPUT])


def verify(name, mask):
    def check():
        kernel, pin = model.PROFILES[name]
        require(envelope.affinity() == mask, 'worker affinity changed')
        with placement(pin, mask):
            for key, batch in (('tune', model.TUNE), ('job', model.JOB)):
                actual = model.verify(batch, model.infer(kernel, batch.rows))
                require(actual == OUTPUT[key], 'inference oracle mismatch')
        require(envelope.affinity() == mask, 'worker affinity changed')
        return fingerprint(name)
    return isolated(check)
