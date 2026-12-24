"""A bounded CSV importer and one repeated, parameterized group-count report."""

from collections import Counter
import csv
import hashlib
import io
import re
from time import perf_counter_ns

from . import Refused, digest, encode, require

MAX_BYTES = 16 * 1024 * 1024
MAX_ROWS = 100_000
MAX_GROUPS = 2048
LABEL = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,31}")


def example_rows():
    """Deterministic input, not timings, a query answer or an optimizer decision."""
    yield ["ticket", "site", "channel", "status"]
    for i in range(60_000):
        yield [str(i), f"S{i % 32:02d}", ("web", "phone", "mail", "chat")[(i // 32) % 4],
               ("open", "closed", "pending", "assigned", "resolved")[(i // 128) % 5]]


def csv_rows(stream):
    raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "CSV exceeds 16 MiB")
    try:
        text = raw.decode("utf-8-sig")
        yield from csv.reader(io.StringIO(text, newline=""), strict=True)
    except (UnicodeError, csv.Error) as exc:
        raise Refused("invalid UTF-8 CSV") from exc


def rows_digest(rows):
    h = hashlib.sha256()
    for row in rows:
        h.update(encode(row).encode("ascii") + b"\n")
    return h.hexdigest()


def prepare(source, where, group, min_pct, reads, budget_kib):
    """Compute an oracle in Python, independently of SQL and its query planner."""
    require(10 <= min_pct <= 95 and 1 <= reads <= 1_000_000 and 1 <= budget_kib <= 65_536,
            "goal outside limits: 10..95 percent, 1..1000000 reads, 1..65536 KiB")
    labels = next(source, [])
    require(2 <= len(labels) <= 12 and all(LABEL.fullmatch(x) for x in labels)
            and len(set(labels)) == len(labels), "need 2..12 distinct simple CSV headers")
    require(group in labels and 1 <= len(where) <= 3, "need a group and 1..3 predicates")
    filters = []
    for item in where:
        key, sep, value = item.partition("=")
        require(sep and key in labels and key != group and len(value.encode()) <= 256,
                "invalid equality filter; group column must be distinct")
        filters.append([labels.index(key), value])
    require(len({i for i, _ in filters}) == len(filters), "duplicate filter column")
    group_id = labels.index(group)
    reference = Counter()
    rows = []
    for row in source:
        require(len(rows) < MAX_ROWS, "too many rows")
        require(len(row) == len(labels) and all("\x00" not in s and len(s.encode()) <= 256 for s in row),
                "ragged row, NUL or field over 256 bytes")
        if all(row[i] == value for i, value in filters):
            reference[row[group_id]] += 1
            require(len(reference) <= MAX_GROUPS, "too many result groups")
        rows.append(row)
    require(rows, "empty dataset")
    spec = {
        "labels": labels, "filters": filters, "group": group_id, "rows": len(rows),
        "goal": {"min_pct": min_pct, "reads": reads, "budget_bytes": budget_kib * 1024},
        "matched": sum(reference.values()), "answer_sha256": digest(sorted(reference.items())),
        "rows_sha256": rows_digest([n, *row] for n, row in enumerate(rows, 1)),
    }
    return spec, rows


def column(spec, number):
    # Headers and data are never used as SQL identifiers or fragments.
    require(type(number) is int and 0 <= number < len(spec["labels"]), "invalid column id")
    return f"c{number}"


def populate(db, spec, rows):
    columns = [column(spec, i) for i in range(len(spec["labels"]))]
    schema = ",".join(f"{name} TEXT NOT NULL" for name in columns)
    db.execute(f"CREATE TABLE facts ({schema})")
    marks = ",".join("?" for _ in columns)
    db.executemany(f"INSERT INTO facts VALUES ({marks})", rows)


def query(spec):
    group = column(spec, spec["group"])
    conditions = " AND ".join(f"{column(spec, i)} = ?" for i, _ in spec["filters"])
    values = [v for _, v in spec["filters"]]
    return (f"SELECT {group}, count(*) FROM facts WHERE {conditions} "
            f"GROUP BY {group} ORDER BY {group}", values)


def plan(db, spec):
    sql, params = query(spec)
    return [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sql, params)]


def report(db, spec):
    sql, params = query(spec)
    start = perf_counter_ns()
    rows = db.execute(sql, params).fetchall()
    elapsed = perf_counter_ns() - start
    # Hashing and the independent oracle are deliberately outside query time.
    require(digest(rows) == spec["answer_sha256"], "incorrect report; refusing change")
    return elapsed, rows


def fingerprint(db, spec):
    """Logical workload proof. The evidence log and SQLite page layout are not workload state."""
    require(db.execute("PRAGMA integrity_check(1)").fetchone() == ("ok",), "integrity check failed")
    rows = db.execute("SELECT rowid, * FROM facts NOT INDEXED ORDER BY rowid")
    require(rows_digest(rows) == spec["rows_sha256"], "workload rows changed")
    report(db, spec)
    return schema_proof(db, spec)


def schema_proof(db, spec):
    """Check the active configuration without doing another full query or table scan."""
    schema = db.execute("SELECT type, name, sql FROM sqlite_schema "
                        "WHERE tbl_name='facts' ORDER BY type, name").fetchall()
    return digest({"spec": spec, "schema": schema})
