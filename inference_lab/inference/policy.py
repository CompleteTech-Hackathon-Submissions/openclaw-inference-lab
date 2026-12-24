"""Pure policy. Recalculate every verdict from validated observations, including on reopen."""

from fractions import Fraction
from math import ceil, comb, floor
from statistics import median

from .. import require
from . import fields, measure, model

N = measure.N
RULE = dict(pairs=N, warmups_per_profile=1, floor_ns=50_000, stable_within_pct=20,
            phase_limit_ns=measure.LIMIT_NS, quality='exact_logits_and_labels',
            quorum=14, goal_wins_per_order=7, control_drift_pct=20, cpu_overhead_pct=10,
            interval_ranks=[3, 14], interval_coverage=[2**N - 2 * sum(comb(N, i) for i in range(3)), 2**N],
            decision='paired-sign-v1', unit='ns/batch')


def summary(samples, profile):
    require(type(samples) is list and len(samples) == N, 'incomplete series')
    for sample in samples:
        measure.validate_sample(sample, profile)
    wall = [s['wall_ns'] for s in samples]
    center = median(wall)
    deviations = [abs(x - center) for x in wall]
    stable = sum(100 * x <= RULE['stable_within_pct'] * center for x in deviations) >= RULE['quorum']
    return dict(median_ns=center, mad_ns=median(deviations), correct_per_batch=len(model.TUNE.rows),
                cpu_median_ns=median(s['cpu_ns'] for s in samples),
                stable=stable and min(wall) >= RULE['floor_ns'])


def decide(raw, incumbent, choice, seed, confirm, reference, goal):
    fields(raw, 'order', 'A', 'B')
    order = measure.schedule(seed, choice, confirm)
    require(raw['order'] == order, 'pair schedule mismatch')
    a, b = summary(raw['A'], incumbent), summary(raw['B'], choice)
    gains = [Fraction(10000 * (x['wall_ns'] - y['wall_ns']), x['wall_ns'])
             for x, y in zip(raw['A'], raw['B'])]
    wins = {side: sum(g > 100 * goal and o == side for g, o in zip(gains, order))
            for side in ('AB', 'BA')}
    ranked = sorted(gains)
    low, high = (ranked[i - 1] for i in RULE['interval_ranks'])
    # Exact one-sided sign tail, counting ties against the challenger.
    tail = sum(comb(N, i) for i in range(sum(wins.values()), N + 1))
    control = a['median_ns']
    checks = dict(stable=a['stable'] and b['stable'] and reference['stable'],
                  drift=100 * abs(control - reference['median_ns']) <=
                        RULE['control_drift_pct'] * reference['median_ns'],
                  median_goal=100 * b['median_ns'] < (100 - goal) * control,
                  lower_bound=low > 100 * goal,
                  both_orders=min(wins.values()) >= RULE['goal_wins_per_order'],
                  cpu_budget=100 * b['cpu_median_ns'] <= (100 + RULE['cpu_overhead_pct']) * a['cpu_median_ns'])
    passed = all(checks.values())
    return dict(A=a, B=b, reference_median_ns=reference['median_ns'], wins=wins,
                paired_median_bp=floor(median(gains)), interval_bp=[floor(low), ceil(high)],
                sign_tail=[tail, 2**N], checks=checks, passed=passed,
                verdict='qualified' if passed else 'inconclusive')


def job(raw, profile):
    fields(raw, 'sample', 'readings')
    measure.validate_sample(raw['sample'], profile, 'job')
    require(raw['readings'] == model.readings(model.JOB.labels), 'job readings mismatch')
    return dict(profile=profile, correct=len(model.JOB.rows), digits=len(model.JOB.rows),
                digits_per_second=len(model.JOB.rows) * 10**9 // raw['sample']['wall_ns'])
