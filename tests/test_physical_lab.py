"""Offline checks for the physical laptop page: data, stated numbers and links."""

import csv
import json
from pathlib import Path
import re
import shutil
from statistics import median
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'studies' / 'physical'
PAGE = (FOLDER / 'lab.html').read_text(encoding='utf-8')
DATA = json.loads(re.search(r'<script type="application/json" id="lab-data">(.*?)</script>', PAGE, re.S)[1])
SETS = {s['id']: s for s in DATA['sets']}


def summary(name):
    gains = [100 * (a - b) / a for a, b in SETS[name]['pairs']]
    ranked = sorted(gains)
    return gains, [round(v, 2) for v in (median(gains), ranked[2], ranked[13])]


class PhysicalLab(unittest.TestCase):
    def test_cpu_pairs_match_signed_csv(self):
        with (FOLDER / 'matched-pairs.csv').open(newline='', encoding='utf-8') as handle:
            rows = list(csv.DictReader(handle))
        for name, comparison in (('cpu-trial', '1'), ('cpu-confirm', '2')):
            source = [r for r in rows if r['comparison'] == comparison]
            self.assertEqual(SETS[name]['pairs'],
                             [[int(r['a_wall_ns']), int(r['b_wall_ns'])] for r in source])
            self.assertEqual(SETS[name]['first'], source[0]['order'])
        self.assertEqual(median(a - b for a, b in SETS['cpu-confirm']['pairs']), 2_511_420)

    def test_other_pairs_match_archived_observations(self):
        ledger = (ROOT / 'PROMPTS.md').read_text(encoding='utf-8')
        entry = ledger.split('## OC-041 ', 1)[1]
        native, direct = (json.loads(line[2:]) for line in entry.splitlines() if line.startswith('> {'))
        self.assertEqual(SETS['gpu']['pairs'], native['oc051_pairs_ns'])
        self.assertEqual(SETS['gpu']['reference'], native['oc051_reference_ns'])
        self.assertEqual(SETS['cuda']['pairs'], direct['cuda_ns'])
        self.assertEqual(SETS['cuda']['reference'], direct['cuda_reference_ns'])
        self.assertEqual(SETS['webgl']['pairs'], direct['webgl_us'])
        for value in direct['ssh_ms']:
            self.assertIn(f'<td>{value}</td>', PAGE)
        for samples in native['oc052']['pipe_ns'] + [s for s in direct['pipe_ns'] if s]:
            shown = PAGE.replace(',<br>', ', ')
            self.assertIn(', '.join(map(str, samples)), shown)

    def test_stated_statistics_derive_from_pairs(self):
        expected = {'cpu-trial': [84.56, 84.21, 84.77], 'cpu-confirm': [84.44, 83.93, 85.33],
                    'gpu': [-0.64, -4.42, 1.09], 'cuda': [-0.40, -2.68, 1.29],
                    'webgl': [0, -50, 25]}
        for name, values in expected.items():
            with self.subTest(name):
                self.assertEqual(len(SETS[name]['pairs']), 16)
                for got, want in zip(summary(name)[1], values):
                    self.assertAlmostEqual(got, want, delta=0.011)
        self.assertEqual(sum(g > 15 for g in summary('gpu')[0]), 0)
        self.assertEqual(median(a for a, _ in SETS['gpu']['pairs']), 257_548)
        self.assertEqual(median(b for _, b in SETS['gpu']['pairs']), 261_505.5)

    def test_first_screen_dots_match_pairs(self):
        lanes = re.findall(r'<g>(<circle class="dot".*?)</g>', PAGE)
        self.assertEqual(len(lanes), 2)
        for lane, name in zip(lanes, ('cpu-confirm', 'gpu')):
            shown = [float(v) for v in re.findall(r'cx="([\d.]+)%"', lane)]
            self.assertEqual(len(shown), 16)
            for got, gain in zip(shown, summary(name)[0]):
                self.assertAlmostEqual(got, (gain + 10) / 1.1, delta=0.002)

    def test_projection_arithmetic_from_signed_csv(self):
        with (FOLDER / 'matched-pairs.csv').open(newline='', encoding='utf-8') as handle:
            saving = median(int(r['a_wall_ns']) - int(r['b_wall_ns'])
                            for r in csv.DictReader(handle) if r['comparison'] == '2')
        self.assertEqual(saving, 2_511_420)
        saving, turn = int(saving), 86_830_291_000
        self.assertEqual(DATA['projection'], {'saving_ns': saving, 'turn_ns': turn, 'max': 100_000})
        even = -(-turn // saving)
        self.assertEqual(even, 34_575)
        self.assertLess((even - 1) * saving - turn, 0)
        self.assertGreater(even * saving - turn, 0)
        self.assertEqual(1_000 * saving - turn, -84_318_871_000)
        self.assertEqual(50_000 * saving - turn, 38_740_709_000)
        for stated in ('34,575 identical batches', '84.318871 s', '38.740709 s',
                       'Full turn 86.830291 s', 'No savings are retained',
                       'without further controller or deployment cost'):
            self.assertIn(stated, PAGE)

    @unittest.skipUnless(shutil.which('node'), 'node is needed to run the page calculation')
    def test_page_projection_function(self):
        core = re.search(r'<script id="lab-core">(.*?)</script>', PAGE, re.S)[1]
        probe = ('console.log(JSON.stringify([0,1000,34574,34575,50000,100000,-1,1.5,100001,NaN]'
                 f'.map(n=>Lab.project(n,{json.dumps(DATA["projection"])}))))')
        out = subprocess.run(['node', '-e', core + probe], capture_output=True,
                             text=True, check=True, timeout=30).stdout
        got = json.loads(out)
        for count, result in zip((0, 1000, 34574, 34575, 50000, 100000), got):
            net = count * 2_511_420 - 86_830_291_000
            self.assertEqual(result, {'net': net, 'us': net // 1000, 'breakEven': 34_575})
        self.assertEqual(got[6:], [None] * 4)

    def test_threshold_key_and_small_fixes(self):
        self.assertNotIn('goaltext', PAGE)
        self.assertNotIn('"15% threshold"', PAGE)
        self.assertIn('Gold dashed line is the 15% threshold', PAGE)
        self.assertIn('"class":"goal"', PAGE)
        self.assertIn('>× Blocked</text>', PAGE)
        a, b = SETS['gpu']['pairs'][5]
        cx = (100 * (a - b) / a + 10) / 1.1
        self.assertEqual(f'{cx:.3f}', '12.002')
        self.assertIn(f'cx="{cx:.3f}%" cy="10"', PAGE)

    def test_local_links_and_fragments(self):
        for link in re.findall(r'<a [^>]*href="([^"]+)"', PAGE):
            if link.startswith('https://'):
                continue
            path, _, fragment = link.partition('#')
            target = (FOLDER / path).resolve() if path else FOLDER / 'lab.html'
            self.assertTrue(target.is_file(), link)
            if not fragment:
                continue
            text = target.read_text(encoding='utf-8')
            if target.suffix == '.html':
                self.assertIn(f'id="{fragment}"', text, link)
            else:
                anchors = {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-')
                           for h in re.findall(r'^#+ (.+)$', text, re.M)}
                self.assertIn(fragment, anchors, link)

    def test_entry_points_link_here(self):
        for name in ('README.md', 'index.html', 'CASE_STUDY.md'):
            self.assertIn('studies/physical/lab.html',
                          (ROOT / name).read_text(encoding='utf-8'), name)

    def test_page_is_self_contained(self):
        text = PAGE.replace('http://www.w3.org/2000/svg', '')
        text = re.sub(r'<a href="https://github\.com/[^"]+">', '<a>', text)
        self.assertNotRegex(text, r'(?i)https?://|\bsrc\s*=|@import|url\((?!#)|\bfetch\s*\(|'
                                  r'XMLHttpRequest|WebSocket|sendBeacon|navigator\.|innerHTML')
        self.assertIn("default-src 'none'", PAGE)
        self.assertIn('ct-theme', PAGE)
        self.assertIn('s==="auto"', PAGE)


if __name__ == '__main__':
    unittest.main()
