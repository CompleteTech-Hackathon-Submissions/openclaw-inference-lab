"""Supervised bipolar centroid classifier for noisy seven-segment meter digits."""

from dataclasses import dataclass
from operator import mul
from random import Random

from .. import digest, require

# Lit segments a..g, bit 0 first. Five binary photosites per segment.
FONT = (0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F)
WIDTH = 35


def render(label, flips):
    pixels = bytearray((FONT[label] >> (i // 5)) & 1 for i in range(WIDTH))
    for i in flips:
        pixels[i] ^= 1
    return bytes(pixels)


def fit():
    # Five labelled calibration frames per class, one bad cell per segment.
    # Binarize the empirical class means at 1/2. No test data in calibration.
    for label in range(10):
        frames = [render(label, range(offset, WIDTH, 5)) for offset in range(5)]
        yield bytes(int(sum(column) >= 3) for column in zip(*frames))


CENTROIDS = tuple(fit())
# <2*x-1, 2*w-1> as an affine layer on unsigned photosites.
DENSE = tuple((tuple(4 * w - 2 for w in row), WIDTH - 2 * sum(row)) for row in CENTROIDS)
POOLED = tuple((weights[::5], bias) for weights, bias in DENSE)
PACKED = tuple(int.from_bytes(row, 'little') for row in CENTROIDS)


def affine(row, layer):
    return tuple(bias + sum(map(mul, row, weights)) for weights, bias in layer)


def dense(row):
    return affine(row, DENSE)


def pooled(row):
    # Share repeated coefficients across the five adjacent photosites.
    return affine(tuple(sum(row[i:i + 5]) for i in range(0, WIDTH, 5)), POOLED)


def packed(row):
    # One bit per byte lane. Score all 35 signs with integer XOR + population count.
    bits = int.from_bytes(row, 'little')
    return tuple(WIDTH - 2 * (bits ^ center).bit_count() for center in PACKED)


# Profile names are the entire actuator vocabulary. No untrusted callables or masks.
PROFILES = {'dense': (dense, False), 'pooled': (pooled, False), 'packed': (packed, False),
            'dense_pin': (dense, True), 'packed_pin': (packed, True)}
CONTROL = 'dense'


def oracle(row):
    # Independently count agreements with each ideal display, not fitted weights.
    on = [row[i:i + 5].count(1) for i in range(0, WIDTH, 5)]
    return tuple(sum((2 * n - 5) if mask & (1 << j) else (5 - 2 * n)
                     for j, n in enumerate(on)) for mask in FONT)


@dataclass(frozen=True)
class Batch:
    seed: int
    rows: tuple
    labels: tuple
    scores: tuple

    def contract(self):
        return {'seed': self.seed, 'digits': len(self.rows),
                'input_sha256': digest([list(row) for row in self.rows]),
                'labels_sha256': digest(self.labels), 'logits_sha256': digest(self.scores)}


def fixture(seed, size, held_out):
    rng = Random(seed)
    labels = tuple(rng.randrange(10) for _ in range(size))
    rows = []
    for label in labels:
        segments = range(7) if held_out else rng.sample(range(7), 3)
        flips = [5 * s + i for s in segments for i in rng.sample(range(5), 2 if held_out else 1)]
        rows.append(render(label, flips))
    return Batch(seed, tuple(rows), labels, tuple(map(oracle, rows)))


TUNE = fixture(3201, 320, False)
JOB = fixture(3202, 128, True)
MODEL = {'name': 'meter-bipolar-35x10-v1', 'weights_sha256': digest(DENSE),
         'tune': TUNE.contract(), 'job': JOB.contract()}


def infer(kernel, rows):
    scores = tuple(map(kernel, rows))
    return scores, tuple(row.index(max(row)) for row in scores)


def verify(batch, result):
    scores, labels = result
    require(scores == batch.scores and labels == batch.labels, 'inference oracle mismatch')
    return digest((scores, labels))


def readings(labels):
    return [''.join(map(str, labels[i:i + 4])) for i in range(0, len(labels), 4)]
