"""Fixed native wall-time gates. No CPU samples or rounded values decide a GPU win."""

from fractions import Fraction
from math import ceil, comb, floor
from statistics import median

from .. import require
from .layout import LIMIT_NS

N = 16
FLOOR = 50_000
GOAL = 15


def rules():
    return dict(pairs=N, warmups_per_arm=1, floor_ns=FLOOR, strict_goal_pct=GOAL,
                stable_within_pct=20, quorum=14, max_drift_pct=20, required_per_order=7,
                interval_ranks=[3, 14], nominal_coverage=[65262, 65536])


def schedule(seed):
    require(type(seed) is int and seed in (3201, 3203), 'invalid_split')
    return ['AB' if (i + (seed == 3203)) % 2 == 0 else 'BA' for i in range(N)]


def summary(samples):
    require(type(samples) is list and len(samples) == N and
            all(type(t) is int and 0 < t <= LIMIT_NS for t in samples), 'invalid_series')
    center = median(samples)
    offsets = [abs(t - center) for t in samples]
    within = sum(100 * d <= 20 * center for d in offsets)
    return dict(median_ns=center, mad_ns=median(offsets), within=within,
                stable=within >= 14, timing_floor=min(samples) >= FLOOR)


def decide(reference, pairs, seed):
    order = schedule(seed)
    require(type(pairs) is list and len(pairs) == N and
            all(type(p) is dict and set(p) == {'order', 'A_ns', 'B_ns'} and p['order'] == o
                for p, o in zip(pairs, order)), 'invalid_pairs')
    a_ns, b_ns = ([p[key] for p in pairs] for key in ('A_ns', 'B_ns'))
    ref, a, b = series = (summary(reference), summary(a_ns), summary(b_ns))
    gains = [Fraction(10000 * (x - y), x) for x, y in zip(a_ns, b_ns)]
    wins = {o: sum(g > 100 * GOAL and side == o for g, side in zip(gains, order))
            for o in ('AB', 'BA')}
    ranked = sorted(gains)
    lo, hi = ranked[2], ranked[13]
    checks = dict(timing_floor=all(s['timing_floor'] for s in series),
                  stable=all(s['stable'] for s in series),
                  drift=100 * abs(a['median_ns'] - ref['median_ns']) <= 20 * ref['median_ns'],
                  median_goal=100 * b['median_ns'] < (100 - GOAL) * a['median_ns'],
                  both_orders=min(wins.values()) >= 7, lower_bound=lo > 100 * GOAL)
    tail = sum(comb(N, i) for i in range(sum(wins.values()), N + 1))
    return dict(A=a, B=b, wins=wins, paired_median_bp=floor(median(gains)),
                interval_bp=[floor(lo), ceil(hi)], sign_tail=[tail, 2**N], checks=checks,
                failed=[k for k, ok in checks.items() if not ok], passed=all(checks.values()))
