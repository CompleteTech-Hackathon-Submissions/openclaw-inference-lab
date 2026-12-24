"""Recalculate the recorded language-model verdicts from raw samples."""

import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch

from inference_lab.inference import measure, policy

STUDY = Path(__file__).parents[1] / 'studies' / 'llm'


class LlmStudyTest(unittest.TestCase):
    def setUp(self):
        self.rows = [json.loads(x) for x in (STUDY / 'samples.jsonl').read_text().splitlines()]
        self.result = json.loads((STUDY / 'result.json').read_text())
        self.plan = self.result['plan']

    def samples(self, phase, profile):
        return [dict(wall_ns=r['wall_ns'], cpu_ns=int(r['cpu_s'] * 1e9)) for r in self.rows
                if (r['phase'], r['profile']) == (phase, profile)]

    def test_verdicts_replay_from_raw_samples(self):
        a, b = self.plan['incumbent'], self.plan['choice']
        with patch.object(measure, 'validate_sample', lambda *args: None):
            reference = policy.summary(self.samples('baseline', a), a)
            self.assertEqual(reference, self.result['baseline'])
            for phase, confirm in (('trial', False), ('confirm', True)):
                order = measure.schedule(self.plan['seed'], b, confirm)
                recorded = [r['profile'] for r in self.rows if r['phase'] == phase]
                self.assertEqual(recorded, [dict(A=a, B=b)[side] for pair in order for side in pair])
                raw = dict(order=order, A=self.samples(phase, a), B=self.samples(phase, b))
                verdict = policy.decide(raw, a, b, self.plan['seed'], confirm, reference, self.plan['goal_pct'])
                self.assertEqual(verdict, self.result[phase])
                self.assertTrue(verdict['passed'])

    def test_outputs_are_identical_and_correct(self):
        self.assertEqual(len(self.rows), 80)
        self.assertEqual(len({r['output'] for r in self.rows}), 1)
        answers = json.loads((STUDY / 'answers.json').read_text())['text']
        for (name, old, new, _), text in zip(self.plan['edits'], answers, strict=True):
            code = re.search(r'```(?:python)?\n(.*?)```', text, re.S)[1]
            self.assertEqual(code.strip(), re.sub(rf'\b{old}\b', new, (STUDY / name).read_text()).strip())


if __name__ == '__main__':
    unittest.main()
