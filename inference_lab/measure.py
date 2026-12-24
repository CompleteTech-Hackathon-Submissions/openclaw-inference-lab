"""Evidence-only proposals and paired warm-read comparisons. No privileged operations."""

from statistics import median
from time import perf_counter_ns

from . import require
from .workload import column, plan, report

SAMPLES = 12
QUORUM = 10
INDEXES = {"narrow": "lab_narrow", "cover": "lab_cover"}


def stable(samples):
    if len(samples) != SAMPLES or min(samples) <= 0:
        return False
    center = median(samples)
    return sum(4 * abs(t - center) <= center for t in samples) >= QUORUM


def baseline(db, spec):
    """Only propose indexes on observed scans with sufficiently selective predicates."""
    path = plan(db, spec)
    hits = {}
    for i, value in spec["filters"]:
        sql = f"SELECT count(*) FROM facts WHERE {column(spec, i)} = ?"
        hits[i] = db.execute(sql, (value,)).fetchone()[0]
    order = sorted(hits, key=lambda i: (hits[i], i))
    labels = spec["labels"]
    report(db, spec)  # untimed warm-up
    times = [report(db, spec)[0] for _ in range(SAMPLES)]
    result = {
        "plan": path, "samples_ns": times, "median_ns": median(times),
        "hits": {labels[i]: hits[i] for i in order}, "offers": {}, "excluded": {},
    }
    if not stable(times):
        result["stop"] = "unstable_baseline"
    # SQLite before 3.36 also includes TABLE in this EXPLAIN description.
    elif not any(line.startswith(("SCAN facts", "SCAN TABLE facts")) for line in path):
        result["stop"] = "no_scan"
    elif not spec["matched"]:
        result["stop"] = "empty_result"
    if "stop" in result:
        return result
    options = {"narrow": ([order[0]], hits[order[0]]),
               "cover": (order + [spec["group"]], spec["matched"])}
    for name, (columns, matched) in options.items():
        if matched * 4 > spec["rows"]:
            result["excluded"][name] = "more_than_one_quarter_matches"
            continue
        # Even just the text payload may exceed the budget. Check real pages after building.
        fields = "+".join(f"length(CAST({column(spec, i)} AS BLOB))" for i in columns)
        payload = db.execute(f"SELECT sum({fields}) FROM facts").fetchone()[0]
        if payload > spec["goal"]["budget_bytes"]:
            result["excluded"][name] = "payload_over_budget"
            continue
        result["offers"][name] = {"ids": columns, "columns": [labels[i] for i in columns],
                                   "payload_bytes": payload, "matched": matched}
    if not result["offers"]:
        result["stop"] = "no_eligible_index"
    return result


def evaluate(original, control, candidate, build_ns, goal):
    """A conservative screen, not a confidence interval or a whole-machine score."""
    require(len(original) == len(control) == len(candidate) == SAMPLES, "incomplete comparison")
    cost = (build_ns + goal["reads"] - 1) // goal["reads"]
    target = 100 - goal["min_pct"]
    wins = sum(100 * (b + cost) <= target * a for a, b in zip(control, candidate))
    before = median(control)
    after = median(candidate) + cost
    checks = {
        "stable": all(stable(s) for s in (original, control, candidate)),
        "comparable": 4 * abs(before - median(original)) <= median(original),
        "median_goal": 100 * after <= target * before,
        "paired_goal": wins >= QUORUM,
    }
    return {"passed": all(checks.values()), "checks": checks, "winning_pairs": wins,
            "build_per_read_ns": cost, "control_median_ns": before,
            "adjusted_median_ns": after}


def used_bytes(db):
    pages = db.execute("PRAGMA page_count").fetchone()[0]
    free = db.execute("PRAGMA freelist_count").fetchone()[0]
    return (pages - free) * db.execute("PRAGMA page_size").fetchone()[0]


def paired(control, candidate, spec):
    for db in (control, candidate):
        report(db, spec)
    a, b = [], []
    for i in range(SAMPLES):
        # Alternate AB and BA. Every result is materialized and checked, not just the first.
        if i % 2:
            b.append(report(candidate, spec)[0])
            a.append(report(control, spec)[0])
        else:
            a.append(report(control, spec)[0])
            b.append(report(candidate, spec)[0])
    return a, b


def compare(writer, reader, spec, original, name):
    """Caller owns the transaction; the second connection pins the pre-index snapshot."""
    require(plan(reader, spec) == original["plan"], "control plan changed")
    columns = ",".join(column(spec, i) for i in original["offers"][name]["ids"])
    before = used_bytes(writer)
    statement = f"CREATE INDEX {INDEXES[name]} ON facts ({columns})"
    start = perf_counter_ns()
    writer.execute(statement)
    build_ns = perf_counter_ns() - start
    size = used_bytes(writer) - before
    path = plan(writer, spec)
    result = {"passed": False, "plan": path, "build_ns": build_ns, "index_bytes": size}
    if not 0 < size <= spec["goal"]["budget_bytes"]:
        return {**result, "stop": "page_budget"}
    if not any(f"INDEX {INDEXES[name]}" in line for line in path):
        return {**result, "stop": "planner_did_not_use_index"}
    a, b = paired(reader, writer, spec)
    result.update(control_ns=a, candidate_ns=b, order="AB,BA x 6")
    result.update(evaluate(original["samples_ns"], a, b, build_ns, spec["goal"]))
    if not result["passed"]:
        result["stop"] = "inconclusive_or_goal_missed"
    return result
