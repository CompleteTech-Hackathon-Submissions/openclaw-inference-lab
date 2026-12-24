"""Server-side HTML and README SVG. The script only toggles visibility; it never parses data."""

import base64
import hashlib
from html import escape
from pathlib import Path
from statistics import median
from textwrap import wrap

from ..inference import ledger
from . import charts, study

HERE = Path(__file__).parent


def e(value):
    return escape(str(value), quote=True)


def csp_hash(body):
    return "'sha256-" + base64.b64encode(hashlib.sha256(body.encode('utf-8')).digest()).decode('ascii') + "'"


def table(caption, head, rows):
    cells = ''.join(f'<th scope="col">{e(h)}</th>' for h in head)
    body = ''.join('<tr>' + ''.join(f'<td>{e(v)}</td>' for v in row) + '</tr>' for row in rows)
    return (f'<div class="tablewrap" tabindex="0" role="region" aria-label="{e(caption)}"><table>'
            f'<caption>{e(caption)}</caption><thead><tr>{cells}</tr></thead><tbody>{body}</tbody></table></div>')


def figure(svg, caption, attrs=''):
    return (f'<figure{attrs}><div class="scroll" tabindex="0" role="region" aria-label="Scrollable chart">'
            f'{svg}</div><p class="swipe" aria-hidden="true">← Swipe sideways to see the whole chart →</p>'
            f'<figcaption>{caption}</figcaption></figure>')


def definitions(items):
    return '<dl>' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in items) + '</dl>'


def buttons(title, attr, options, pressed):
    out = ''.join(f'<button type="button" {attr}="{e(value)}" aria-pressed="{str(value == pressed).lower()}">'
                  f'{e(name)}</button>' for value, name in options)
    return f'<div class="controls js-only" hidden role="group" aria-label="{e(title)}"><span>{e(title)}</span>{out}</div>'


def arms(view, c=None):
    """[(heading, name, unit, series)] for one comparison, or the baseline alone."""
    if c is None:
        return [(f"Baseline · {view['control']}", view['control'], 'sample', view['baseline'])]
    return [(f"{side} · {c[side.lower() + '_name']}", c[side.lower() + '_name'], 'pair', c[side])
            for side in ('A', 'B')]


def exit_text(unit_name, arm):
    return ['%s %s %d, %s' % ('▲' if x['side'] == 'above' else '▼', unit_name, x['index'],
                             charts.time(x['ns'])) for x in arm['exits']]


def strips(groups):
    scale = charts.span([g[3] for g in groups])
    out = []
    for heading, name, unit_name, arm in groups:
        verdict = 'stable' if arm['stable'] else 'not stable'
        outside = ' · '.join(exit_text(unit_name, arm)) or 'No sample left the band.'
        out.append(f'<figure class="arm"><h3>{e(heading)} <span>{arm["within"]}/{arm["n"]} in band, '
                   f'{arm["quorum"]} needed, {verdict}</span></h3>'
                   f'{charts.strip(arm, name, unit_name, scale)}<figcaption>{e(outside)}<br>'
                   f'Median {e(charts.time(arm["median_ns"]))} · p50 {e(charts.time(arm["p50_ns"]))} · '
                   f'p95 {e(charts.time(arm["p95_ns"]))} · n={arm["n"]}</figcaption></figure>')
    return '<div class="strips">' + ''.join(out) + '</div>'


def outside_summary(unit_name, exits):
    """One line for a 540 unit SVG column in 18px monospace. Indices if they fit, else a count."""
    if not exits:
        return 'No sample left the band'
    line = f"Outside band: {unit_name}{'s' if len(exits) > 1 else ''} " + ', '.join(str(x['index']) for x in exits)
    # 46 characters stay inside the column even at 0.65em per character.
    return line if len(line) <= 46 else f'{len(exits)} {unit_name}s outside the band'


def stability_card(view):
    if not view['comparisons']:
        b = view['baseline']
        return ('', 'Baseline stability', f"{b['within']}/{b['n']}",
                [f"samples within ±{b['pct']}% of the median", f"{b['quorum']} needed"])
    c = view['comparisons'][-1]
    name, arm = study.tightest(c)
    failed = sum(not ok for ok in c['checks'].values())
    gates = 'all gates passed' if not failed else f"{failed} of {len(c['checks'])} gates failed"
    if not c['checks']['stable'] or not failed:
        return (' gate', 'Why it was rejected' if failed else 'Acceptance', f"{arm['within']}/{arm['n']}",
                [f"{name} samples within ±{arm['pct']}% of its median", f"{arm['quorum']} needed, {gates}"])
    return (' gate', 'Why it was rejected', f"{failed}/{len(c['checks'])}",
            ['acceptance gates failed'] + [study.CHECKS[k] for k, ok in c['checks'].items() if not ok])


def readouts(view):
    comparisons, kept = view['comparisons'], study.retained(view)
    cards = []
    if comparisons:
        c = comparisons[-1]
        wins = c['orders']['AB']['wins'] + c['orders']['BA']['wins']
        verdict = 'retained' if c['kept'] else 'qualified' if c['passed'] else 'rejected'
        cards.append(('', 'Observed speed · latest comparison', f"{c['observed']:.2f}%",
                      [f"median paired wall-time reduction, {c['b_name']} vs {c['a_name']}",
                       f"{wins}/{len(c['pairs'])} pairs beat the {view['goal']}% goal",
                       f"{verdict} {c['phase']}"]))
    else:
        cards.append(('', 'Observed speed', 'none', ['No comparison completed.']))
    cards.append(stability_card(view))
    if kept and view['live']['verified']:
        notes = [f"{kept['b_name']} vs {kept['a_name']} in its confirmation",
                 'Workload batch wall time only. Not cumulative.']
        if not view['live']['same_envelope']:
            notes.append('Measured on a different envelope from the one inspected.')
        cards.append((' gain', 'Retained gain · at confirmation', f"{kept['observed']:.2f}%", notes))
    else:
        value = 'none' if view['live']['verified'] else 'unverified'
        cards.append((' gain', 'Retained gain · now', value,
                      [f"setting on record is {view['state']['incumbent']}",
                       f"starting setting was {view['control']}"]))
    if view['jobs']:
        job = view['jobs'][-1]
        cards.append(('', 'Verified job', f"{job['correct']}/{job['digits']}",
                      [f"digits correct across {job['meters']} meters, run with {job['profile']}",
                       f"{charts.time(job['sample']['wall_ns'])} wall, one batch, not a comparison"]))
    else:
        attempted = any(t['action'] == 'job' for t in view['timeline'])
        cards.append(('', 'Verified job', 'none',
                      ['Attempted, no verified result.' if attempted else 'No job has run.']))
    return '<div class="readouts">' + ''.join(
        f'<div class="readout{cls}"><h3>{e(title)}</h3><span class="big">{e(value)}</span>'
        + ''.join(f'<small>{e(n)}</small>' for n in notes) + '</div>'
        for cls, title, value, notes in cards) + '</div>'


def cost(samples, key, combine):
    values = [s['costs'][key] for s in samples if s['costs'] is not None]
    if not values:
        return 'not recorded'
    result = combine(values)
    return str(result) if len(values) == len(samples) else f'{result} (n={len(values)})'


def resources(groups):
    rows = [(name, len(samples), charts.time(median(s['cpu_ns'] for s in samples)),
             cost(samples, 'peak_rss_kib', max), cost(samples, 'minor_faults', sum),
             cost(samples, 'major_faults', sum), cost(samples, 'voluntary_switches', sum),
             cost(samples, 'involuntary_switches', sum)) for name, samples in groups]
    return table('CPU time and process memory', ('series', 'n', 'median CPU', 'peak RSS KiB (max)',
                 'minor faults (sum)', 'major faults (sum)', 'vol. switches', 'invol. switches'), rows)


def comparison_panel(view, c):
    goal = view['goal']
    checks = ''.join(f'<li class="{"pass" if c["checks"][k] else "fail"}"><strong>'
                     f'{"PASS" if c["checks"][k] else "FAIL"}</strong> · {e(text)}</li>'
                     for k, text in study.CHECKS.items())
    sides = [(f'{s} · {c[s.lower() + "_name"]}', c[s]) for s in ('A', 'B')]
    variability = table('Medians and variability, wall time per batch',
                        ('side', 'n', 'median', 'p50', 'p95', 'MAD', 'min', 'max', 'within band', 'stable'),
                        [(name, v['n'], charts.time(v['median_ns']), charts.time(v['p50_ns']),
                          charts.time(v['p95_ns']), charts.time(v['mad_ns']),
                          charts.time(v['min_ns']), charts.time(v['max_ns']), f"{v['within']}/{v['n']}",
                          'yes' if v['stable'] else 'NO') for name, v in sides])
    orders = table('AB versus BA', ('order', 'n pairs', 'median A', 'median B', 'median reduction',
                                    'goal wins'),
                   [(name, o['n'], charts.time(o['a_ns']), charts.time(o['b_ns']),
                     f"{o['reduction']:.2f}%", f"{o['wins']}/{o['n']}") for name, o in c['orders'].items()])
    interval = (f"Median paired reduction {c['observed']:.2f}%. Rank interval (ranks "
                f"{view['rule']['interval_ranks'][0]} and {view['rule']['interval_ranks'][1]}) "
                f"{c['low']:.2f}% to {c['high']:.2f}%. Sign tail {c['tail'][0]}/{c['tail'][1]}. "
                f"Reference median {charts.time(c['reference_ns'])}.")
    verdict = 'Passed and retained' if c['kept'] else 'Passed, not retained' if c['passed'] else 'Rejected, rolled back'
    timing = ''.join(
        figure(charts.pairs(c, metric), f'○ A = {e(c["a_name"])} (incumbent). ■ B = {e(c["b_name"])} '
               '(candidate). Each vertical link is one matched pair. Axis starts at zero.',
               f' data-metric="{metric}"' + ('' if metric == 'wall' else ' hidden'))
        for metric in ('wall', 'cpu'))
    why = ' '.join(study.reasons(view, c))
    earlier = strips(arms(view, c)) if c is not view['comparisons'][-1] else ''
    return (f'<article class="comparison" id="c{c["number"]}">'
            f'<h3>Comparison {c["number"]} · {e(c["phase"])} · {e(c["b_name"])} vs {e(c["a_name"])} · '
            f'{e(verdict)}</h3><p>{e(why)}</p><p>{e(interval)}</p>{earlier}{timing}'
            + figure(charts.reductions(c, goal), '● AB order. ■ BA order. The dashed gold line is the goal, the dotted '
                     'blue line the median and the shading the rank interval. The solid grey line marks no change.')
            + f'<ul class="checks">{checks}</ul>{variability}{orders}'
            + resources([(name, [p[side] for p in c['pairs']])
                         for side, name in (('a', sides[0][0]), ('b', sides[1][0]))])
            + '</article>')


def envelope_items(env):
    def known(value, suffix=''):
        return 'unknown' if value is None else f'{value}{suffix}'

    def mib(value, status):
        if value is None:
            return f'no value ({status})'
        return f'{value / 2**20:.1f} MiB ({status})'

    series = env['kernel_series']
    return [('platform', f"{env['os']} · {env['arch']}"),
            ('runtime', f"{env['runtime']} {'.'.join(map(str, env['python']))}"),
            ('kernel series', 'unknown' if series is None else '.'.join(map(str, series))),
            ('logical CPUs', known(env['logical_cpus'])), ('affinity CPUs', known(env['affinity_cpus'])),
            ('visible CPU quota', known(env['quota_mcpu'], ' mCPU') + f" ({env['cpu_v2']})"),
            ('CPU upper bound', known(env['cpu_upper_mcpu'], ' mCPU')),
            ('visible memory.max', mib(env['memory_max_bytes'], env['memory_v2'])),
            ('soft address limit', 'unknown' if env['address_limit_bytes'] is None
             else f"{env['address_limit_bytes'] / 2**20:.1f} MiB"),
            ('display PCI functions', known(env['display_pci'])),
            ('display driver links', known(env['display_driver_links'])),
            ('DRM render nodes', known(env['drm_render_nodes'])),
            ('temporary pinning', 'conditionally available' if env['pin_conditional'] else 'not available'),
            ('GPU compute', 'disabled, no backend'), ('driver and kernel changes', 'forbidden'),
            ('energy and temperature', 'not sampled')]


def timeline(view):
    items = []
    for t in view['timeline']:
        what = t['action'] + (' ' + t['choice'] if t['choice'] else '')
        lost = t['outcome'] in ledger.FAILURES
        move = (f"{t['after']} stayed in use" if t['before'] == t['after']
                else f"{t['before']} → {t['after']}")
        proof = 'proof matched' if t['proof'] else 'proof missing'
        items.append(f'<li class="{"lost" if lost else "done"}"><strong>{e(what)}</strong> · {e(t["outcome"])}'
                     f'<br><span class="mono">record {t["seq"]} · {e(move)} · {proof}</span></li>')
    live = view['live']
    items.append('<li><strong>inspection read</strong> · setting proof '
                 + ('matched' if live['verified'] else 'not matched') + ' · envelope '
                 + ('unchanged' if live['same_envelope'] else 'different') + '</li>')
    return '<ol class="timeline">' + ''.join(items) + '</ol>'


def raw_table(view):
    rows = [(c['number'], p['pair'], p['order'], p['a']['wall_ns'], p['b']['wall_ns'],
             f"{p['reduction']:.4f}", p['a']['cpu_ns'], p['b']['cpu_ns'])
            for c in view['comparisons'] for p in c['pairs']]
    base = [(i + 1, s['wall_ns'], s['cpu_ns']) for i, s in enumerate(view['baseline']['samples'])]
    out = table('Baseline samples', ('sample', 'wall ns', 'CPU ns'), base)
    if rows:
        out += table('Matched pairs', ('comparison', 'pair', 'order', 'A wall ns', 'B wall ns',
                                       'reduction %', 'A CPU ns', 'B CPU ns'), rows)
    return out


def render(view, csv_text):
    tone, title, detail = study.headline(view)
    css = (HERE / 'style.css').read_text(encoding='utf-8')
    script = (HERE / 'app.js').read_text(encoding='utf-8')
    policy = (f"default-src 'none'; style-src {csp_hash(css)}; script-src {csp_hash(script)}; "
              "img-src data:; base-uri 'none'; form-action 'none'")
    comparisons = view['comparisons']
    rule, b = view['rule'], view['baseline']
    if comparisons:
        overview = figure(charts.forest(comparisons, view['goal']),
                          'Each point is a median paired reduction and each whisker its nominal rank interval. '
                          'Filled gold marks a retained confirmation and hollow grey a rejection. A passing '
                          'point is not a retained gain.')
        panels = (buttons('Phase', 'data-pick', [('all', 'All')] + [
                      (f"c{c['number']}", f"{c['number']}. {c['phase']} {c['b_name']}") for c in comparisons],
                          'all')
                  + buttons('Order', 'data-order-choice', [('all', 'Both'), ('AB', 'AB'), ('BA', 'BA')], 'all')
                  + buttons('Timing', 'data-metric-choice', [('wall', 'Wall'), ('cpu', 'CPU')], 'wall')
                  + ''.join(comparison_panel(view, c) for c in comparisons))
    else:
        overview = '<p>No comparison completed, so there is no reduction or interval to plot.</p>'
        panels = '<p>No matched pairs were recorded.</p>'
    quality = (f"Replay accepts a timing sample only with the expected output digest, covering logits and "
               f"labels for {view['tune_digits']} synthetic digits per tuning batch. The separate job batch has "
               f"{view['job_digits']} digits. This says nothing about accuracy on other inputs.")
    jobs = table('Completed jobs', ('record', 'setting', 'correct', 'meters', 'wall', 'CPU', 'digits/s'),
                 [(j['seq'], j['profile'], f"{j['correct']}/{j['digits']}", j['meters'],
                   charts.time(j['sample']['wall_ns']), charts.time(j['sample']['cpu_ns']),
                   j['digits_per_second']) for j in view['jobs']]) if view['jobs'] else '<p>No completed job.</p>'
    method = (f"{rule['pairs']} matched pairs per comparison, {rule['warmups_per_profile']} warm-up per side. "
              f"A series is stable when at least {rule['quorum']} samples are within "
              f"{rule['stable_within_pct']}% of its median and all are at least {rule['floor_ns'] // 1000} µs. "
              f"Goal: more than {view['goal']}% reduction, with at least {rule['goal_wins_per_order']} goal "
              f"wins in each order, control drift within {rule['control_drift_pct']}% and median CPU overhead "
              f"within {rule['cpu_overhead_pct']}%. Nominal interval coverage at least "
              f"{rule['interval_coverage'][0]}/{rule['interval_coverage'][1]}. Order seed {view['seed']}.")
    download = 'data:text/csv;base64,' + base64.b64encode(csv_text.encode('utf-8')).decode('ascii')
    themes = buttons('Theme', 'data-theme-choice',
                     [('light', 'Light'), ('dark', 'Dark'), ('system', 'System')], 'system')
    latest = comparisons[-1] if comparisons else None
    why = ''
    if latest and not latest['passed']:
        why = (f'<p class="why"><strong>Why {e(latest["b_name"])} was rejected.</strong> '
               f'{e(" ".join(study.reasons(view, latest)))}</p>')
    first_screen = strips(arms(view, latest))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="referrer" content="no-referrer">
<title>Inference field report · OpenClaw Inference Lab</title>
<link rel="icon" href="data:,">
<style>{css}</style>
<script>{script}</script>
</head>
<body>
<a class="skip" href="#main">Skip to report</a>
<header><div class="wrap">
<div class="bar"><p class="brand"><strong>OpenClaw Inference Lab</strong> <span>by CompleteTech LLC</span></p><div class="theme">{themes}</div></div>
<h1>Guarded CPU inference</h1>
<p class="lede">Private field report on a seven-segment meter classifier with synthetic inputs and exact-output checks.</p>
<nav aria-label="Sections"><a href="#main">Summary</a><a href="#decision">Threshold</a><a href="#pairs">Pairs</a><a href="#quality">Quality</a><a href="#envelope">Machine</a><a href="#restore">Restoration</a><a href="#method">Method</a><a href="#raw">Raw data</a></nav>
</div></header>
<main id="main" class="wrap">
<div class="panel {tone}"><p class="kicker">Decision</p><h2>{e(title)}</h2><p>{e(detail)}</p>{why}{readouts(view)}
{first_screen}<p class="legend">● inside the shaded band. ▲ above or ▼ below it, numbered. Each arm is measured against its own median.</p></div>
<section id="decision"><h2>1 · Observed speed against the threshold</h2>{overview}</section>
<section id="pairs" data-order="all"><h2>2 · Matched pairs</h2>{panels}</section>
<section id="quality"><h2>3 · Quality, baseline and job</h2><p>{e(quality)}</p>
{figure(charts.baseline(view), f"Baseline with {e(view['control'])}, n={b['n']}. Median {e(charts.time(b['median_ns']))}, MAD {e(charts.time(b['mad_ns']))}. The shaded band holds {b['within']} of {b['n']} samples, so the series is {'stable' if b['stable'] else 'NOT stable'}.")}
{resources([('baseline', b['samples'])])}{jobs}
<p>Peak RSS is the process high-water mark, not memory attributable to one profile. Fault and switch counts are process-wide.</p></section>
<section id="envelope"><h2>4 · Machine envelope</h2>{definitions(envelope_items(view['envelope']))}
<p>Visible limits are not free capacity. Unknown and partial do not mean unlimited. Display hints are not compute capability.</p></section>
<section id="restore"><h2>5 · Restoration timeline</h2><p>Ordered by journal record. The journal holds no clock times, so spacing carries no duration.</p>{timeline(view)}</section>
<section id="method"><h2>6 · Method, uncertainty and exclusions</h2><p>{e(method)}</p><p>{e(study.PERCENTILES)}</p>
<h3>Assumptions</h3><ul>{''.join(f'<li>{e(a)}</li>' for a in study.ASSUMPTIONS)}</ul>
<h3>The stopwatch includes</h3><p>{e(study.INCLUDED)}.</p>
<h3>The stopwatch excludes</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in study.EXCLUDED)}</ul></section>
<section id="raw"><h2>7 · Raw data</h2><p><a download="matched-pairs.csv" href="{download}">Download matched pairs (CSV)</a></p>{raw_table(view)}</section>
</main>
<footer><div class="wrap"><p><strong>CompleteTech LLC</strong> · OpenClaw Inference Lab</p><p class="motto">Innovation at Every Integration</p><p>Generated offline from a replayed journal. Private readings, run handles, proofs and paths are not included.</p></div></footer>
</body>
</html>
'''


def results_svg(view):
    """Dark-only README chart. Self-contained; its own style block, no links or scripts."""
    _, title, detail = study.headline(view)
    comparisons, goal = view['comparisons'], view['goal']
    kept, latest = study.retained(view), comparisons[-1] if comparisons else None
    out = []

    def text(x, y, value, cls, anchor='start'):
        return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{e(value)}</text>'

    def paragraph(y, value, cls):
        for row in wrap(value, 100):
            out.append(text(48, y, row, cls))
            y += 30
        return y

    out.append(text(48, 56, 'OPENCLAW INFERENCE LAB · GUARDED CPU INFERENCE', 'k'))
    out.append(text(48, 108, title, 'h'))
    y = paragraph(148, detail, 'n')

    if latest:
        name, arm = study.tightest(latest)
        observed = (f"{latest['observed']:.2f}%", f"observed reduction, {latest['b_name']} vs {latest['a_name']}")
    else:
        name, arm = view['control'], view['baseline']
        observed = ('none', 'no comparison completed')
    if kept and view['live']['verified']:
        # Rightmost column is 348 units. No name here; the title already carries it.
        gain = (f"{kept['observed']:.2f}%", 'retained at confirmation')
    else:
        gain = ('none' if view['live']['verified'] else 'unverified', 'retained gain')
    band = (f"{arm['within']}/{arm['n']}", f"{name} in ±{arm['pct']}% band, {arm['quorum']} needed")
    for x, (value, caption) in zip((48, 450, 852), (observed, band, gain)):
        out.append(text(x, y + 46, value, 'big gold' if x == 450 else 'big'))
        out.append(text(x, y + 76, caption, 'm'))
    y += 118

    if latest and not latest['passed']:
        y = paragraph(y, ' '.join(study.reasons(view, latest)), 'g')
    groups = arms(view, latest)
    scale = charts.span([g[3] for g in groups])
    for x, (heading, side_name, unit_name, series) in zip((48, 612), groups):
        out.append(text(x, y + 26, f"{heading} · {series['within']}/{series['n']} in band", 'n'))
        out.append(charts.strip(series, side_name, unit_name, scale,
                                f' x="{x}" y="{y + 36}" width="540" height="261"'))
        out.append(text(x, y + 320, outside_summary(unit_name, series['exits']), 'm'))
        out.append(text(x, y + 346, f"p50 {charts.time(series['p50_ns'])} · p95 {charts.time(series['p95_ns'])}", 'm'))
    y += 392

    if comparisons:
        left, right = 540, 1140
        axis = charts.ticks(min([c['low'] for c in comparisons] + [0, goal]),
                            max([c['high'] for c in comparisons] + [goal]))

        def at(value):
            return charts.fmt(left + (right - left) * (value - axis[0]) / (axis[-1] - axis[0]))

        def rule(x1, y1, x2, y2, colour, width, dash=''):
            extra = f' stroke-dasharray="{dash}"' if dash else ''
            return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{width}"{extra}/>'

        out.append(text(48, y, 'Paired wall-time reduction with rank interval', 'n'))
        top = y + 34
        bottom = top + 62 * len(comparisons)
        for tick in axis:
            out.append(rule(at(tick), top, at(tick), bottom, '#24385A', 1))
            out.append(text(at(tick), bottom + 26, f'{charts.fmt(tick)}%', 'm', 'middle'))
        out.append(rule(at(goal), top - 8, at(goal), bottom, '#FFC300', 3, '10 6'))
        out.append(text(at(goal), top - 14, f'goal > {goal}%', 'm', 'middle'))
        for i, c in enumerate(comparisons):
            row = top + 31 + 62 * i
            colour = '#FFC300' if c['kept'] else '#00A7FD' if c['passed'] else '#94A3B8'
            word = 'retained' if c['kept'] else 'qualified' if c['passed'] else 'rejected'
            out.append(text(48, row - 4, f"{c['number']}. {c['phase']} · {c['b_name']} vs {c['a_name']}", 'n'))
            out.append(text(48, row + 20, f"{word} · {c['observed']:.2f}% · n={len(c['pairs'])}", 'm'))
            out.append(rule(at(c['low']), row, at(c['high']), row, colour, 4, '' if c['passed'] else '8 5'))
            for end in (c['low'], c['high']):
                out.append(rule(at(end), row - 11, at(end), row + 11, colour, 4))
            fill = colour if c['passed'] else '#0F172A'
            out.append(f'<circle cx="{at(c["observed"])}" cy="{row}" r="9" fill="{fill}" stroke="{colour}" '
                       'stroke-width="4"/>')
        y = bottom + 66

    job = view['jobs'][-1] if view['jobs'] else None
    out.append(text(48, y, f"Verified job · {job['correct']}/{job['digits']} digits correct, "
                    f"{job['meters']} meters, {job['profile']}" if job else 'No verified job', 'n'))
    out.append(text(48, y + 36, 'Synthetic inputs. Excludes startup, preparation, checks and persistence.', 'm'))
    height = y + 60
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" width="1200" height="{height}" '
            f'role="img" aria-labelledby="t d"><title id="t">{e(title)}</title>'
            f'<desc id="d">{e(detail)} Stability strips show each sample against its own median.</desc>'
            '<style>text{font-family:system-ui,sans-serif;fill:#F8FAFC}.m{font-family:ui-monospace,monospace;'
            'font-size:18px;fill:#C7D5E8}.h{font-size:40px;font-weight:600}.k{font-size:17px;fill:#00A7FD;'
            'letter-spacing:2px}.n{font-size:21px}.g{font-size:21px;fill:#FFC300}.big{font-size:46px;'
            'font-weight:600;font-family:ui-monospace,monospace}.gold{fill:#FFC300}.tick{font-size:13px;'
            'fill:#C7D5E8}.exit{font-size:13px;font-weight:700;fill:#FFC300}.band{fill:#00A7FD;'
            'fill-opacity:.18}.grid{stroke:#2C4A73}.median{stroke:#00A7FD;stroke-dasharray:3 3}'
            '.in{fill:#00A7FD}.out{fill:#FFC300}</style>'
            f'<rect width="1200" height="{height}" fill="#0F172A"/><rect width="1200" height="8" fill="#00A7FD"/>')
    return head + ''.join(out) + '</svg>\n'
