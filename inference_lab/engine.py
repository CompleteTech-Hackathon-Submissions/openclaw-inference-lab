"""Run-scoped, fail-closed transitions. Only a confirming keep can commit an index."""

import secrets
import sqlite3
import time

from . import measure, require, store, workload


def initialize(db, spec, rows):
    db.execute("BEGIN IMMEDIATE")
    store.create_tables(db, spec)
    workload.populate(db, spec, rows)
    proof = workload.fingerprint(db, spec)
    state = {
        "format": 1, "sqlite": sqlite3.sqlite_version, "hardware": "unknown",
        "goal": spec["goal"], "rows": spec["rows"], "matched": spec["matched"],
        "group": spec["labels"][spec["group"]],
        "filters": [spec["labels"][i] for i, _ in spec["filters"]],
        "answer_sha256": spec["answer_sha256"], "rows_sha256": spec["rows_sha256"],
        "original": proof, "active": proof, "installed": None, "pending": None,
        "run": None, "baseline": None, "trials": {}, "confirmation": None,
    }
    store.record(db, state, {"action": "init", "after": proof})
    db.commit()
    return state


def verify(db, spec, state):
    proof = workload.fingerprint(db, spec)
    require(proof == state["active"], "active fingerprint mismatch; quarantine this lab")
    return proof


def establish(db, spec, state):
    require(not state["installed"], "restore before starting another run")
    proof = verify(db, spec, state)
    require(proof == state["original"], "not the initial workload")
    observed = measure.baseline(db, spec)
    state.update(run=secrets.token_hex(8), baseline=observed, trials={}, confirmation=None,
                 sqlite=sqlite3.sqlite_version)
    return store.record(db, state, {"action": "baseline", "before": proof, "after": proof})


def rollback_and_prove(db, spec, reason, evidence=None):
    """Consult durable intent, never the possibly half-mutated in-process state."""
    db.rollback()
    state = store.latest(db)
    pending = state["pending"]
    require(pending, "missing pending action")
    proof = verify(db, spec, state)
    require(proof == pending["before"], "restoration unproven; quarantine this lab")
    if evidence is None:
        evidence = {"passed": False, "stop": reason}
    if pending["action"] == "trial":
        state["trials"][pending["choice"]] = evidence
    elif pending["action"] == "keep":
        state["confirmation"] = {"choice": pending["choice"], **evidence}
    state["pending"] = None
    return store.record(db, state, {**pending, "outcome": "rolled_back", "reason": reason,
                                    "after": proof})


def validate(state, action, run, choice):
    require(run and run == state["run"], "absent or stale run id")
    if action == "restore":
        require(state["installed"], "nothing installed")
        return state["installed"]
    require(action in ("trial", "keep"), "unsupported action")
    require(state["sqlite"] == sqlite3.sqlite_version, "SQLite version changed; rebaseline")
    require(not state["installed"] and state["confirmation"] is None,
            "run already concluded; restore if needed and rebaseline")
    require(choice in measure.INDEXES and choice in state["baseline"]["offers"],
            "choice not offered by this baseline")
    if action == "trial":
        require(choice not in state["trials"], "trial already consumed")
    else:
        require(state["trials"].get(choice, {}).get("passed"), "need a passing trial for this choice")
    return choice


def change(db, path, spec, state, action, run, choice):
    name = validate(state, action, run, choice)
    before = verify(db, spec, state)
    intent = {"action": action, "choice": name, "before": before}
    state["pending"] = intent
    # Autocommit the intent first. Index and final decision will share a separate transaction.
    store.record(db, state, {**intent, "outcome": "pending"})
    try:
        if action == "restore":
            db.execute("BEGIN IMMEDIATE")
            db.execute(f"DROP INDEX {measure.INDEXES[name]}")
            after = workload.fingerprint(db, spec)
            require(after == state["original"], "undo did not reproduce the initial workload")
            state["installed"] = None
        else:
            with store.connect(path, reader=True) as reader:
                reader.execute("BEGIN")
                reader.execute("SELECT rowid FROM facts LIMIT 1").fetchone()
                db.execute("BEGIN IMMEDIATE")
                result = measure.compare(db, reader, spec, state["baseline"], name)
            # Trials never commit. An eligible keep must independently win again.
            if action == "trial" or not result["passed"]:
                reason = result.get("stop", "trial_only")
                return rollback_and_prove(db, spec, reason, result)
            after = workload.fingerprint(db, spec)
            require(after != before, "no verified change")
            state["installed"] = name
            state["confirmation"] = {"choice": name, **result}
        state.update(active=after, pending=None)
        store.record(db, state, {**intent, "outcome": "committed", "after": after})
        if action == "keep" and "until" in spec:
            require(time.time() < spec["until"], "grant expired before retention")
        db.commit()
        return state
    except BaseException as exc:
        db.rollback()
        # If a signal arrived after COMMIT, the durable terminal event is authoritative.
        if store.latest(db)["pending"]:
            reason = "interrupted" if isinstance(exc, KeyboardInterrupt) else "failure"
            rollback_and_prove(db, spec, reason)
        raise


def operate(db, path, action, run=None, choice=None):
    spec, state = store.definition(db), store.latest(db)
    if state["pending"]:
        require(action == "status", "unfinished change; run status to verify recovery first")
        state = rollback_and_prove(db, spec, "recovered_on_open")
    if action == "status":
        return {**state, "verified": verify(db, spec, state), "current_plan": workload.plan(db, spec)}
    if action == "history":
        return store.history(db)
    if action == "report":
        ns, rows = workload.report(db, spec)
        return {"group": state["group"], "counts": rows, "answer_sha256": spec["answer_sha256"],
                "elapsed_ns": ns, "plan": workload.plan(db, spec), "installed": state["installed"]}
    if action == "baseline":
        return establish(db, spec, state)
    return change(db, path, spec, state, action, run, choice)
