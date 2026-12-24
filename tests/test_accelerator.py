"""Exercise the inline browser code with the existing offline Python/Node toolchain."""

import json
from pathlib import Path
import re
import subprocess
import unittest

from inference_lab.inference import model


ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'accelerator' / 'index.html').read_text(encoding='utf-8')


def node(*args, source=None):
    result = subprocess.run(['node', *args], input=source, text=True, capture_output=True,
                            cwd=ROOT, timeout=45, check=False)
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


class Accelerator(unittest.TestCase):
    def test_inline_model_and_every_seeded_input_logit_and_digit(self):
        core, = re.findall(r'<script id="meter-core">(.*?)</script>', PAGE, re.S)
        actual = json.loads(node('--input-type=module', '-', source=core + '''
const batches = [3201, 3203, 3202].map(seed => {
  const b = Meter.fixture(seed);
  return {seed, n:b.n, cells:[...b.cells], scores:[...b.scores], labels:[...b.labels]};
});
console.log(JSON.stringify({batches, layer:[...Meter.fit()], ones:Meter.oracle(Array(35).fill(1))}));
'''))
        self.assertEqual(actual['layer'], [v for w, bias in model.DENSE for v in (*w, bias)])
        self.assertEqual(actual['ones'], list(model.dense(bytes([1] * 35))))
        expected = (model.TUNE, model.fixture(3203, 320, False), model.JOB)
        for observed, batch in zip(actual['batches'], expected, strict=True):
            self.assertEqual(observed['seed'], batch.seed)
            self.assertEqual(observed['n'], len(batch.rows))
            self.assertEqual(bytes(observed['cells']), b''.join(batch.rows))
            self.assertEqual(observed['labels'], list(batch.labels))
            self.assertEqual(observed['scores'], [s for row in batch.scores for s in row])

    def test_comparison_controller_and_page(self):
        # Included in normal unittest discovery. No browser or driver required.
        node('--test', 'tests/accelerator.test.mjs')

    def test_standalone_page(self):
        self.assertEqual(PAGE.count('<script'), 2)
        self.assertIn("default-src 'none'", PAGE)
        self.assertIn("connect-src 'none'", PAGE)
        self.assertNotRegex(PAGE, r'(?i)https?://|\bsrc\s*=|@import|\b(?:fetch|eval)\s*\(|'
                                 r'XMLHttpRequest|WebSocket|sendBeacon|navigator\.|innerHTML|indexedDB')
        ids = re.findall(r'\bid="([^"]+)"', PAGE)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(set(re.findall(r"\$\('([^']+)'\)", PAGE)) <= set(ids))
        self.assertEqual(re.findall(r"localStorage\.\w+\('([^']+)'", PAGE), ['ct-theme'] * 2)
