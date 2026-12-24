"""OpenClaw Inference Lab · CompleteTech LLC · local report workload, format 1."""

import hashlib
import json


class Refused(Exception):
    """A safe, operator-facing refusal; never put input values in its message."""


def require(condition, message):
    if not condition:
        raise Refused(message)


def encode(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(encode(value).encode("ascii")).hexdigest()
