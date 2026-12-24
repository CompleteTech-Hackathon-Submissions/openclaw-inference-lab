"""Project IDs come from request headings, never from the quoted receipts."""

import json
from pathlib import Path
import re
import unittest

from tools.prompt_number import next_number


ROOT = Path(__file__).resolve().parents[1]
LEDGER = (ROOT / 'PROMPTS.md').read_text(encoding='utf-8')


class PromptNumbering(unittest.TestCase):
    def test_continuous_project_history(self):
        ids = re.findall(r'^## (OC-[0-9]+) · ', LEDGER, re.M)
        self.assertGreaterEqual(len(ids), 43)
        self.assertEqual(ids, [f'OC-{i:03d}' for i in range(1, len(ids) + 1)])
        self.assertEqual(next_number(LEDGER), f'OC-{len(ids) + 1:03d}')

    def test_initial_request_and_readme_link(self):
        first = LEDGER.split('\n## OC-', 2)[1]
        self.assertEqual(first.splitlines()[0], '001 · operator → builder · initial request')
        quoted = [line for line in first.splitlines() if line.startswith('>')]
        self.assertTrue(quoted[0].startswith('> You are the lead builder inside OpenClaw. '
                                             'Create OpenClaw Device Lab for CompleteTech LLC'))
        self.assertTrue(quoted[-1].endswith('what you would do next if the checks pass.'))
        self.assertIn('(PROMPTS.md#oc-001--operator--builder--initial-request)',
                      (ROOT / 'README.md').read_text(encoding='utf-8'))

    def test_live_session_requests_are_recorded(self):
        session = json.loads((ROOT / 'studies/live/live-session.json').read_text(encoding='utf-8'))
        requests = [m['text'] for turn in session['turns'] for m in turn['messages'] if m.get('role') == 'user']
        self.assertEqual(len(requests), 3)
        for request in requests:
            self.assertIn(f'\n> {request}\n', LEDGER)

    def test_physical_requests(self):
        for number, run in [('035', 'inference'), ('039', 'GPU'), ('040', 'guest')]:
            self.assertIn(f'\n## OC-{number} · operator → native controller · physical laptop {run}\n',
                          LEDGER)

    def test_empty_wrong_start_gap_and_duplicate_are_rejected(self):
        for numbers in [(), (2,), (1, 3), (1, 2, 2), (1, 3, 2)]:
            sample = ''.join(f'## OC-{n:03d} · operator → builder · example\n\n> Example\n\n'
                             for n in numbers)
            with self.subTest(numbers=numbers), self.assertRaises(ValueError):
                next_number(sample)

    def test_failed_attempt_counts_but_quoted_headings_do_not(self):
        current = next_number(LEDGER)
        extended = (LEDGER + f'\n## {current} · operator → builder · failed attempt\n\n'
                    '> ## OC-001 · quoted heading\n\nOutcome: failed.\n')
        self.assertEqual(next_number(extended), f'OC-{int(current[3:]) + 1:03d}')
