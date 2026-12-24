"""Real isolated CLI plus deterministic transition tests. No speedup required."""

from copy import deepcopy
import io
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from inference_lab import Refused, encode, store
from inference_lab.inference import __main__ as cli, envelope, lab, ledger, measure, model


class Transitions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.snapshot = envelope.capture()
        capture = patch.object(envelope, 'capture', return_value=self.snapshot)
        self.capture = capture.start()
        self.addCleanup(capture.stop)

    def call(self, action, **kwargs):
        if action not in ('baseline', 'inspect'):
            kwargs.setdefault('run', self.run_id)
        return lab.dispatch(self.root, dict(action=action, **kwargs))

    # Only the timing vectors are synthetic. Real storage, profile verification and jobs.
    def series(self, ns):
        return [dict(wall_ns=ns, cpu_ns=ns, costs=None, placement='unchanged',
                     output_sha256=measure.OUTPUT['tune']) for _ in range(16)]

    def start(self, unstable=False):
        samples = self.series(1_000_000)
        if unstable:
            samples[:4] = self.series(2_000_000)[:4]
        with patch.object(measure, 'collect', return_value=dict(samples=samples)):
            report = self.call('baseline', min_pct=10, seed=32)
        self.run_id = report['spec']['run']
        return report

    def compare(self, action, choice='packed', a=1_000_000, b=600_000):
        order = measure.schedule(32, choice, action == 'keep')
        raw = dict(A=self.series(a), B=self.series(b), order=order)
        with patch.object(measure, 'collect', return_value=raw) as collect:
            view = self.call(action, choice=choice)
        collect.assert_called_once()
        return view

    def test_separate_control_successor_retention_job_and_undo(self):
        base = self.start()
        self.compare('trial', 'packed')
        trial = self.compare('trial', 'pooled')
        self.assertEqual(trial['state']['active'], base['state']['original'])
        kept = self.compare('keep', 'pooled')
        self.assertEqual(kept['state']['eligible'], [])
        self.assertEqual(kept['state']['incumbent'], 'pooled')
        with self.assertRaises(Refused):  # packed's passing comparison is now stale
            self.call('keep', choice='packed')
        self.assertEqual(self.call('inspect'), kept)
        job = self.call('job')
        self.assertEqual(job['decisions'][-1]['profile'], 'pooled')
        self.assertEqual(job['records'][-1]['event']['raw']['readings'], model.readings(model.JOB.labels))
        with self.assertRaises(Refused):
            self.call('job')
        restored = self.call('restore')
        self.assertEqual(restored['state']['incumbent'], 'dense')
        self.assertEqual(restored['state']['reference'], base['state']['baseline'])
        self.assertEqual(restored['live']['verified'], base['state']['original'])
        self.assertEqual(restored['records'][0], base['records'][0])
        self.assertEqual(self.call('inspect'), restored)
        self.assertEqual(ledger.replay(restored)['state'], restored['state'])
        self.assertEqual(self.call('job')['decisions'][-1]['profile'], 'dense')

    def test_failed_second_confirmation_preserves_incumbent_not_control(self):
        self.start()
        self.compare('trial', 'pooled')
        first = self.compare('keep', 'pooled')
        self.compare('trial', 'packed', 600_000, 400_000)
        rejected = self.compare('keep', 'packed', 600_000, 600_000)
        self.assertEqual(rejected['decisions'][-1]['before'], 'pooled')
        self.assertEqual(rejected['decisions'][-1]['verdict'], 'inconclusive')
        self.assertEqual(rejected['state']['active'], first['state']['active'])
        self.assertNotEqual(rejected['state']['active'], first['state']['original'])
        with self.assertRaises(Refused):
            self.call('keep', choice='packed')
        self.assertEqual(self.call('restore')['live']['verified'], first['state']['original'])

    def test_bad_request_no_effect_and_no_cherry_picking(self):
        for seed in (-1, True, 2**32, '32'):
            with self.assertRaises(Refused):
                self.call('baseline', seed=seed, min_pct=10)
        with self.assertRaises(Refused):
            cli.run(['--lab', str(self.root), 'baseline', '--min-pct', '10', '--seed=1', '--seed', '2'], None)
        self.assertEqual(list(self.root.iterdir()), [])
        base = self.start()
        for choice in ('gpu', 'driver', 'governor', 'dense', 2, None, ['packed']):
            with self.assertRaises(Refused):
                self.call('trial', choice=choice)
        stale = '0' * 16 if self.run_id != '0' * 16 else '1' * 16
        for action, args in [('trial', dict(choice='packed', run=stale)), ('job', dict(path='invalid')),
                             ('keep', dict(choice='packed')), ('baseline', dict(seed=32, min_pct=10))]:
            with self.assertRaises(Refused):
                self.call(action, **args)
        self.assertEqual(self.call('inspect'), base)
        self.compare('trial', b=1_200_000)
        for action in ('keep', 'trial'):
            with self.assertRaises(Refused):
                self.call(action, choice='packed')

    def test_noise_and_changed_envelope_block_tuning_not_restore(self):
        base = self.start(unstable=True)
        self.assertEqual(base['state']['offers'], [])
        with self.assertRaises(Refused):
            self.call('trial', choice='packed')
        env, mask = self.snapshot
        self.capture.return_value = (env, frozenset(i + 1024 for i in mask) if mask else frozenset({1}))
        with self.assertRaisesRegex(Refused, 'envelope'):
            self.call('job')
        self.capture.return_value = (dict(env, logical_cpus=999999), mask)
        self.assertFalse(self.call('inspect')['live']['same_envelope'])
        self.assertEqual(self.call('restore')['live']['verified'], base['state']['original'])

    def test_wrong_real_kernel_and_interrupted_trial_are_consumed(self):
        base = self.start()
        with patch.dict(model.PROFILES, packed=(lambda _: (0,) * 10, False)), self.assertRaises(Refused):
            self.call('trial', choice='packed')
        self.assertEqual(self.call('inspect')['decisions'][-1]['outcome'], 'oracle_mismatch')
        with patch.object(measure, 'collect', side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.call('trial', choice='pooled')
        report = self.call('inspect')
        self.assertEqual(report['decisions'][-1]['outcome'], 'interrupted')
        self.assertEqual(report['live']['verified'], base['state']['original'])
        self.assertFalse({'packed', 'pooled'} & set(report['state']['offers']))

    def test_envelope_change_during_passing_confirmation_prevents_commit(self):
        base = self.start()
        self.compare('trial')
        env, mask = self.snapshot
        changed = (dict(env, logical_cpus=999999), mask)
        self.capture.side_effect = [self.snapshot, changed, changed]
        with self.assertRaisesRegex(Refused, 'envelope'):
            self.compare('keep')
        self.capture.side_effect = None
        report = self.call('inspect')
        self.assertEqual(report['decisions'][-1]['outcome'], 'envelope_changed')
        self.assertEqual(report['live']['verified'], base['state']['original'])
        self.assertEqual(report['state']['eligible'], [])

    def test_death_during_keep_requires_inspect_and_never_authorizes_retry(self):
        base = self.start()
        self.compare('trial')
        child = os.fork()
        if child == 0:
            try:
                def die(*args):
                    os.kill(os.getpid(), signal.SIGKILL)
                with patch.object(measure, 'collect', side_effect=die):
                    self.call('keep', choice='packed')
            finally:
                os._exit(42)
        _, status = os.waitpid(child, 0)
        self.assertTrue(os.WIFSIGNALED(status))
        self.assertEqual(os.WTERMSIG(status), signal.SIGKILL)
        with self.assertRaisesRegex(Refused, 'inspect'):
            self.call('job')
        recovered = self.call('inspect')
        self.assertEqual(recovered['decisions'][-1]['outcome'], 'recovered')
        self.assertEqual(recovered['live']['verified'], base['state']['original'])
        self.assertEqual(self.call('inspect'), recovered)
        with self.assertRaises(Refused):
            self.call('keep', choice='packed')

    def test_signal_after_terminal_insert_cannot_undo_commit(self):
        self.start()
        self.compare('trial')
        save = lab.save

        def interrupt_after(db, view, bound):
            save(db, view, bound)
            if not view['state']['pending']:
                raise KeyboardInterrupt

        with patch.object(lab, 'save', side_effect=interrupt_after), self.assertRaises(KeyboardInterrupt):
            self.compare('keep')
        self.assertEqual(self.call('inspect')['state']['incumbent'], 'packed')

    def test_replay_does_not_trust_summaries_or_corrupt_storage(self):
        self.start()
        report = self.compare('trial')
        for key in ('decisions', 'records', 'spec'):
            forged = deepcopy(report)
            if key == 'decisions':
                forged[key][-1]['passed'] = False
            elif key == 'records':
                forged[key][-1]['event']['raw']['A'][0]['wall_ns'] += 1
            else:
                forged[key]['envelope']['hostname'] = 'not-for-export'
            with self.assertRaises(Refused):
                ledger.replay(forged)
        with self.assertRaises(Refused):
            cli.run(['replay'], io.BytesIO(b'{"records":[],"records":[]}'))
        db = sqlite3.connect(self.root / store.FILE)
        try:
            row = store.latest(db)
            row['event']['raw']['B'][0]['cpu_ns'] += 1
            db.execute('UPDATE journal SET snapshot=? WHERE seq=3', (encode(row),))
            db.commit()
        finally:
            db.close()
        with self.assertRaisesRegex(Refused, 'chain'):
            self.call('inspect')


class LocalCLI(unittest.TestCase):
    def test_unmodified_cli_uses_observed_branch_and_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = str(Path(tmp).resolve())

            def command(*args, stdin=None):
                result = subprocess.run([sys.executable, '-B', '-m', 'inference_lab.inference', *args],
                                        input=stdin, capture_output=True, timeout=45)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn(root.encode(), result.stdout)
                self.assertNotIn(b'mask_binding', result.stdout)
                return json.loads(result.stdout)

            self.assertEqual(command('probe')['os'], 'linux')
            args = ['--lab', root]
            base = command(*args, 'baseline', '--min-pct', '10', '--seed', '32')
            self.assertEqual(len(base['records'][0]['event']['samples']), 16)
            run = ['--run', base['spec']['run']]
            if 'packed' in base['state']['offers']:
                trial = command(*args, 'trial', *run, '--choice', 'packed')
                self.assertEqual(trial['state']['active'], base['state']['original'])
                if 'packed' in trial['state']['eligible']:
                    keep = command(*args, 'keep', *run, '--choice', 'packed')
                    passed = keep['decisions'][-1]['passed']
                    self.assertEqual(keep['state']['incumbent'], 'packed' if passed else 'dense')
            current = command(*args, 'inspect')
            job = command(*args, 'job', *run)
            self.assertEqual(job['decisions'][-1]['profile'], current['state']['incumbent'])
            self.assertEqual(job['decisions'][-1]['correct'], 128)
            restored = command(*args, 'restore', *run)
            self.assertEqual(restored['live']['verified'], base['state']['original'])
            self.assertEqual(command(*args, 'inspect'), restored)
            replay = command('replay', stdin=encode(restored).encode())
            self.assertEqual(replay['decisions'], restored['decisions'])
