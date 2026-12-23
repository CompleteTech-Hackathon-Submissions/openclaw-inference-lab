"""Catch drift between the root overview and the checked-in CSV and field reports. Offline."""

import csv
import json
from math import ceil, floor
from pathlib import Path
import re
from statistics import median
import unittest


ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'index.html').read_text(encoding='utf-8')
DATA = json.loads(re.search(r'<script type="application/json" id="study-data">(.*?)</script>', PAGE, re.S)[1])
STUDIES = {1: ROOT / 'reports', 2: ROOT / 'studies' / 'pooled'}


def rows(phase):
    with (STUDIES[phase['study']] / 'matched-pairs.csv').open(newline='', encoding='utf-8') as handle:
        return [r for r in csv.DictReader(handle) if int(r['comparison']) == phase['comparison']]


def report(study):
    return (STUDIES[study] / 'field-report.md').read_text(encoding='utf-8')


class Overview(unittest.TestCase):
    def test_every_checked_in_comparison_is_shown_once(self):
        shown = [(p['study'], p['comparison']) for p in DATA['phases']]
        found = []
        for study, folder in STUDIES.items():
            with (folder / 'matched-pairs.csv').open(newline='', encoding='utf-8') as handle:
                found += sorted({(study, int(r['comparison'])) for r in csv.DictReader(handle)})
        self.assertEqual(shown, found)

    def test_embedded_timings_match_csv(self):
        for phase in DATA['phases']:
            with self.subTest(phase['id']):
                source = rows(phase)
                self.assertEqual(len(source), 16)
                self.assertEqual(phase['order'], [r['order'] for r in source])
                self.assertEqual(phase['a'], [int(r['a_wall_ns']) for r in source])
                self.assertEqual(phase['b'], [int(r['b_wall_ns']) for r in source])
                self.assertEqual({r['b_profile'] for r in source}, {phase['candidate']})

    def test_hero_marks_and_summaries_match_csv_and_report(self):
        for phase in DATA['phases']:
            with self.subTest(phase['id']):
                source = rows(phase)
                row, = re.findall(rf'<div class="row" data-phase="{phase["id"]}">(.*?)</ul>', PAGE, re.S)
                for order, pattern in [('AB', r'<circle class="pt" cx="([\d.]+)%"'),
                                       ('BA', r'<rect class="pt" x="([\d.]+)%"')]:
                    self.assertEqual(re.findall(pattern, row),
                                     [r['reduction_pct'] for r in source if r['order'] == order])
                gains = [100 * (int(r['a_wall_ns']) - int(r['b_wall_ns'])) / int(r['a_wall_ns'])
                         for r in source]
                ranked = sorted(gains)
                middle = f"{floor(100 * median(gains)) / 100:.2f}"
                low = f"{floor(100 * ranked[2]) / 100:.2f}"
                high = f"{ceil(100 * ranked[13]) / 100:.2f}"
                self.assertIn(f'<span class="readout">{middle}%</span>', row)
                self.assertIn(f'rank interval {low} to {high}%', row)
                self.assertIn(f'class="med" cx="{middle}%"', row)
                self.assertIn(f'class="ci" x1="{low}%" y1="48" x2="{high}%"', row)
                line, = [x for x in report(phase['study']).splitlines()
                         if x.startswith(f"| {phase['comparison']} |") and ' vs ' in x]
                self.assertIn(f'| {middle}% | {low}% to {high}% |', line)
                center = median(int(r['b_wall_ns']) for r in source)
                within = sum(100 * abs(int(r['b_wall_ns']) - center) <= 20 * center for r in source)
                self.assertIn(f'B {within}/16, needs 14', row)
                self.assertEqual(within < 14, 'stable' in phase['failed'])
                wins = {o: sum(g > DATA['goal'] for g, r in zip(gains, source) if r['order'] == o)
                        for o in ('AB', 'BA')}
                self.assertIn(f"AB {wins['AB']}/8 · BA {wins['BA']}/8 beat goal", row)

    def test_confirmation_median_times_match_csv(self):
        source = rows(DATA['phases'][-1])
        a, b = (median(int(r[key]) for r in source) for key in ('a_wall_ns', 'b_wall_ns'))
        self.assertIn(f'median {a:,.0f} → {b:,.0f} ns', PAGE)

    def test_job_numbers_and_local_links(self):
        for study, profile, wall in [(1, 'dense', '770.228 µs'), (2, 'pooled', '346.588 µs')]:
            self.assertIn(f'128/128 digits, 32 meters, run with {profile}, {wall} wall', report(study))
            self.assertIn(wall, PAGE)
        links = re.findall(r'<a [^>]*href="([^"]+)"', PAGE)
        self.assertTrue(links)
        for link in links:
            if not link.startswith('#'):
                self.assertTrue((ROOT / link).is_file(), link)
        ids = set(re.findall(r'\bid="([^"]+)"', PAGE))
        self.assertTrue({link[1:] for link in links if link.startswith('#')} <= ids)

    def test_page_is_self_contained(self):
        # The SVG namespace is an identifier, not a request.
        text = PAGE.replace('http://www.w3.org/2000/svg', '')
        self.assertNotRegex(text, r'(?i)https?://|\bsrc\s*=|@import|url\(|\bfetch\s*\(|'
                                  r'XMLHttpRequest|WebSocket|sendBeacon|navigator\.|innerHTML')
        self.assertIn("default-src 'none'", PAGE)
        self.assertIn('ct-theme', PAGE)


if __name__ == '__main__':
    unittest.main()
