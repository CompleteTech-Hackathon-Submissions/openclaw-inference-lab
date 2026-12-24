"""Operator-only disposable grant/fixture setup. Never chooses or runs a lab action."""

import hashlib
import json
import os
from pathlib import Path
import random
import secrets
import sys
import time

sys.path.append(str(Path(__file__).resolve().parents[1]))
from inference_lab import digest
from inference_lab.grants import roots
from inference_lab.inference.model import MODEL


def fixture(seed, blocks):
    # Deterministic batch of partly repetitive binary records. Distinct training/job inputs.
    rng = random.Random(seed)
    pieces = []
    for _ in range(blocks):
        block = rng.randbytes(8192)
        pieces.append(block + block)
    return b"".join(pieces)


def csv_data():
    lines = ["ticket,office,queue,outcome\n"]
    for i in range(48000):
        queue = ("support", "orders", "returns")[(i // 24) % 3]
        lines.append(f"{i},O{i % 24:02d},{queue},state{(i // 72) % 6}\n")
    return "".join(lines).encode()


def prepare():
    inputs, work = roots()
    if any(inputs.iterdir()) or any(work.iterdir()):
        raise SystemExit("requires two new empty private directories")
    for name in ("cpu", "report", "inference", "out"):
        (work / name).mkdir(mode=0o700)

    def put(name, data):
        fd = os.open(inputs / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
        with os.fdopen(fd, "wb") as f:
            f.write(data)

    sample = fixture(314159, 128)
    report = csv_data()
    put("sample.bin", sample)
    put("job.bin", fixture(271828, 96))
    put("report.csv", report)
    until = int(time.time()) + 6 * 3600
    for lane, data, fields in (
        ("cpu", sample, {"max_workers": 4}),
        ("report", report, {"where": ["office=O07", "queue=support"], "group": "outcome",
                            "reads": 1000, "budget_kib": 4096}),
    ):
        grant = {"id": secrets.token_hex(8), "lane": lane, "until": until, "min_pct": 10,
                 "allow_keep": True, "allow_job": True,
                 "sample_sha256": hashlib.sha256(data).hexdigest(), **fields}
        put(lane + ".json", json.dumps(grant, sort_keys=True).encode())

    # Operator-only approval for this built-in synthetic model and its two fixed inputs.
    inference = dict(id=secrets.token_hex(8), lane="inference", until=until, min_pct=10,
                     model_sha256=digest(MODEL), seed=32, max_trials=2,
                     allow_keep=True, allow_job=True, allow_pin=True)
    put("inference.json", json.dumps(inference, sort_keys=True).encode())


if __name__ == "__main__":
    prepare()
