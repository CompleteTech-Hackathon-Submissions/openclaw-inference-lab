"""Inference invariants. Hand-constructed timing vectors are not performance evidence."""

import os
from pathlib import Path
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from inference_lab import Refused, encode
from inference_lab.inference import envelope, measure, model, policy


class Classifier(unittest.TestCase):
    def test_golden_and_both_noisy_splits(self):
        self.assertTrue(set(model.TUNE.rows).isdisjoint(model.JOB.rows))
        for kernel in (model.dense, model.pooled, model.packed):
            self.assertEqual(kernel(bytes([1] * 35)), (25, -15, 15, 15, 5, 15, 25, -5, 35, 25))
            for batch, expected in [(model.TUNE, 29), (model.JOB, 7)]:
                result = model.infer(kernel, batch.rows)
                self.assertEqual(result, (batch.scores, batch.labels))
                self.assertTrue(all(row[y] == expected for row, y in zip(result[0], batch.labels)))

    def test_correct_labels_do_not_excuse_wrong_scores(self):
        scores = tuple(tuple(x + 1 for x in row) for row in model.JOB.scores)
        with self.assertRaisesRegex(Refused, 'oracle'):
            model.verify(model.JOB, (scores, model.JOB.labels))

    def test_placement_is_disposable_and_restored_even_on_interrupt(self):
        current, changes = {4, 9}, []
        original = frozenset(current)
        caller = threading.get_ident()

        def set_mask(pid, cpus):
            self.assertEqual(pid, 0)
            self.assertNotEqual(caller, threading.get_ident())
            changes.append(frozenset(cpus))
            current.clear()
            current.update(cpus)

        with patch.object(envelope, 'affinity', side_effect=lambda: frozenset(current)), \
             patch.object(os, 'sched_setaffinity', side_effect=set_mask), \
             patch.object(model, 'infer', side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                measure.verify('dense_pin', original)
        self.assertEqual(changes, [{4}, {4, 9}])
        self.assertEqual(current, original)

    def test_affinity_denial_or_ignored_write_never_counts(self):
        mask = frozenset((1, 2))
        for error in (PermissionError(), None):
            with patch.object(envelope, 'affinity', return_value=mask), \
                 patch.object(os, 'sched_setaffinity', side_effect=error), self.assertRaises(Refused):
                measure.verify('packed_pin', mask)

    def test_actual_worker_or_explicit_refusal_does_not_change_caller(self):
        env, mask = envelope.capture()
        if env['pin_conditional']:
            try:
                self.assertEqual(measure.verify('dense_pin', mask), measure.fingerprint('dense_pin'))
            except Refused as exc:
                self.assertEqual(str(exc), 'affinity unavailable')
        else:
            with self.assertRaises(Refused):
                measure.verify('dense_pin', mask)
        self.assertEqual(envelope.affinity(), mask)


class Discovery(unittest.TestCase):
    def test_visible_parent_is_tighter_and_missing_is_not_unlimited(self):
        dirs = [Path('parent'), Path('parent/leaf')]
        with patch.object(envelope, 'read_text', side_effect=['125000 100000', 'max 50000']):
            self.assertEqual(envelope.ceiling(dirs, 'cpu.max'), (1250, 'finite'))
        with patch.object(envelope, 'read_text', side_effect=['1048576', '2097152']):
            self.assertEqual(envelope.ceiling(dirs, 'memory.max'), (1048576, 'finite'))
        with patch.object(envelope, 'read_text', side_effect=['max', None]):
            self.assertEqual(envelope.ceiling(dirs, 'memory.max'), (None, 'partial'))
        with patch.object(envelope, 'read_text', side_effect=['100 0', 'not-a-limit']):
            self.assertEqual(envelope.ceiling(dirs, 'cpu.max'), (None, 'unknown'))
        with patch.object(envelope, 'read_text', return_value='0::/../../private'):
            self.assertEqual(envelope.hierarchy(), [])

    def test_missing_sensors_and_foreign_platform_are_sanitized(self):
        for platform in ('linux', 'private-system'):
            with patch.object(sys, 'platform', platform), \
                 patch.object(os, 'uname', return_value=SimpleNamespace(machine='private-serial')), \
                 patch.object(envelope, 'read_text', return_value=None), \
                 patch.object(envelope, 'affinity', return_value=None), \
                 patch.object(os, 'scandir', side_effect=PermissionError('private-path')):
                env, mask = envelope.capture()
            self.assertIsNone(mask)
            self.assertNotIn('private', encode(env))
            self.assertIsNone(env['display_pci'])
            self.assertFalse(env['pin_conditional'])
            self.assertEqual(env['gpu_compute'], 'disabled_no_backend')
            self.assertEqual(env['kernel_changes'], 'forbidden')
            self.assertEqual(env['cpu_v2'], 'unknown')


class Policy(unittest.TestCase):
    def series(self, ns):
        return [dict(wall_ns=ns, cpu_ns=ns, costs=None, placement='unchanged',
                     output_sha256=measure.OUTPUT['tune']) for _ in range(16)]

    def setUp(self):
        self.raw = dict(order=measure.schedule(32, 'packed', False),
                        A=self.series(1_000_000), B=self.series(800_000))
        self.ref = policy.summary(self.raw['A'], 'dense')

    def decide(self):
        return policy.decide(self.raw, 'dense', 'packed', 32, False, self.ref, 10)

    def test_exact_interval_tail_and_order(self):
        order = self.raw['order']
        self.assertEqual(order[1::2], [order[0][::-1]] * 8)
        self.assertEqual(order[::-1], measure.schedule(32, 'packed', True))
        for i in (0, 1):
            self.raw['B'][i]['wall_ns'] = 900_000  # equality is not a win
        verdict = self.decide()
        self.assertTrue(verdict['passed'])
        self.assertEqual(verdict['sign_tail'], [137, 65536])
        self.assertEqual(verdict['interval_bp'], [2000, 2000])
        self.raw['B'][2]['wall_ns'] = 900_000
        self.assertFalse(self.decide()['checks']['lower_bound'])

    def test_order_bias_noise_drift_and_cost_can_each_veto(self):
        for i in (0, 2):
            self.raw['B'][i]['wall_ns'] = 905_000
        self.assertFalse(self.decide()['checks']['both_orders'])
        self.raw['B'] = self.series(800_000)
        for sample in self.raw['B'][:3]:
            sample['wall_ns'] = 500_000
        self.assertFalse(self.decide()['checks']['stable'])
        self.raw['B'] = self.series(800_000)
        self.raw['A'] = self.series(1_300_000)
        self.assertFalse(self.decide()['checks']['drift'])
        self.raw['A'] = self.series(1_000_000)
        for sample in self.raw['B']:
            sample['cpu_ns'] = 1_200_000
        self.assertFalse(self.decide()['checks']['cpu_budget'])
        self.assertEqual(self.decide()['verdict'], 'inconclusive')

    def test_incomplete_wrong_order_or_bad_quality_is_not_noise(self):
        for key, value in [('wall_ns', True), ('cpu_ns', -1), ('output_sha256', 'bad')]:
            with patch.dict(self.raw['A'][2], {key: value}), self.assertRaises(Refused):
                self.decide()
        with patch.dict(self.raw, order=self.raw['order'][::-1]), self.assertRaises(Refused):
            self.decide()
        self.raw['A'].pop()
        with self.assertRaises(Refused):
            self.decide()
