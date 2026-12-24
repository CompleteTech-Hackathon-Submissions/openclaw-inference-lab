"""Markdown field report and numeric pair export. All labels come from fixed enumerations."""

from . import charts, study


def csv_pairs(view):
    head = ['comparison', 'record_seq', 'phase', 'a_profile', 'b_profile', 'pair', 'order',
            'a_wall_ns', 'b_wall_ns', 'reduction_pct', 'a_cpu_ns', 'b_cpu_ns']
    head += [f'{side}_{key}' for side in ('a', 'b') for key in study.COSTS]
    rows = [head]
    for c in view['comparisons']:
        for p in c['pairs']:
            row = [c['number'], c['seq'], c['phase'], c['a_name'], c['b_name'], p['pair'], p['order'],
                   p['a']['wall_ns'], p['b']['wall_ns'], f"{p['reduction']:.4f}",
                   p['a']['cpu_ns'], p['b']['cpu_ns']]
            for side in ('a', 'b'):
                costs = p[side]['costs']
                row += ['' if costs is None else costs[key] for key in study.COSTS]
            rows.append(row)
    return ''.join(','.join(map(str, row)) + '\n' for row in rows)


def field_report(view):
    _, title, detail = study.headline(view)
    kept, b = study.retained(view), view['baseline']
    lines = ['# Guarded CPU inference · field report', '',
             f'**{title}.** {detail}', '',
             '[Interactive workbench](index.html) · [Matched pairs CSV](matched-pairs.csv) · '
             '[Results chart](results.svg)', '']
    latest = view['comparisons'][-1] if view['comparisons'] else None
    if latest and not latest['passed']:
        lines += [f"## Why {latest['b_name']} was rejected", '', ' '.join(study.reasons(view, latest)), '',
                  f"Its observed median paired reduction was {latest['observed']:.2f}%. A rejected result "
                  'is not a retained gain.', '']
    if latest:
        groups = [(c['number'], c[side.lower() + '_name'], side, c[side], 'pair')
                  for c in view['comparisons'] for side in ('A', 'B')]
    else:
        groups = [('baseline', view['control'], 'A', b, 'sample')]
    lines += ['## Stability by arm', '',
              '| Comparison | Arm | In band | Needed | Outside the band | p50 | p95 | n |',
              '|---|---|---|---|---|---|---|---|']
    for number, name, side, arm, unit_name in groups:
        outside = ', '.join(f"{unit_name} {x['index']} {x['side']} at {charts.time(x['ns'])}"
                            for x in arm['exits']) or 'none'
        lines.append(f"| {number} | {side} · {name} | {arm['within']}/{arm['n']} | {arm['quorum']} | {outside} | "
                     f"{charts.time(arm['p50_ns'])} | {charts.time(arm['p95_ns'])} | {arm['n']} |")
    lines += ['', f"The band is ±{b['pct']}% of each arm’s own median. {study.PERCENTILES}", '',
              '## Summary', '']
    if kept and view['live']['verified']:
        lines.append(f"- **Retained gain:** {kept['observed']:.2f}% median paired reduction, "
                     f"{kept['b_name']} vs {kept['a_name']}, in its confirmation.")
    elif not view['live']['verified']:
        lines.append(f"- **Retained gain:** not verified. The setting on record is {view['state']['incumbent']}.")
    else:
        lines.append(f"- **Retained gain:** none. The setting on record is {view['state']['incumbent']}.")
    if view['jobs']:
        job = view['jobs'][-1]
        lines.append(f"- **Latest verified job:** {job['correct']}/{job['digits']} digits, {job['meters']} "
                     f"meters, run with {job['profile']}, {charts.time(job['sample']['wall_ns'])} wall "
                     '(one batch, not a comparison).')
    else:
        lines.append('- **Verified job:** none.')
    lines.append(f"- **Baseline:** n={b['n']}, median {charts.time(b['median_ns'])}, MAD "
                 f"{charts.time(b['mad_ns'])}, {'stable' if b['stable'] else 'not stable'}.")
    lines.append(f"- **Goal:** more than {view['goal']}% paired wall-time reduction.")
    lines += ['', '## Observed comparisons', '']
    if view['comparisons']:
        lines += ['| # | Phase | B vs A | n pairs | Median paired reduction | Rank interval | Goal wins AB / BA | Result | Failed gates |',
                  '|---|---|---|---|---|---|---|---|---|']
        for c in view['comparisons']:
            result = 'retained' if c['kept'] else 'qualified, not retained' if c['passed'] else 'rejected'
            failed = ', '.join(k.replace('_', ' ') for k, ok in c['checks'].items() if not ok) or 'none'
            ab, ba = c['orders']['AB'], c['orders']['BA']
            lines.append(f"| {c['number']} | {c['phase']} | {c['b_name']} vs {c['a_name']} | "
                         f"{len(c['pairs'])} | {c['observed']:.2f}% | {c['low']:.2f}% to {c['high']:.2f}% | "
                         f"{ab['wins']}/{ab['n']} / {ba['wins']}/{ba['n']} | {result} | {failed} |")
    else:
        lines.append('No comparison completed. No speed claim is possible.')
    lines += ['', '## Record sequence', '', '| Record | Action | Outcome | Setting after | Proof |',
              '|---|---|---|---|---|']
    for t in view['timeline']:
        what = t['action'] + (' ' + t['choice'] if t['choice'] else '')
        lines.append(f"| {t['seq']} | {what} | {t['outcome']} | {t['after']} | "
                     f"{'matched' if t['proof'] else 'missing'} |")
    lines += ['', '## Uncertainty and limits', '']
    lines += [f'- {item}' for item in study.ASSUMPTIONS]
    lines += ['', f'The stopwatch includes {study.INCLUDED}.',
              '', 'It excludes the following.', ''] + [f'- {item}' for item in study.EXCLUDED] + ['']
    return '\n'.join(lines)
