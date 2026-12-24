"""Bounded hill climbing over one granted sample. Each call performs one transition."""

import secrets
import time
import zlib

from . import compression as work, digest, require, store


def proof(spec, workers):
    return digest({"spec": spec, "workers": workers})


def initialize(db, data, grant, binding, min_pct):
    require(len(data) >= 4 * work.CHUNK, "need at least 1 MiB of tuning data")
    _, archive = work.compress(data, 1)
    spec = {"kind": "gzip-v1", "binding": binding, "until": grant["until"],
            "sample_sha256": work.sha(data), "archive_sha256": work.sha(archive),
            "chunk_bytes": work.CHUNK, "zlib": zlib.ZLIB_RUNTIME_VERSION,
            "max_workers": grant["max_workers"], "goal": {"min_pct": min_pct, "reads": 1}}
    original = proof(spec, 1)
    state = {"workers": 1, "original": original, "active": original,
             "goal": spec["goal"], "sample_bytes": len(data), "archive_bytes": len(archive),
             "sample_sha256": spec["sample_sha256"], "archive_sha256": spec["archive_sha256"],
             "zlib": spec["zlib"], "chunk_bytes": work.CHUNK, "hardware": "unknown",
             "run": None, "baseline": None, "pending": None, "closed": False,
             "tried": [], "trials": {}, "confirmation": None}
    db.execute("BEGIN IMMEDIATE")
    store.create_tables(db, spec)
    store.record(db, state, {"action": "init", "after": original})
    db.commit()


def verify_profile(spec, state, data):
    require(spec["kind"] == "gzip-v1" and spec["zlib"] == zlib.ZLIB_RUNTIME_VERSION
            and spec["chunk_bytes"] == work.CHUNK, "compression implementation changed")
    require(work.sha(data) == spec["sample_sha256"], "sample changed")
    require(1 <= state["workers"] <= spec["max_workers"], "worker count outside grant")
    actual = proof(spec, state["workers"])
    require(actual == state["active"] and state["original"] == proof(spec, 1),
            "profile proof mismatch")
    return actual


def verify(spec, state, data):
    actual = verify_profile(spec, state, data)
    work.sample(data, state["workers"], spec["archive_sha256"])
    return actual


def rollback(db, spec, data, reason, evidence=None):
    db.rollback()
    state = store.latest(db)
    intent = state["pending"]
    after = verify(spec, state, data)
    require(intent and intent["before"] == after, "CPU restoration unproven")
    result = evidence or {"passed": False, "stop": reason}
    if intent["action"] == "trial":
        state["trials"][intent["choice"]] = result
    elif intent["action"] == "keep":
        state["confirmation"] = {"choice": intent["choice"], **result}
    state["pending"] = None
    return store.record(db, state, {**intent, "outcome": "rolled_back", "reason": reason,
                                    "after": after})


def operate(db, data, action, run=None, choice=None):
    spec, state = store.definition(db), store.latest(db)
    if state["pending"]:
        require(action == "status", "unfinished change; inspect status first")
        state = rollback(db, spec, data, "recovered_on_open")
    before = verify(spec, state, data)
    if action == "status":
        return {**state, "verified": before}
    require(not state["closed"], "CPU tuning is closed")
    if action == "baseline":
        if state["run"] is not None:
            require(run == state["run"] and (state["confirmation"] or {}).get("passed"),
                    "next baseline requires a new retained control and the current run")
        else:
            require(run is None, "unexpected prior run")
        observed = work.baseline(data, spec, state)
        state.update(run=secrets.token_hex(8), baseline=observed, trials={}, confirmation=None)
        return store.record(db, state, {"action": action, "before": before, "after": before})
    require(run and run == state["run"], "absent or stale run id")
    if action == "restore":
        require(state["workers"] != 1, "already at original control")
        choice = "1"
    else:
        require(action in ("trial", "keep") and state["confirmation"] is None,
                "invalid or concluded round")
        require(choice in state["baseline"]["offers"], "worker count not offered")
        if action == "trial":
            require(choice not in state["tried"], "worker count already consumed")
            state["tried"].append(choice)
        else:
            require(state["trials"].get(choice, {}).get("passed"), "need a passing trial")
    intent = {"action": action, "choice": choice, "before": before,
              "control_workers": state["workers"]}
    state["pending"] = intent
    store.record(db, state, {**intent, "outcome": "pending"})
    try:
        if action != "restore":
            result = work.compare(data, spec, state["baseline"], int(choice))
            if action == "trial" or not result["passed"]:
                reason = "trial_only" if result["passed"] else "inconclusive_or_goal_missed"
                return rollback(db, spec, data, reason, result)
            state["confirmation"] = {"choice": choice, **result}
        else:
            state["closed"] = True
        state.update(workers=int(choice), active=proof(spec, int(choice)), pending=None)
        after = verify(spec, state, data)
        if action == "restore":
            require(after == state["original"], "original profile not restored")
        else:
            require(time.time() < spec["until"], "grant expired before retention")
        # One SQLite autocommit: both profile and final evidence, or neither.
        return store.record(db, state, {**intent, "outcome": "committed", "after": after})
    except BaseException as exc:
        db.rollback()
        if store.latest(db)["pending"]:
            rollback(db, spec, data, "interrupted" if isinstance(exc, KeyboardInterrupt) else "failure")
        raise
