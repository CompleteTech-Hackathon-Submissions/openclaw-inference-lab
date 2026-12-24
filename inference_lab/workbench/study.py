"""Allowlist projection of a report that already passed ledger.replay.

Every field is copied by name. Run handles, proofs, digests, readings and private bindings
are never copied, so a new source field stays private until someone adds it here.
"""

from statistics import median

from ..inference import ledger, model, policy

ENVELOPE = ('os', 'arch', 'python', 'kernel_series', 'runtime', 'logical_cpus', 'affinity_cpus',
            'quota_mcpu', 'cpu_v2', 'cpu_upper_mcpu', 'memory_max_bytes', 'memory_v2',
            'address_limit_bytes', 'display_pci', 'display_driver_links', 'drm_render_nodes',
            'pin_conditional', 'gpu_compute', 'driver_changes', 'kernel_changes', 'energy_j',
            'temperature_c')
COSTS = ('peak_rss_kib', 'minor_faults', 'major_faults', 'voluntary_switches', 'involuntary_switches')
CHECKS = {
    'stable': 'Stability of both series and the reference',
    'drift': 'Control median close to its reference',
    'median_goal': 'Candidate median beats the goal',
    'lower_bound': 'Low end of the rank interval above the goal',
    'both_orders': 'Enough goal wins in both AB and BA order',
    'cpu_budget': 'Median process CPU overhead within budget',
}
PERCENTILES = ('p50 and p95 interpolate linearly between ordered samples. With so few samples, p95 '
               'rests on the slowest two and is a description, not a tail estimate.')


def sample(raw):
    costs = raw['costs']
    return dict(wall_ns=raw['wall_ns'], cpu_ns=raw['cpu_ns'], placement=raw['placement'],
                costs=None if costs is None else {k: costs[k] for k in COSTS})


def percentile(values, q):
    """Linear interpolation between order statistics (Hyndman and Fan type 7)."""
    ordered = sorted(values)
    position = q * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (position - low) * (ordered[high] - ordered[low])


def series(samples, summary):
    wall = [s['wall_ns'] for s in samples]
    center = summary['median_ns']
    pct = policy.RULE['stable_within_pct']
    # Same exact comparison as policy.summary. A sample on the edge is inside.
    exits = [dict(index=i + 1, ns=x, side='above' if x > center else 'below')
             for i, x in enumerate(wall) if 100 * abs(x - center) > pct * center]
    return dict(median_ns=center, mad_ns=summary['mad_ns'], cpu_median_ns=summary['cpu_median_ns'],
                stable=summary['stable'], min_ns=min(wall), max_ns=max(wall), n=len(wall),
                values=wall, exits=exits, within=len(wall) - len(exits), pct=pct,
                quorum=policy.RULE['quorum'], floor_ns=policy.RULE['floor_ns'],
                p50_ns=percentile(wall, 0.5), p95_ns=percentile(wall, 0.95))


def comparison(number, decision, raw):
    pairs = [dict(pair=i + 1, order=order, a=sample(a), b=sample(b),
                  reduction=100 * (a['wall_ns'] - b['wall_ns']) / a['wall_ns'])
             for i, (order, a, b) in enumerate(zip(raw['order'], raw['A'], raw['B']))]
    orders = {}
    for side in ('AB', 'BA'):
        chosen = [p for p in pairs if p['order'] == side]
        orders[side] = dict(n=len(chosen), wins=decision['wins'][side],
                            a_ns=median(p['a']['wall_ns'] for p in chosen),
                            b_ns=median(p['b']['wall_ns'] for p in chosen),
                            reduction=median(p['reduction'] for p in chosen))
    return dict(number=number, seq=decision['seq'], a_name=decision['before'], b_name=decision['choice'],
                phase='trial' if decision['action'] == 'trial' else 'confirmation',
                pairs=pairs, orders=orders, A=series(raw['A'], decision['A']),
                B=series(raw['B'], decision['B']), reference_ns=decision['reference_median_ns'],
                observed=decision['paired_median_bp'] / 100,
                low=decision['interval_bp'][0] / 100, high=decision['interval_bp'][1] / 100,
                tail=list(decision['sign_tail']), checks={k: decision['checks'][k] for k in CHECKS},
                passed=decision['passed'], kept=decision['outcome'] == 'kept')


def project(report):
    spec, records, decisions, state = (report[k] for k in ('spec', 'records', 'decisions', 'state'))
    first = records[0]['event']['samples']
    comparisons, jobs, timeline = [], [], []
    for index, d in enumerate(decisions):
        if index == 0:
            timeline.append(dict(seq=1, action='baseline', choice=None, before=model.CONTROL,
                                 after=model.CONTROL, outcome=d['outcome'], proof=True))
            continue
        timeline.append(dict(seq=d['seq'], action=d['action'], choice=d.get('choice'),
                             before=d['before'], after=d['after'], outcome=d['outcome'],
                             proof=d['verified'] is not None))
        event = records[d['seq'] - 1]['event']
        if d['action'] in ('trial', 'keep') and d['outcome'] in ('kept', 'rolled_back'):
            comparisons.append(comparison(len(comparisons) + 1, d, event['raw']))
        elif d['action'] == 'job' and d['outcome'] == 'completed':
            jobs.append(dict(seq=d['seq'], profile=d['profile'], correct=d['correct'],
                             digits=d['digits'], digits_per_second=d['digits_per_second'],
                             meters=len(event['raw']['readings']),  # count only, never the values
                             sample=sample(event['raw']['sample'])))
    return dict(
        goal=spec['min_pct'], seed=spec['seed'],
        envelope={k: spec['envelope'][k] for k in ENVELOPE},
        tune_digits=model.MODEL['tune']['digits'], job_digits=model.MODEL['job']['digits'],
        rule={k: policy.RULE[k] for k in ('pairs', 'warmups_per_profile', 'floor_ns', 'stable_within_pct',
                                          'quorum', 'goal_wins_per_order', 'control_drift_pct',
                                          'cpu_overhead_pct', 'interval_ranks', 'interval_coverage')},
        control=model.CONTROL,
        baseline=dict(samples=[sample(s) for s in first], **series(first, decisions[0])),
        comparisons=comparisons, jobs=jobs, timeline=timeline,
        state=dict(incumbent=state['incumbent'], restored=state['restored'],
                   eligible=list(state['eligible']), offers=list(state['offers']),
                   job_done=state['job_done']),
        live=dict(same_envelope=report['live']['same_envelope'],
                  verified=report['live']['verified'] is not None))


def retained(view):
    """The confirmation behind the current recipe, or None when the recipe is the starting one."""
    name = view['state']['incumbent']
    if name == view['control']:
        return None
    return next((c for c in reversed(view['comparisons']) if c['kept'] and c['b_name'] == name), None)


def cap(name):
    return name[:1].upper() + name[1:]


def listed(numbers):
    words = [str(n) for n in numbers]
    return words[0] if len(words) == 1 else ', '.join(words[:-1]) + ' and ' + words[-1]


def reasons(view, c):
    """One plain sentence per failed gate, computed from this comparison and the policy."""
    rule, goal, checks = view['rule'], view['goal'], c['checks']
    out = []
    if not checks['stable']:
        for side in ('A', 'B'):
            arm, name = c[side], cap(c[side.lower() + '_name'])
            if arm['within'] < arm['quorum']:
                numbers = [x['index'] for x in arm['exits']]
                noun = 'Pair' if len(numbers) == 1 else 'Pairs'
                out.append(f"{name} had {arm['within']} of {arm['n']} samples within ±{arm['pct']}% of its "
                           f"median and needed {arm['quorum']}. {noun} {listed(numbers)} fell outside.")
            if arm['min_ns'] < arm['floor_ns']:
                out.append(f"{name} had a sample under the {arm['floor_ns'] // 1000} µs timing floor.")
        if not out:
            out.append(f"The reference series for {c['a_name']} was not stable.")
    if not checks['drift']:
        out.append(f"{cap(c['a_name'])} drifted more than {rule['control_drift_pct']}% from its reference median.")
    if not checks['median_goal']:
        out.append(f"The {c['b_name']} median did not beat the {goal}% goal.")
    if not checks['lower_bound']:
        out.append(f"The rank interval starts at {c['low']:.2f}%, which does not clear the {goal}% goal.")
    if not checks['both_orders']:
        out.append(f"AB and BA order each needed {rule['goal_wins_per_order']} goal wins and did not both get them.")
    if not checks['cpu_budget']:
        out.append(f"{cap(c['b_name'])} used over {rule['cpu_overhead_pct']}% more median CPU time.")
    return out


def tightest(c):
    """The arm with the fewest samples in band. The candidate wins ties."""
    side = 'A' if c['A']['within'] < c['B']['within'] else 'B'
    return c[side.lower() + '_name'], c[side]


def headline(view):
    """(tone, title, detail). Observed speed alone never produces a 'kept' tone."""
    state, live, comparisons = view['state'], view['live'], view['comparisons']
    kept, control = retained(view), view['control']
    lost = [t for t in view['timeline'] if t['outcome'] in ledger.FAILURES]
    last = comparisons[-1] if comparisons else None
    if kept:
        tone, title = 'kept', f"{cap(kept['b_name'])} confirmed and retained"
        detail = f"A fresh confirmation against {kept['a_name']} passed every gate."
        if last is not kept:
            outcome = 'was not retained' if last['passed'] else 'was rejected'
            detail += f" A later {last['phase']} of {last['b_name']} {outcome}, so {kept['b_name']} stayed in use."
        if not live['verified']:
            tone, title = 'unverified', 'Retention recorded but not verified'
    elif state['restored'] and any(c['kept'] for c in comparisons):
        tone, title = 'restored', 'Starting setting restored. No gain retained'
        detail = f'A candidate was confirmed earlier, then {control} was restored.'
    elif last:
        if state['eligible'] or last['passed']:
            name = state['eligible'][-1] if state['eligible'] else last['b_name']
            tone, title = 'pending', f'{cap(name)} qualified but is not retained'
            detail = 'It passed a comparison, but the study did not retain it.'
        else:
            detail = 'Nothing was retained.'
            if last['checks']['stable']:
                tone, title = 'rejected', f"{cap(last['b_name'])} was rejected"
            elif last['observed'] > 0:
                tone, title = 'noisy', f"{cap(last['b_name'])} ran faster but failed stability"
            else:
                tone, title = 'noisy', f"{cap(last['b_name'])} failed the stability check"
        if state['restored']:
            tone = 'restored'
            detail += f' {cap(control)} was restored' + (' and checked.' if live['verified'] else '.')
    elif state['restored']:
        tone, title = 'restored', 'Starting setting restored'
        detail = 'No candidate comparison was completed.'
    elif any(t['action'] in ('trial', 'keep') for t in lost):
        tone, title = 'pending', 'No completed comparison. Nothing retained'
        detail = 'A comparison ended without a result.'
    elif not view['baseline']['stable']:
        tone, title = 'noisy', 'Noisy baseline. No trial offered'
        detail = 'The starting series did not clear the stability screen.'
    else:
        tone, title = 'pending', 'Baseline only. No candidate tested'
        detail = 'There is no speed comparison in this study.'
    if lost:
        kinds = ', '.join(sorted({t['outcome'] for t in lost}))
        detail += f' Operations that ended without a result numbered {len(lost)} ({kinds}).'
    if not live['verified']:
        tone = 'unverified'
        detail += ' The setting in use was not verified at inspection.'
    if not live['same_envelope']:
        detail += ' The machine envelope differed at inspection.'
    return tone, title, detail


EXCLUDED = ('thread startup', 'fixture and weight preparation', 'oracle checks', 'persistence',
            'warm-up batches', 'process startup, transport and agent or model time')
INCLUDED = 'input conversion, inference, argmax, and any pin, readback and restore on the worker thread'
ASSUMPTIONS = (
    'The rank interval is nominal. Its stated coverage assumes independent, continuous pairs.',
    'Serial dependence, selecting among candidates and machine noise can make it optimistic.',
    'The one-sided sign tail counts ties against the candidate and is not corrected for '
    'multiple comparisons.',
    'Each comparison has its own control. Reductions are never added or multiplied together.',
    'These are local workload screens, not whole-machine or publication-grade benchmarks.',
    'Replay checks internal consistency. It cannot authenticate the source or detect a removed suffix.',
)
