"""Workbench tests. Timing vectors are hand-constructed fixtures, never performance evidence."""

from copy import deepcopy
import io
import os
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from inference_lab import Refused, encode
from inference_lab.inference import envelope, ledger, measure, model, policy
from inference_lab.workbench import __main__ as cli, page, study

RUN = 'feedfacecafebeef'
SEED = 32


def series(ns, batch='tune', profile='dense'):
    placement = 'restored' if model.PROFILES[profile][1] else 'unchanged'
    return [dict(wall_ns=ns + i, cpu_ns=ns, costs=None, placement=placement,
                 output_sha256=measure.OUTPUT[batch]) for i in range(16)]


class Study:
    """Builds journals through the real ledger, so replay accepts them."""

    def __init__(self, unstable=False):
        env, _ = envelope.capture()
        env = dict(env, os='linux')
        self.spec = dict(schema=ledger.SCHEMA, run=RUN, seed=SEED, min_pct=10,
                         model=model.MODEL, rule=policy.RULE, envelope=env)
        samples = series(1_000_000)
        if unstable:
            samples[:4] = series(2_000_000)[:4]
        self.records = []
        self.add(dict(action='baseline', verified=measure.fingerprint('dense'), samples=samples))

    def add(self, event):
        self.records.append(ledger.seal(self.spec, self.records, event))
        return ledger.build(self.spec, self.records)

    def finish(self, raw, status='complete'):
        pending = ledger.build(self.spec, self.records)
        if status == 'complete':
            target, _ = ledger.result(self.spec, pending['state'], raw)
        else:
            target = pending['state']['incumbent']
        return self.add(dict(status=status, raw=raw, verified=measure.fingerprint(target)))

    def compare(self, action='trial', b_ns=600_000, choice='packed'):
        self.add(dict(action=action, run=RUN, choice=choice))
        raw = dict(order=measure.schedule(SEED, choice, action == 'keep'),
                   A=series(1_000_000), B=series(b_ns, profile=choice))
        return self.finish(raw)

    def job(self):
        view = self.add(dict(action='job', run=RUN))
        profile = view['state']['incumbent']
        raw = dict(sample=series(500_000, 'job', profile)[0], readings=model.readings(model.JOB.labels))
        return self.finish(raw)

    def restore(self):
        self.add(dict(action='restore', run=RUN))
        return self.finish(None)

    def report(self):
        view = ledger.build(self.spec, self.records)
        return dict(view, live=dict(same_envelope=True, verified=view['state']['active']))


def render(report):
    return {k: v.decode('utf-8') for k, v in cli.build(encode(report).encode()).items()}


def title(report):
    return study.headline(study.project(report))[1]


NAMES = {'index.html', 'field-report.md', 'matched-pairs.csv', 'results.svg'}


class Outcomes(unittest.TestCase):
    def test_empty_and_noisy_studies_make_no_speed_claim(self):
        for unstable, expected in [(False, 'Baseline only'), (True, 'Noisy baseline')]:
            report = Study(unstable).report()
            files = render(report)
            self.assertEqual(set(files), NAMES)
            self.assertIn(expected, title(report))
            self.assertIn('No speed claim is possible', files['field-report.md'])
            self.assertEqual(len(files['matched-pairs.csv'].splitlines()), 1)
            ET.fromstring(files['results.svg'])

    def test_rejected_trial_confirmed_keep_and_restore_are_distinct(self):
        rejected = Study()
        rejected.compare(b_ns=1_200_000)
        self.assertIn('rejected', title(rejected.report()))

        kept = Study()
        kept.compare()
        self.assertIn('not retained', title(kept.report()))  # fast trial is not a gain
        self.assertIsNone(study.retained(study.project(kept.report())))
        kept.compare('keep')
        kept.job()
        self.assertIn('confirmed and retained', title(kept.report()))
        files = render(kept.report())
        self.assertIn('128/128', files['field-report.md'])
        self.assertEqual(len(files['matched-pairs.csv'].splitlines()), 33)

        kept.restore()
        self.assertIn('No gain retained', title(kept.report()))
        self.assertIsNone(study.retained(study.project(kept.report())))

    def test_failed_confirmation_and_recovered_study(self):
        failed = Study()
        failed.compare()
        failed.compare('keep', b_ns=1_200_000)
        self.assertIn('was rejected', title(failed.report()))

        lost = Study()
        lost.add(dict(action='trial', run=RUN, choice='packed'))
        lost.finish(None, 'recovered')
        _, heading, detail = study.headline(study.project(lost.report()))
        self.assertIn('No completed comparison', heading)
        self.assertIn('recovered', detail)

    def test_unverified_inspection_never_claims_a_live_gain(self):
        kept = Study()
        kept.compare()
        kept.compare('keep')
        report = kept.report()
        report['live'] = dict(same_envelope=False, verified=None)
        self.assertIn('not verified', title(report))
        self.assertNotIn('Retained gain:** 4', render(report)['field-report.md'])


class Stability(unittest.TestCase):
    def noisy(self, outliers):
        s = Study()
        s.add(dict(action='trial', run=RUN, choice='packed'))
        candidate = series(200_000, profile='packed')
        for number in outliers:
            candidate[number - 1]['wall_ns'] = 300_000
        s.finish(dict(order=measure.schedule(SEED, 'packed', False), A=series(1_000_000), B=candidate))
        return s

    def test_exits_and_reason_come_from_raw_values(self):
        for outliers, within, words in [((2, 9, 11), 13, 'Pairs 2, 9 and 11'), ((1, 3, 4, 5), 12, 'Pairs 1, 3, 4 and 5')]:
            report = self.noisy(outliers).report()
            view = study.project(report)
            c = view['comparisons'][-1]
            self.assertEqual((c['A']['within'], c['B']['within']), (16, within))
            self.assertEqual([x['index'] for x in c['B']['exits']], list(outliers))
            reason = ' '.join(study.reasons(view, c))
            self.assertIn(f'{within} of 16', reason)
            self.assertIn('needed 14', reason)
            self.assertIn(words, reason)
            self.assertIn('failed stability', title(report))
            files = render(report)
            for name in ('index.html', 'field-report.md', 'results.svg'):
                self.assertIn(words, ' '.join(files[name].split()) if name != 'results.svg'
                              else ' '.join(t.text or '' for t in ET.fromstring(files[name]).iter()))
            self.assertIn('<polygon class="out"', files['index.html'])

    def test_two_outliers_still_qualify_and_show_no_rejection(self):
        report = self.noisy((2, 9)).report()
        self.assertEqual(study.project(report)['comparisons'][-1]['B']['within'], 14)
        self.assertNotIn('was rejected', render(report)['index.html'])

    def test_standalone_svg_summary_and_axis_labels_stay_inside(self):
        for outliers, expected in [((), 'No sample left the band'), ((8,), 'Outside band: pair 8'),
                                   ((8, 15, 16), 'Outside band: pairs 8, 15, 16'),
                                   (tuple(range(1, 17)), '16 pairs outside the band')]:
            line = page.outside_summary('pair', [dict(index=i) for i in outliers])
            self.assertEqual(line, expected)
            self.assertLessEqual(len(line), 46)

        root = ET.fromstring(render(self.noisy((8, 15, 16)).report())['results.svg'])
        ns = '{http://www.w3.org/2000/svg}'
        texts = [t.text for t in root.findall(ns + 'text')]
        self.assertIn('Outside band: pairs 8, 15, 16', texts)
        self.assertNotIn('▲', ''.join(texts))
        self.assertTrue(any('Pairs 8, 15 and 16' in t for t in texts) or 'Pairs 8, 15 and 16' in ' '.join(texts))
        self.assertEqual(sum(t.startswith('p50 ') and ' · p95 ' in t for t in texts), 2)
        strips = root.findall(ns + 'svg')
        self.assertEqual(len(strips), 2)
        for strip in strips:
            signed = [t for t in strip.iter() if t.text in ('+20%', '−20%')]
            self.assertEqual(len(signed), 2)
            for t in signed:
                # End anchored. Four characters at a generous 0.75em of 13 units must clear x=0.
                self.assertEqual(t.get('text-anchor'), 'end')
                self.assertGreaterEqual(float(t.get('x')) - 4 * 0.75 * 13, 0)

    def test_standalone_svg_rightmost_caption_stays_inside(self):
        def captions(svg):
            root = ET.fromstring(svg)
            return [t.text for t in root.findall('{http://www.w3.org/2000/svg}text')
                    if t.get('x') == '852' and t.get('class') == 'm']

        kept = Study()
        kept.compare()
        kept.compare('keep')
        view = study.project(kept.report())
        long_name = 'a_very_long_profile_name_for_layout'
        view['state']['incumbent'] = view['comparisons'][-1]['b_name'] = long_name
        for svg in (render(kept.report())['results.svg'], page.results_svg(view)):
            caption, = captions(svg)
            self.assertEqual(caption, 'retained at confirmation')
            # 18 unit monospace at a generous 0.65em, inside the 1200 unit canvas.
            self.assertLessEqual(852 + len(caption) * 0.65 * 18, 1200)

        kept.restore()
        self.assertEqual(captions(render(kept.report())['results.svg']), ['retained gain'])

    def test_band_edge_and_percentiles(self):
        values = [80, 120, 79, 121] + [100] * 12
        arm = study.series([dict(wall_ns=v) for v in values],
                           dict(median_ns=100, mad_ns=0, cpu_median_ns=1, stable=True))
        self.assertEqual([x['index'] for x in arm['exits']], [3, 4])
        self.assertEqual(study.percentile(range(1, 17), 0.5), 8.5)
        self.assertAlmostEqual(study.percentile(range(1, 17), 0.95), 15.25)

    def test_first_screen_and_svg_for_every_state(self):
        empty, restored_empty, rejected = Study(), Study(), self.noisy((1, 2, 3))
        restored_empty.restore()
        rejected.job()
        rejected.restore()
        unverified = rejected.report()
        unverified['live'] = dict(same_envelope=True, verified=None)
        for report in (empty.report(), restored_empty.report(), rejected.report(), unverified):
            files = render(report)
            ET.fromstring(files['results.svg'])
            self.assertIn('class="strip"', files['index.html'].split('<section id="decision">')[0])
        self.assertIn('128/128', render(unverified)['results.svg'])
        self.assertIn('unverified', render(unverified)['results.svg'])


class Safety(unittest.TestCase):
    def full(self):
        s = Study()
        s.compare()
        s.compare('keep')
        s.job()
        s.restore()
        return s.report()

    def test_private_fields_never_reach_outputs_and_build_is_deterministic(self):
        report = self.full()
        first = render(report)
        self.assertEqual(first, render(deepcopy(report)))
        joined = ''.join(first.values())
        private = [RUN, report['records'][-1]['head'], report['state']['active'],
                   report['state']['original'], measure.OUTPUT['tune'], model.MODEL['weights_sha256']]
        private += model.readings(model.JOB.labels)[:4]
        projected = encode(study.project(report))
        for value in private[:6]:
            self.assertNotIn(value, joined)
        for value in private:
            self.assertNotIn(f'"{value}"', projected)
        for key in ('"run"', '"readings"', '"head"', '"verified_sha256"', '"output_sha256"'):
            self.assertNotIn(key, projected)

    def test_page_has_no_external_reference(self):
        page = render(self.full())['index.html']
        for text in ('http://', 'https://', 'src=', '@import', 'url(', 'innerHTML', ' style='):
            self.assertNotIn(text, page)
        self.assertIn("default-src 'none'", page)

    def test_tampered_injected_duplicate_and_oversized_input_is_refused(self):
        good = self.full()
        attack = '<script>alert(1)</script>'
        forged = []
        for path in [('decisions', -1, 'outcome'), ('spec', 'envelope', 'arch'),
                     ('state', 'incumbent'), ('records', 1, 'event', 'choice')]:
            bad = deepcopy(good)
            node = bad
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = attack
            forged.append(encode(bad).encode())
        extra = deepcopy(good)
        extra['hostname'] = attack
        slower = deepcopy(good)
        slower['records'][0]['event']['samples'][0]['wall_ns'] += 1
        forged += [encode(extra).encode(), encode(slower).encode(), b'', b'{"spec":1,"spec":2}',
                   b' ' * (cli.MAX_REPORT + 1)]
        for raw in forged:
            with self.assertRaises((Refused, KeyError, TypeError, ValueError)):
                cli.build(raw)

    def test_output_folder_must_be_private_empty_and_is_never_overwritten(self):
        raw = encode(self.full()).encode()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'out'
            out.mkdir(mode=0o700)
            result = cli.run(['--out', str(out)], io.BytesIO(raw))
            self.assertEqual(set(result['written']), NAMES)
            before = {p.name: p.read_bytes() for p in out.iterdir()}
            with self.assertRaisesRegex(Refused, 'empty'):
                cli.run(['--out', str(out)], io.BytesIO(raw))
            self.assertEqual(before, {p.name: p.read_bytes() for p in out.iterdir()})

            shared = Path(tmp) / 'shared'
            shared.mkdir()
            os.chmod(shared, 0o755)
            with self.assertRaisesRegex(Refused, '0700'):
                cli.run(['--out', str(shared)], io.BytesIO(raw))
            link = Path(tmp) / 'link'
            link.symlink_to(shared)
            with self.assertRaises(OSError):
                cli.run(['--out', str(link)], io.BytesIO(raw))

            untouched = Path(tmp) / 'untouched'
            untouched.mkdir(mode=0o700)
            with self.assertRaises(Refused):
                cli.run(['--out', str(untouched)], io.BytesIO(b''))
            self.assertEqual(list(untouched.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
