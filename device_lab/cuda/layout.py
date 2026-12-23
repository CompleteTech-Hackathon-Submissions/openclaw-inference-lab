"""Fixed inputs and independent, byte-level readback contract."""

from dataclasses import dataclass
from struct import Struct
import time

from .. import require
from ..inference import model

REPEATS = 64
MAX_ROWS = 320 * REPEATS
BLOCK = 128
MAX_LAUNCHES = 87
LIMIT_NS = 20_000_000_000
MIN_FREE = 768 * 1024**2
WORD = Struct('<Q')
SLOT = Struct('<10iII')  # signed logits, first maximum, (launch << 16) + row
SIZES = (MAX_ROWS * WORD.size, 10 * WORD.size, MAX_ROWS * SLOT.size)


def pack_rows(rows):
    require(all(len(row) == 35 and set(row) <= {0, 1} for row in rows), 'invalid_pixels')
    return b''.join(WORD.pack(sum(cell << bit for bit, cell in enumerate(row))) for row in rows)


@dataclass(frozen=True)
class Prepared:
    seed: int
    count: int
    inputs: bytes
    template: bytes

    def expected(self, launch):
        require(1 <= launch <= MAX_LAUNCHES, 'launch_limit')
        # The template already contains the low 16-bit row index. Replace byte
        # two of each little-endian marker with this run's next launch number.
        data = bytearray(self.template)
        data[46::SLOT.size] = bytes([launch]) * self.count
        return data


def prepare(report):
    batches = (model.TUNE, model.fixture(3203, 320, False), model.JOB)
    require(tuple((b.seed, len(b.rows)) for b in batches) ==
            ((3201, 320), (3203, 320), (3202, 128)), 'invalid_split')
    report['model'] = dict(name=model.MODEL['name'], weights_sha256=model.MODEL['weights_sha256'])
    report['fixtures'] = [b.contract() for b in batches]
    start = time.perf_counter_ns()
    centers = pack_rows(model.CENTROIDS)
    payloads = [pack_rows(b.rows) * (1 if b is model.JOB else REPEATS) for b in batches]
    report['prepack_ns'] = time.perf_counter_ns() - start
    require(len(centers) == SIZES[1] and 0 < report['prepack_ns'] <= LIMIT_NS, 'invalid_pack')
    ready = {}
    for batch, inputs in zip(batches, payloads, strict=True):
        scores = tuple(map(model.oracle, batch.rows))
        labels = tuple(s.index(max(s)) for s in scores)
        require(scores == batch.scores and labels == batch.labels, 'invalid_reference')
        count = len(inputs) // WORD.size
        template = b''.join(SLOT.pack(*scores[j], labels[j], i)
                            for i in range(count) for j in (i % len(scores),))
        ready[batch.seed] = Prepared(batch.seed, count, inputs, template)
    return centers, ready
