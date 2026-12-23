"""Whole-job gzip timing. Only the job's worker pool changes, never host settings."""

from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import os
from statistics import median
from time import perf_counter_ns
import zlib

from . import measure, require

CHUNK = 256 * 1024
MAX_INPUT = 8 * 1024 * 1024


def sha(data):
    return hashlib.sha256(data).hexdigest()


def member(chunk):
    compressor = zlib.compressobj(level=6, wbits=31)
    return compressor.compress(chunk) + compressor.flush()


def compress(data, workers):
    require(type(workers) is int and 1 <= workers <= 4, "invalid worker budget")
    require(0 < len(data) <= MAX_INPUT, "invalid compression input size")
    start = perf_counter_ns()
    chunks = (data[i:i + CHUNK] for i in range(0, len(data), CHUNK))
    if workers == 1:
        archive = b"".join(map(member, chunks))
    else:
        # zlib releases the GIL on large chunks. map preserves input order.
        with ThreadPoolExecutor(max_workers=workers) as pool:
            archive = b"".join(pool.map(member, chunks))
    elapsed = perf_counter_ns() - start
    require(gzip.decompress(archive) == data, "lossless round trip failed")
    return elapsed, archive


def sample(data, workers, expected):
    elapsed, archive = compress(data, workers)
    require(sha(archive) == expected, "archive differs from serial reference")
    return elapsed


def baseline(data, spec, state):
    workers = state["workers"]
    expected = spec["archive_sha256"]
    sample(data, workers, expected)
    times = [sample(data, workers, expected) for _ in range(measure.SAMPLES)]
    affinity = len(os.sched_getaffinity(0))
    limit = min(affinity, spec["max_workers"], len(data) // CHUNK)
    options = [str(n) for n in range(2, limit + 1)
               if n != workers and str(n) not in state["tried"]]
    result = {"control_workers": workers, "affinity_count": affinity,
              "samples_ns": times, "median_ns": median(times), "offers": options}
    if not measure.stable(times):
        result.update(stop="unstable_baseline", offers=[])
    elif not options:
        result["stop"] = "no_unused_worker_counts"
    return result


def compare(data, spec, base, workers):
    control = base["control_workers"]
    require(len(os.sched_getaffinity(0)) == base["affinity_count"], "affinity count changed")
    expected = spec["archive_sha256"]
    for n in (control, workers):
        sample(data, n, expected)
    a, b = [], []
    for i in range(measure.SAMPLES):
        order = [(control, a), (workers, b)]
        for n, times in (reversed(order) if i % 2 else order):
            times.append(sample(data, n, expected))
    # Pool creation, work, joining and teardown are already charged on every job.
    decision = measure.evaluate(base["samples_ns"], a, b, 0, spec["goal"])
    return {**decision, "control_workers": control, "candidate_workers": workers,
            "control_ns": a, "candidate_ns": b, "order": "AB,BA x 6"}
