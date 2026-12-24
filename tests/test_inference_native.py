"""Native admission and recovery. Constructed timing branches are not speed evidence."""

import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from inference_lab import Refused, digest, encode, store
from inference_lab.inference import __main__ as cli, lab, measure, model
from inference_lab.native import CHOICES, dispatch
from tools.prepare_offline import prepare


class NativeInference(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        inputs, work = root / 'grants', root / 'work'
        for folder in (inputs, work):
            folder.mkdir(mode=0o700)
        env = patch.dict(os.environ, INFERENCE_LAB_GRANTS=str(inputs), INFERENCE_LAB_WORK=str(work))
        env.start()
        self.addCleanup(env.stop)
        prepare()
        self.study = work / 'inference'
        self.path = inputs / 'inference.json'
        self.original = json.loads(self.path.read_bytes())

    def grant(self, **changes):
        self.path.chmod(0o600)
        self.path.write_text(encode({**self.original, **changes}))
        self.path.chmod(0o400)

    def call(self, action, **params):
        reply = dispatch(dict(lane='inference', action=action, **params))
        text = encode(reply)
        self.assertLess(len(text), 8192)
        for private in (self.original['id'], 'sha256', 'readings', 'grant_binding', 'mask_binding',
                        'records', 'until', str(self.study)):
            self.assertNotIn(private, text)
        self.assertNotRegex(text.replace(reply.get('run', 'NO-RUN'), ''), r'"[a-f0-9]{16,}"')
        return reply

    def series(self, ns):
        return [dict(wall_ns=ns, cpu_ns=ns, output_sha256=measure.OUTPUT['tune'],
                     costs=None, placement='unchanged') for _ in range(measure.N)]

    def start(self):
        with patch.object(measure, 'collect', return_value={'samples': self.series(1000000)}):
            base = self.call('baseline', min_pct=15)
        self.run_id = base['run']
        return base

    def pair(self, action, choice='packed', expire=None):
        def take(kind, incumbent, selected, seed, mask):
            self.assertEqual((kind, selected, seed), (action, choice, self.original['seed']))
            if expire is not None:
                expire['now'] = self.original['until']
            return dict(A=self.series(1000000), B=self.series(600000),
                        order=measure.schedule(seed, selected, action == 'keep'))
        with patch.object(measure, 'collect', side_effect=take):
            return self.call(action, run=self.run_id, choice=choice)

    def test_capabilities_and_rejections_before_creation(self):
        self.assertEqual(set(CHOICES['inference']), set(model.PROFILES) - {model.CONTROL})
        self.assertEqual(self.original['model_sha256'], digest(model.MODEL))
        initial = self.call('status')
        self.assertFalse(initial['initialized'])
        self.assertEqual(initial['capabilities']['job_digits'], 128)
        self.assertIn('packed', initial['capabilities']['profiles'])
        self.assertEqual(initial['capabilities']['gpu_compute'], 'disabled_no_backend')
        for params in (dict(min_pct=9), dict(min_pct=81), dict(min_pct=True),
                       dict(min_pct=10, run='a' * 16), dict(min_pct=10, seed=32),
                       dict(min_pct=10, max_trials=100), dict(min_pct=10, path='elsewhere')):
            with self.assertRaises(Refused):
                self.call('baseline', **params)
        for changes in (dict(seed=True), dict(seed=2**32), dict(allow_pin=1), dict(max_trials=False),
                        dict(max_trials=5), dict(model_sha256='a' * 64), dict(lane='cpu'),
                        dict(min_pct=18), dict(until=1), dict(extra=True)):
            self.grant(**changes)
            with self.assertRaises(Refused):
                self.call('baseline', min_pct=15)
        self.path.chmod(0o600)
        self.path.write_bytes(b'{"seed":0,' + encode(self.original).encode()[1:])
        with self.assertRaisesRegex(Refused, 'duplicate'):
            self.call('baseline', min_pct=10)
        self.assertEqual(list(self.study.iterdir()), [])

    def test_wrong_run_lane_permissions_and_consumed_budget_leave_no_delta(self):
        self.grant(allow_keep=False, allow_job=False, allow_pin=False, max_trials=1)
        base = self.start()
        self.assertEqual(base['offers'], ['pooled', 'packed'])
        self.assertNotIn('dense_pin', base['capabilities']['profiles'])
        db = self.study / store.FILE
        before = db.read_bytes()
        wrong = '0' * 16 if self.run_id != '0' * 16 else '1' * 16
        for action in ('trial', 'keep', 'restore', 'job'):
            kwargs = {'choice': 'pooled'} if action in ('trial', 'keep') else {}
            with self.assertRaises(Refused):
                self.call(action, run=wrong, **kwargs)
        for choice in ('dense_pin', '2', 'cover', 'gpu', 'dense'):
            with self.assertRaises(Refused):
                self.call('trial', run=self.run_id, choice=choice)
        with self.assertRaises(Refused):
            self.call('baseline', min_pct=15)
        self.assertEqual(db.read_bytes(), before)
        trial = self.pair('trial')
        self.assertTrue(trial['comparisons'][-1]['passed'])
        self.assertEqual((trial['offers'], trial['eligible'], trial['trials_remaining']), ([], [], 0))
        before = db.read_bytes()
        for action, params in [('trial', {'choice': 'pooled'}), ('keep', {'choice': 'packed'}), ('job', {})]:
            with self.assertRaises(Refused):
                self.call(action, run=self.run_id, **params)
        self.assertEqual(db.read_bytes(), before)

    def test_grant_binding_for_every_action_and_no_cli_bypass(self):
        self.start()
        self.pair('trial')
        db = self.study / store.FILE
        before = db.read_bytes()
        wrong = '0' * 16 if self.run_id != '0' * 16 else '1' * 16
        for action in ('trial', 'keep', 'restore', 'job'):
            params = {'choice': 'packed' if action == 'keep' else 'pooled'} if action in ('trial', 'keep') else {}
            with self.assertRaisesRegex(Refused, 'stale inference run'):
                self.call(action, run=wrong, **params)
        for changes in (dict(id='f' * 16 if self.original['id'] != 'f' * 16 else '0' * 16),
                        dict(seed=123), dict(max_trials=1), dict(allow_pin=False), dict(min_pct=11)):
            self.grant(**changes)
            for action in ('status', 'trial', 'keep', 'job', 'restore'):
                params = {} if action == 'status' else {'run': self.run_id}
                if action in ('trial', 'keep'):
                    params['choice'] = 'packed' if action == 'keep' else 'pooled'
                with self.assertRaisesRegex(Refused, 'grant changed'):
                    self.call(action, **params)
        self.grant()
        with self.assertRaisesRegex(Refused, 'granted'):
            cli.run(['--lab', str(self.study), 'keep', '--run', self.run_id, '--choice', 'packed'], None)
        self.assertEqual(db.read_bytes(), before)
        self.assertEqual(self.call('status')['eligible'], ['packed'])

    def test_unbound_standalone_study_cannot_be_adopted(self):
        lab.dispatch(self.study, dict(action='baseline', min_pct=15, seed=self.original['seed']))
        with self.assertRaisesRegex(Refused, 'unbound'):
            self.call('status')

    def test_reopened_job_full_replay_and_expired_restore(self):
        self.start()
        with self.assertRaises(Refused):
            self.call('keep', run=self.run_id, choice='packed')
        trial = self.pair('trial')
        self.assertTrue(trial['at_control'])
        self.assertEqual(trial['eligible'], ['packed'])
        kept = self.pair('keep')
        self.assertEqual(kept['event']['outcome'], 'kept')
        self.assertEqual(self.call('status'), kept)
        job = self.call('job', run=self.run_id)['last_job']
        self.assertEqual((job['profile'], job['meters'], job['correct']), ('packed', 32, 128))
        self.assertGreater(job['wall_ns'], 0)
        self.assertEqual(self.call('status')['last_job'], job)
        with patch('time.time', return_value=self.original['until']):
            self.assertTrue(self.call('status')['grant']['expired'])
            with self.assertRaisesRegex(Refused, 'expired'):
                self.call('trial', run=self.run_id, choice='pooled')
            restored = self.call('restore', run=self.run_id)
            self.assertTrue(restored['verified'] and restored['at_control'] and restored['restored'])
        with self.assertRaisesRegex(Refused, 'already admitted'):
            self.call('job', run=self.run_id)
        full = cli.run(['--lab', str(self.study), 'inspect'], None)
        self.assertEqual(full['spec']['seed'], self.original['seed'])
        self.assertEqual(full['records'][6]['event']['raw']['readings'], model.readings(model.JOB.labels))
        self.assertEqual(full['records'][2]['event']['raw']['order'][::-1],
                         full['records'][4]['event']['raw']['order'])
        self.assertNotIn('grant_binding', encode(full))
        replay = cli.run(['replay'], io.BytesIO(encode(full).encode()))
        self.assertEqual(replay['state']['original'], replay['state']['verified'])

    def test_expiry_while_confirming_never_retains(self):
        self.start()
        self.pair('trial')
        clock = {'now': self.original['until'] - 5}
        with patch('time.time', side_effect=lambda: clock['now']):
            with self.assertRaisesRegex(Refused, 'expired'):
                self.pair('keep', expire=clock)
            result = self.call('status')
        self.assertTrue(result['at_control'])
        self.assertEqual(result['event']['outcome'], 'failure')
        self.assertFalse(result['eligible'])

    def test_expiry_after_real_job_measurement_never_publishes_or_reopens_budget(self):
        self.start()
        clock = {'now': self.original['until'] - 5}
        collect = measure.collect

        def expire(*args):
            result = collect(*args)
            clock['now'] = self.original['until']
            return result

        with patch('time.time', side_effect=lambda: clock['now']), patch.object(measure, 'collect', side_effect=expire):
            with self.assertRaisesRegex(Refused, 'expired'):
                self.call('job', run=self.run_id)
        status = self.call('status')
        self.assertIsNone(status['last_job'])
        self.assertFalse(status['job_available'])
        with self.assertRaisesRegex(Refused, 'already admitted'):
            self.call('job', run=self.run_id)
        full = lab.dispatch(self.study, {'action': 'inspect'})
        self.assertIsNone(full['records'][-1]['event']['raw'])

    def test_interrupted_admission_reconciled_once_only_with_matching_grant(self):
        self.grant(max_trials=1)
        self.start()
        save = lab.save

        def stop_after_intent(*args):
            save(*args)
            raise KeyboardInterrupt

        with patch.object(lab, 'save', side_effect=stop_after_intent), self.assertRaises(KeyboardInterrupt):
            self.call('trial', run=self.run_id, choice='packed')
        self.grant(seed=21, max_trials=1)
        with self.assertRaisesRegex(Refused, 'grant changed'):
            self.call('status')
        with self.assertRaisesRegex(Refused, 'granted'):
            lab.dispatch(self.study, dict(action='inspect'))
        self.grant(max_trials=1)
        with patch('time.time', return_value=self.original['until'] + 1):
            status = self.call('status')
            self.assertEqual(self.call('status'), status)
        self.assertTrue(status['at_control'])
        self.assertEqual(status['event']['outcome'], 'recovered')
        self.assertEqual(status['trials_remaining'], 0)
        with self.assertRaisesRegex(Refused, 'budget'):
            self.call('trial', run=self.run_id, choice='pooled')
