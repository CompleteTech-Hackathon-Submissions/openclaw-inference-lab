"""Crash boundary between a lane's SQLite journal and its private atomic output."""

import os
import secrets

from . import Refused, digest, grants, require, store
from .compression import sha


def destination(work, lane):
    return grants.directory(work / "out") / {"cpu": "job.gz", "report": "report.json"}[lane]


def matches(dest, receipt, identity=None):
    try:
        info = dest.lstat()
        if identity is not None and [info.st_dev, info.st_ino] != identity:
            return False
        size = receipt["output_bytes"]
        return info.st_size == size and sha(grants.read_fixed(dest, size)) == receipt["output_sha256"]
    except (OSError, Refused):
        return False


def finish(db, state, dest, *, recovered):
    pending = state["pending_job"]
    # Never promote a temporary file on recovery. Only the staged inode at the final
    # name proves that replace happened, even when an older job had identical bytes.
    temp = dest.with_name(".job-" + pending["attempt"])
    temp.unlink(missing_ok=True)
    fd = os.open(dest.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    receipt = pending["intent"]
    ok = "staged" in pending and matches(dest, pending["staged"], pending["identity"])
    if ok:
        receipt = {**receipt, **pending["staged"]}
    receipt = {**receipt, "outcome": "published" if ok else "incomplete",
               "recovered": recovered, "output_verified": ok}
    state.update(pending_job=None, last_job=receipt)
    store.record(db, state, receipt)
    return receipt


def publish(db, state, work, grant, binding, input_sha, produce):
    lane = grant["lane"]
    dest = destination(work, lane)
    intent = {"action": "job", "lane": lane, "run": state["run"],
              "active": state["active"], "input_sha256": input_sha}
    intent["job_id"] = digest([binding, intent])
    if state.get("pending_job"):
        require(state["pending_job"]["intent"] == intent, "job changed; inspect status first")
        finish(db, state, dest, recovered=True)
    previous = state.get("last_job")
    if previous and previous["job_id"] == intent["job_id"] and previous["outcome"] == "published":
        require(matches(dest, previous), "prior job output changed; inspect status")
        return {**previous, "replayed": True}

    pending = {"intent": intent, "attempt": secrets.token_hex(12)}
    state["pending_job"] = pending
    store.record(db, state, {**intent, "outcome": "pending"})
    output, info = produce()
    temp = dest.with_name(".job-" + pending["attempt"])
    with temp.open("xb") as stream:
        stream.write(output)
        stream.flush()
        os.fsync(stream.fileno())
        stat = os.fstat(stream.fileno())
    pending["identity"] = [stat.st_dev, stat.st_ino]
    pending["staged"] = {**info, "output_sha256": sha(output), "output_bytes": len(output)}
    store.record(db, state, {**intent, "outcome": "pending"})
    grants.authorize(grant, "job")
    os.replace(temp, dest)
    receipt = finish(db, state, dest, recovered=False)
    require(receipt["output_verified"], "job publication unverified; inspect status")
    return receipt
