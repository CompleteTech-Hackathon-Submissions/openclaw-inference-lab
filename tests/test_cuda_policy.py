"""Synthetic wall times only. No CUDA driver or performance evidence."""

import unittest

from inference_lab import Refused
from inference_lab.cuda import policy


class Gates(unittest.TestCase):
    def setUp(self):
        self.ref = [1_000_000] * 16
        self.pairs = [dict(order=side, A_ns=1_000_000, B_ns=800_000)
                      for side in ['AB', 'BA'] * 8]

    def decide(self):
        return policy.decide(self.ref, self.pairs, 3201)

    def test_strict_wins_and_exact_ranks(self):
        for p in self.pairs[:2]:
            p['B_ns'] = 850_000  # exactly the floor is not a win
        result = self.decide()
        self.assertTrue(result['passed'])
        self.assertEqual(result['wins'], {'AB': 7, 'BA': 7})
        self.assertEqual(result['sign_tail'], [137, 65536])
        self.assertEqual(result['interval_bp'], [2000, 2000])
        self.pairs[2]['B_ns'] = 850_000
        self.assertFalse(self.decide()['checks']['lower_bound'])
        for p in self.pairs:
            p['B_ns'] = 850_000
        self.assertFalse(self.decide()['checks']['median_goal'])
        for p in self.pairs:
            p['B_ns'] -= 1
        self.assertTrue(self.decide()['passed'])  # not the rounded display value
        self.assertEqual(self.decide()['interval_bp'], [1500, 1501])

    def test_order_alone_can_veto_and_confirmation_reverses(self):
        for i in (0, 2):
            self.pairs[i]['B_ns'] = 850_000
        self.assertEqual(self.decide()['failed'], ['both_orders'])
        for pair in self.pairs:
            pair['order'] = pair['order'][::-1]
        with self.assertRaises(Refused):
            self.decide()
        self.assertEqual(policy.decide(self.ref, self.pairs, 3203)['wins'], {'BA': 6, 'AB': 8})

    def test_reference_stability_drift_and_timing_floor(self):
        self.ref[:3] = [500_000] * 3
        self.assertEqual(self.decide()['failed'], ['stable'])
        self.ref = [1_000_000] * 16
        for p in self.pairs:
            p['A_ns'] = 1_200_000
        self.assertTrue(self.decide()['passed'])
        for p in self.pairs:
            p['A_ns'] += 1
        self.assertEqual(self.decide()['failed'], ['drift'])
        self.ref = [100_000] * 16
        for p in self.pairs:
            p.update(A_ns=100_000, B_ns=50_000)
        self.assertTrue(self.decide()['passed'])
        self.pairs[0]['B_ns'] -= 1
        self.assertEqual(self.decide()['failed'], ['timing_floor'])
        self.pairs[1]['B_ns'] = self.pairs[2]['B_ns'] = self.pairs[3]['B_ns'] = 68_000
        self.assertFalse(self.decide()['checks']['stable'])

    def test_paired_not_difference_of_medians_and_malformed_series(self):
        for i, p in enumerate(self.pairs):
            p.update(A_ns=(900_000 if i < 8 else 1_100_000), B_ns=700_000)
        self.assertEqual(self.decide()['paired_median_bp'], 2929)
        self.assertEqual(self.decide()['interval_bp'], [2222, 3637])
        for value in (False, 0, -1, 1.2, 10**15):
            self.pairs[1]['A_ns'] = value
            with self.assertRaises(Refused):
                self.decide()
        with self.assertRaises(Refused):
            policy.decide(self.ref, self.pairs[:-1], 3201)
