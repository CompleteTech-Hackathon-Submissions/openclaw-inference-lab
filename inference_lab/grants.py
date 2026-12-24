"""Only the operator supplies roots and workloads. No path comes from tool arguments."""

import json
import os
from pathlib import Path
import re
import stat
import time

from . import digest, require
from .compression import MAX_INPUT, sha
from .workload import MAX_BYTES

LANES = {"cpu": ("sample.bin", MAX_INPUT), "report": ("report.csv", MAX_BYTES)}
COMMON = {"id", "lane", "until", "min_pct", "allow_keep", "allow_job"}
FIELDS = {"cpu": {"sample_sha256", "max_workers"},
          "report": {"sample_sha256", "where", "group", "reads", "budget_kib"},
          "inference": {"model_sha256", "seed", "max_trials", "allow_pin"}}


def directory(path):
    require(path.is_absolute() and path.resolve(strict=True) == path, "noncanonical operator root")
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
            and stat.S_IMODE(info.st_mode) in (0o700, 0o500), "need a private owned directory")
    return path


def roots():
    require(os.getuid() != 0 and os.geteuid() == os.getuid(), "non-root identity required")
    grants = directory(Path(os.environ.get("INFERENCE_LAB_GRANTS", "")))
    work = directory(Path(os.environ.get("INFERENCE_LAB_WORK", "")))
    require(not grants.is_relative_to(work) and not work.is_relative_to(grants),
            "grant and work directories must be disjoint")
    return grants, work


def read_fixed(path, maximum):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                and stat.S_IMODE(info.st_mode) in (0o400, 0o600), "unsafe grant or input file")
        data = stream.read(maximum + 1)
        require(0 < len(data) <= maximum, "empty or oversized grant/input")
        return data


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def strict_json(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, "duplicate JSON key")
            obj[key] = value
        return obj

    def invalid(_token):
        raise ValueError("invalid JSON number")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def load(root, lane):
    require(lane in FIELDS, "invalid lane")
    g = strict_json(read_fixed(root / (lane + ".json"), 8192))
    require(isinstance(g, dict) and set(g) == COMMON | FIELDS[lane] and g["lane"] == lane,
            "invalid grant shape")
    require(type(g["id"]) is str and re.fullmatch(r"[0-9a-f]{16}", g["id"])
            and integer(g["until"], 1, int(time.time()) + 86400)
            and integer(g["min_pct"], 10, 95)
            and all(type(g[k]) is bool for k in ("allow_keep", "allow_job")), "invalid grant")
    if lane == "inference":
        from .inference.model import MODEL
        require(g["model_sha256"] == digest(MODEL) and g["min_pct"] <= 80
                and integer(g["seed"], 0, 2**32 - 1) and integer(g["max_trials"], 1, 4)
                and type(g["allow_pin"]) is bool, "invalid inference grant or model")
        return g, digest(g), None  # both inputs and the fitted layer are package fixtures
    if lane == "cpu":
        require(integer(g["max_workers"], 2, 4), "invalid worker bound")
    else:
        require(type(g["where"]) is list and all(type(x) is str and "\x00" not in x for x in g["where"])
                and type(g["group"]) is str and integer(g["reads"], 1, 1_000_000)
                and integer(g["budget_kib"], 1, 65_536), "invalid report grant")
    filename, maximum = LANES[lane]
    data = read_fixed(root / filename, maximum)
    require(sha(data) == g["sample_sha256"], "grant input digest mismatch")
    return g, digest(g), data


def authorize(grant, action):
    if action not in ("status", "restore"):
        require(time.time() < grant["until"], "grant expired")
    if action in ("keep", "job"):
        require(grant["allow_" + action], "action not granted")
