"""Deterministic SVG figures. Styling is by class, so no inline style attributes are needed."""

from math import ceil, floor, log10


def fmt(value):
    text = f'{value:.2f}'.rstrip('0').rstrip('.')
    return '0' if text == '-0' else text


def unit(top_ns):
    return (1e6, 'ms') if top_ns >= 1e6 else (1e3, 'µs')


def time(ns):
    scale, name = unit(ns)
    return f'{ns / scale:.3f} {name}'


def ticks(low, high, count=5):
    """Round tick positions that enclose [low, high]."""
    span = (high - low) or 1
    raw = span / count
    power = 10 ** floor(log10(raw))
    step = next(m * power for m in (1, 2, 2.5, 5, 10) if m * power >= raw)
    start, stop = floor(low / step), ceil(high / step)
    return [i * step for i in range(start, stop + 1)]


def line(x1, y1, x2, y2, cls):
    return f'<line class="{cls}" x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}"/>'


def label(x, y, text, cls='tick', anchor='middle'):
    return f'<text class="{cls}" x="{fmt(x)}" y="{fmt(y)}" text-anchor="{anchor}">{text}</text>'


def mark(x, y, shape, cls, title):
    if shape == 'square':
        body = f'<rect class="{cls}" x="{fmt(x - 5)}" y="{fmt(y - 5)}" width="10" height="10">'
        return body + f'<title>{title}</title></rect>'
    return f'<circle class="{cls}" cx="{fmt(x)}" cy="{fmt(y)}" r="5.5"><title>{title}</title></circle>'


def frame(height, name, body, width=720):
    return (f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-label="{name}">'
            + ''.join(body) + '</svg>')


def y_axis(values, y, title, left=64, right=704):
    body = []
    for t in values:
        body.append(line(left, y(t), right, y(t), 'grid'))
        body.append(label(left - 8, y(t) + 4, fmt(t), anchor='end'))
    body.append(label(left, 16, title, 'axis', 'start'))
    return body


def column(i, n, left=64, right=704):
    return left + (right - left) * (i + 0.5) / n


def strip(arm, name, unit_name, span, place=''):
    """Every sample in order, as distance from its own median. Narrow enough to never scroll.

    Inside the band is a circle. Outside is a numbered triangle pointing the way it left.
    """
    def y(pct):
        return 82 - 58 * pct / span

    limit = arm['pct']
    left, right = 52, 354  # room for a signed percentage in a wide fallback font
    body = [f'<rect class="band" x="{left}" y="{fmt(y(limit))}" width="{right - left}" '
            f'height="{fmt(y(-limit) - y(limit))}"/>']
    for pct, text in ((limit, f'+{limit}%'), (0, 'med'), (-limit, f'−{limit}%')):
        body.append(line(left, y(pct), right, y(pct), 'median' if pct == 0 else 'grid'))
        body.append(label(left - 4, y(pct) + 4, text, anchor='end'))
    center = arm['median_ns']
    for i, ns in enumerate(arm['values']):
        x = column(i, arm['n'], left, right)
        level = y(100 * (ns - center) / center)
        note = f'{unit_name} {i + 1}, {time(ns)}'
        leave = next((e for e in arm['exits'] if e['index'] == i + 1), None)
        if leave is None:
            body.append(f'<circle class="in" cx="{fmt(x)}" cy="{fmt(level)}" r="4"><title>{note}</title></circle>')
        else:
            tip = -7 if leave['side'] == 'above' else 7
            points = ' '.join(f'{fmt(px)},{fmt(py)}' for px, py in
                              ((x, level + tip), (x - 6.5, level - tip * 0.7), (x + 6.5, level - tip * 0.7)))
            body.append(f'<polygon class="out" points="{points}"><title>{note}, outside band</title></polygon>')
            body.append(label(x, level + (-10 if tip < 0 else 18), i + 1, 'exit'))
        body.append(label(x, 156, i + 1))
    body.append(label(196, 170, unit_name + ' number, in run order', 'tick'))
    described = f"{name}, {arm['within']} of {arm['n']} samples within {limit} percent of median"
    return f'<svg class="strip" viewBox="0 0 360 174" role="img" aria-label="{described}"{place}>' + ''.join(body) + '</svg>'


def span(arms):
    """Shared vertical range, so the arms of one comparison read on the same scale."""
    worst = max(100 * abs(ns - a['median_ns']) / a['median_ns'] for a in arms for ns in a['values'])
    return max(1.6 * arms[0]['pct'], 1.3 * worst)


def forest(comparisons, goal):
    """Median paired reduction and rank interval per comparison, against the goal."""
    lows = [c['low'] for c in comparisons] + [0, goal]
    highs = [c['high'] for c in comparisons] + [goal]
    axis = ticks(min(lows), max(highs))
    left, right, row = 214, 700, 46

    def x(v):
        return left + (right - left) * (v - axis[0]) / (axis[-1] - axis[0])

    bottom = 34 + row * len(comparisons)
    body = []
    for t in axis:
        body.append(line(x(t), 28, x(t), bottom, 'grid'))
        body.append(label(x(t), bottom + 18, fmt(t)))
    body.append(line(x(0), 28, x(0), bottom, 'zero'))
    body.append(line(x(goal), 22, x(goal), bottom, 'goal'))
    body.append(label(x(goal), 16, f'goal &gt; {goal}%', 'axis'))
    for i, c in enumerate(comparisons):
        y = 34 + row * i + row / 2
        state = 'retained' if c['kept'] else 'qualified' if c['passed'] else 'rejected'
        body.append(label(8, y - 3, f"{c['number']}. {c['phase']}: {c['b_name']}", 'name', 'start'))
        body.append(label(8, y + 13, f'{state}, n={len(c["pairs"])} pairs', 'tick', 'start'))
        body.append(line(x(c['low']), y, x(c['high']), y, 'whisker ' + state))
        for end in (c['low'], c['high']):
            body.append(line(x(end), y - 7, x(end), y + 7, 'whisker ' + state))
        body.append(mark(x(c['observed']), y, 'circle', 'estimate ' + state,
                         f"median paired reduction {c['observed']:.2f}%"))
    body.append(label((left + right) / 2, bottom + 36,
                      'paired wall-time reduction (%), right is faster', 'axis'))
    return frame(bottom + 44, 'Median paired reduction with rank interval for each comparison', body)


def pairs(c, metric):
    """Matched A and B timings for every pair."""
    key = metric + '_ns'
    top = max(max(p['a'][key], p['b'][key]) for p in c['pairs'])
    scale, name = unit(top)
    axis = ticks(0, top / scale)

    def y(v):
        return 250 - 220 * v / axis[-1]

    title = 'wall time' if metric == 'wall' else 'process CPU time'
    body = y_axis(axis, y, f'{title} per batch ({name})')
    n = len(c['pairs'])
    for i, p in enumerate(c['pairs']):
        x, order = column(i, n), p['order'].lower()
        a, b = p['a'][key] / scale, p['b'][key] / scale
        body.append(f'<g class="pt {order}">')
        body.append(line(x, y(a), x, y(b), 'link'))
        body.append(mark(x, y(a), 'circle', 'side-a', f"pair {p['pair']} A {c['a_name']} {a:.3f} {name}"))
        body.append(mark(x, y(b), 'square', 'side-b', f"pair {p['pair']} B {c['b_name']} {b:.3f} {name}"))
        body.append(label(x, 268, p['pair']))
        body.append(label(x, 284, p['order'], 'order'))
        body.append('</g>')
    body.append(label(384, 302, 'pair number and execution order', 'axis'))
    return frame(308, f'Matched pairs, {title}, comparison {c["number"]}', body)


def reductions(c, goal):
    """Per-pair reduction, shape and colour by execution order, with median and interval."""
    values = [p['reduction'] for p in c['pairs']]
    axis = ticks(min(values + [0, goal, c['low']]), max(values + [goal, c['high']]))

    def y(v):
        return 244 - 214 * (v - axis[0]) / (axis[-1] - axis[0])

    body = [f'<rect class="band" x="64" y="{fmt(y(c["high"]))}" width="640" '
            f'height="{fmt(max(1, y(c["low"]) - y(c["high"])))}"/>']
    body += y_axis(axis, y, 'paired reduction (%), higher is faster')
    body.append(line(64, y(0), 704, y(0), 'zero'))
    body.append(line(64, y(goal), 704, y(goal), 'goal'))
    body.append(line(64, y(c['observed']), 704, y(c['observed']), 'median'))
    n = len(c['pairs'])
    for i, p in enumerate(c['pairs']):
        x, order = column(i, n), p['order'].lower()
        shape = 'circle' if order == 'ab' else 'square'
        body.append(f'<g class="pt {order}">')
        body.append(mark(x, y(p['reduction']), shape, 'order-' + order,
                         f"pair {p['pair']} {p['order']} {p['reduction']:.2f}%"))
        body.append(label(x, 262, p['pair']))
        body.append('</g>')
    body.append(label(384, 282, 'pair number', 'axis'))
    return frame(290, f'Paired reductions, comparison {c["number"]}', body)


def baseline(view):
    b = view['baseline']
    within = view['rule']['stable_within_pct'] / 100
    scale, name = unit(b['max_ns'])
    axis = ticks(0, max(b['max_ns'], b['median_ns'] * (1 + within)) / scale)

    def y(v):
        return 180 - 150 * v / axis[-1]

    center = b['median_ns'] / scale
    body = [f'<rect class="band" x="64" y="{fmt(y(center * (1 + within)))}" width="640" '
            f'height="{fmt(y(center * (1 - within)) - y(center * (1 + within)))}"/>']
    body += y_axis(axis, y, f'wall time per batch ({name})')
    body.append(line(64, y(center), 704, y(center), 'median'))
    for i, s in enumerate(b['samples']):
        x = column(i, b['n'])
        value = s['wall_ns'] / scale
        body.append(mark(x, y(value), 'circle', 'side-a', f'sample {i + 1}: {value:.3f} {name}'))
        body.append(label(x, 198, i + 1))
    body.append(label(384, 218, 'baseline sample number', 'axis'))
    return frame(226, 'Baseline series with median and stability band', body)
