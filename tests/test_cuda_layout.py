"""Host parity for the two mathematical formulations, not a PTX interpreter."""

import unittest

from inference_lab import Refused
from inference_lab.cuda import layout
from inference_lab.inference import model


class Layout(unittest.TestCase):
    def test_all_scores_and_labels_signed_across_splits_and_wraparound(self):
        report = {}
        weights, ready = layout.prepare(report)
        centers = [w for w, in layout.WORD.iter_unpack(weights)]
        fixtures = [model.TUNE, model.fixture(3203, 320, False), model.JOB]
        self.assertEqual(report['fixtures'], [b.contract() for b in fixtures])
        self.assertNotEqual(report['fixtures'][0]['input_sha256'], report['fixtures'][1]['input_sha256'])
        self.assertEqual(report['model']['weights_sha256'], model.MODEL['weights_sha256'])
        for batch in fixtures:
            prepared = ready[batch.seed]
            n = len(batch.rows)
            repeats = 1 if batch is model.JOB else 64
            self.assertEqual(prepared.count, n * repeats)
            self.assertEqual(prepared.inputs, prepared.inputs[:8*n] * repeats)
            wire = prepared.expected(87)
            for i, row in enumerate(batch.rows):
                bits, = layout.WORD.unpack_from(prepared.inputs, 8*i)
                self.assertEqual(bytes((bits >> j) & 1 for j in range(35)), row)
                dense = tuple(sum(1 if (bits >> j & 1) == (w >> j & 1) else -1
                                  for j in range(35)) for w in centers)
                packed = tuple(35 - 2 * (bits ^ w).bit_count() for w in centers)
                self.assertEqual(dense, model.oracle(row))
                self.assertEqual(packed, dense)
                label = dense.index(max(dense))
                self.assertEqual(label, batch.labels[i])
                for r in {0, repeats - 1}:
                    index = i + n * r
                    got = layout.SLOT.unpack_from(wire, 48 * index)
                    self.assertEqual(got, (*dense, label, (87 << 16) + index))
            self.assertNotEqual(prepared.expected(86), wire)
            with self.assertRaises(Refused):
                prepared.expected(88)

    def test_pixel_padding_and_length_cannot_silently_change(self):
        self.assertEqual(layout.pack_rows([bytes([1] * 35)]), ((1 << 35) - 1).to_bytes(8, 'little'))
        for bad in (bytes(34), bytes(36), bytes([2] * 35)):
            with self.assertRaises(Refused):
                layout.pack_rows([bad])
