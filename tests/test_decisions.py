"""Synthetic timing vectors test arithmetic only. They are not performance evidence."""

import unittest

from inference_lab import Refused
from inference_lab.measure import SAMPLES, evaluate, stable


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.goal = {"min_pct": 25, "reads": 10}
        self.a = [1000] * SAMPLES
        self.b = [700] * SAMPLES

    def test_build_cost_rounds_up_and_threshold_is_inclusive(self):
        result = evaluate(self.a, self.a, self.b, 500, self.goal)
        self.assertTrue(result["passed"])
        self.assertEqual(result["winning_pairs"], SAMPLES)
        self.assertEqual(result["adjusted_median_ns"], 750)
        self.assertFalse(evaluate(self.a, self.a, self.b, 501, self.goal)["passed"])

    def test_fast_median_without_quorum_is_insufficient(self):
        b = [700] * 9 + [800] * 3
        outcome = evaluate(self.a, self.a, b, 0, self.goal)
        self.assertTrue(outcome["checks"]["median_goal"])
        self.assertFalse(outcome["checks"]["paired_goal"])
        self.assertFalse(outcome["passed"])

    def test_noise_and_drift_reject_even_large_apparent_gains(self):
        noisy = [100] * 9 + [500] * 3
        self.assertFalse(stable(noisy))
        self.assertFalse(evaluate(self.a, self.a, noisy, 0, self.goal)["passed"])
        result = evaluate(self.a, [1300] * SAMPLES, self.b, 0, self.goal)
        self.assertFalse(result["checks"]["comparable"])
        self.assertFalse(result["passed"])

    def test_zero_and_missing_samples_are_not_evidence(self):
        self.assertFalse(stable([0] * SAMPLES))
        with self.assertRaises(Refused):
            evaluate(self.a, self.a, self.b[:-1], 0, self.goal)
