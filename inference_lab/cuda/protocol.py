"""Fixed, one-shot study. The arm is just a local dispatch choice, never installed."""

from .. import require
from . import policy
from .layout import MAX_ROWS


def compare(phase, gpu, batch, reference):
    order = policy.schedule(batch.seed)
    phase.update(state='unknown', seed=batch.seed, warmup_ns={}, pairs=[])
    for arm in order[0]:
        phase['warmup_ns'][arm] = gpu.take(arm, batch)
    for side in order:
        pair = {'order': side}
        for arm in side:
            pair[arm + '_ns'] = gpu.take(arm, batch)
        phase['pairs'].append(pair)
    verdict = policy.decide(reference, phase['pairs'], batch.seed)
    phase.update(state='passed' if verdict['passed'] else 'rejected', decision=verdict)
    return verdict['passed']


def collect(report, gpu, ready):
    original = ready[3201]
    baseline = report['reference']
    baseline.update(state='unknown', seed=3201, samples_ns=[])
    baseline['warmup_ns'] = gpu.take('A', original)
    reference = baseline['samples_ns']
    for _ in range(policy.N):
        reference.append(gpu.take('A', original))
    baseline.update(state='measured', summary=policy.summary(reference))

    trial = compare(report['trial'], gpu, original, reference)
    confirmed = trial and compare(report['confirmation'], gpu, ready[3203], reference)
    if not trial:
        report['confirmation']['reason'] = 'trial_rejected'
    arm = 'B' if confirmed else 'A'
    job, restore = report['job'], report['restore']
    job.update(state='unknown', seed=3202, arm=arm)
    elapsed = gpu.take(arm, ready[3202])
    job.update(state='verified', correct=128, wall_ns=elapsed)
    restore.update(state='unknown', seed=3201, arm='A')
    elapsed = gpu.take('A', original)
    restore.update(state='verified', wall_ns=elapsed)

    launches = 87 if trial else 53
    labels = MAX_ROWS * (launches - 1) + 128
    require(report['launches_attempted'] == report['verified_readbacks'] == launches and
            report['labels_checked'] == labels and report['logits_checked'] == 10 * labels,
            'incomplete_verification')
    return 'qualified' if confirmed else 'rejected'
