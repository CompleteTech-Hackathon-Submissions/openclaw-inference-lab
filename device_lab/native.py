"""Strict dispatch for the six native actions. There is deliberately no optimizer loop."""

import io
import re
import sqlite3
import sys
import time

from . import Refused, compression, cpu, encode, engine, grants, jobs, require, store, systems, workload

FIELDS = {"status": set(), "baseline": {"min_pct"}, "trial": {"run", "choice"},
          "keep": {"run", "choice"}, "restore": {"run"}, "job": {"run"}}
CHOICES = {"cpu": ("2", "3", "4"), "report": ("narrow", "cover"),
           "inference": ("pooled", "packed", "dense_pin", "packed_pin"), "systems": systems.CHOICES}


def validate(request):
    require(type(request) is dict, "invalid request")
    action, lane = request.get("action"), request.get("lane")
    require(type(action) is str and action in FIELDS and type(lane) is str and lane in CHOICES,
            "unknown action or lane")
    require(lane != "systems" or action in ("status", "trial"), "invalid systems action")
    keys = {"action", "lane"} | FIELDS[action]
    if action == "baseline" and lane != "inference" and "run" in request:
        keys.add("run")
    require(set(request) == keys, "unexpected or missing field")
    if "run" in keys:
        require(type(request["run"]) is str and re.fullmatch(r"[0-9a-f]{16}", request["run"]),
                "invalid run id")
    if "choice" in keys:
        require(type(request["choice"]) is str and request["choice"] in CHOICES[lane],
                "invalid choice for this lane")
    if action == "baseline":
        require(grants.integer(request["min_pct"], 10, 80 if lane == "inference" else 95),
                "invalid minimum reduction")
    return action, lane


def prepare(lane, grant, binding, data, goal):
    if lane == "cpu":
        require(len(data) >= 4 * compression.CHUNK, "need at least 1 MiB of tuning data")
        return cpu.initialize, (data, grant, binding, goal)
    spec, rows = workload.prepare(workload.csv_rows(io.BytesIO(data)), grant["where"],
                                  grant["group"], goal, grant["reads"], grant["budget_kib"])
    spec.update(binding=binding, until=grant["until"])
    return engine.initialize, (spec, rows)


def job(db, path, roots, grant, state, spec, data, run):
    require(run == state["run"] and not state["pending"], "stale job or pending recovery")
    inputs, work = roots
    lane = grant["lane"]
    if lane == "cpu":
        # Do not recompress the training sample as part of a useful follow-up job.
        cpu.verify_profile(spec, state, data)
        source = grants.read_fixed(inputs / "job.bin", compression.MAX_INPUT)
        input_sha = compression.sha(source)

        def produce():
            ns, output = compression.compress(source, state["workers"])
            return output, {"workers": state["workers"], "input_bytes": len(source), "elapsed_ns": ns}
    else:
        require(workload.schema_proof(db, spec) == state["active"], "report schema changed")
        input_sha = grant["sample_sha256"]

        def produce():
            report = engine.operate(db, path, "report")
            output = encode({"group": report["group"], "counts": report["counts"]}).encode()
            return output, {k: report[k] for k in ("answer_sha256", "elapsed_ns", "plan", "installed")}
    return jobs.publish(db, state, work, grant, spec["binding"], input_sha, produce)


def dispatch(request):
    action, lane = validate(request)
    inputs, work = grants.roots()
    if lane == "systems":
        return systems.dispatch(inputs, work, request)
    grant, binding, data = grants.load(inputs, lane)
    grants.authorize(grant, action)
    if action == "baseline":
        require(request["min_pct"] >= grant["min_pct"], "below grant minimum")
    if lane == "inference":
        from .inference.native import dispatch as inference
        return inference(inputs, work, grant, binding, request)
    summary = {k: v for k, v in grant.items() if k not in ("where", "group")}
    summary["expired"] = time.time() >= grant["until"]
    run, choice = request.get("run"), request.get("choice")
    lab = grants.directory(work / lane)
    new = not any(lab.iterdir())
    with store.private_lab(lab, create=new) as path:
        if new:
            if action == "status":
                return {"grant": summary, "initialized": False}
            require(action == "baseline" and run is None, "need an initial baseline")
            initialize, args = prepare(lane, grant, binding, data, request["min_pct"])
            store.reserve(path)
        with store.connect(path, new=new) as db:
            if new:
                initialize(db, *args)
            spec, state = store.definition(db), store.latest(db)
            require(spec.get("binding") == binding, "grant changed; preserve this lab for review")
            if state.get("pending_job") and action != "job":
                require(action == "status", "unfinished publication; inspect status first")
                jobs.finish(db, state, jobs.destination(work, lane), recovered=True)
            if action == "baseline":
                require(request["min_pct"] == spec["goal"]["min_pct"], "goal is frozen")
                if lane == "report":
                    require(state["run"] is None and run is None, "report baseline already consumed")
            if action == "job":
                result = job(db, path, (inputs, work), grant, state, spec, data, run)
            elif lane == "cpu":
                result = cpu.operate(db, data, action, run, choice)
            else:
                result = engine.operate(db, path, action, run, choice)
            if action == "status":
                last = result.get("last_job")
                if last and last["outcome"] == "published":
                    last["output_verified"] = jobs.matches(jobs.destination(work, lane), last)
                result["decisions"] = [{"seq": row["seq"], "run": row["state"]["run"],
                                        **row["state"]["event"]} for row in store.history(db)
                                       if row["state"]["event"].get("outcome") != "pending"]
            return {"grant": summary, "initialized": True, **result}


def main():
    try:
        raw = sys.stdin.buffer.read(2049)
        require(0 < len(raw) <= 2048, "invalid message size")
        print(encode(dispatch(grants.strict_json(raw))))
        return 0
    except Refused as exc:
        message = str(exc)
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, RuntimeError, OverflowError):
        message = "operator input, storage or grant unavailable; check status"
    # Never forward raw filenames, payloads, tracebacks or subprocess diagnostics.
    print(encode({"error": message}))
    return 2
