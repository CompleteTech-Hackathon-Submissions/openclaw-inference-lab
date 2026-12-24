"""Local CLI. No daemon, arbitrary SQL, remote interface or host tuning."""

import argparse
import signal
import sqlite3
import sys

from . import Refused, encode, engine, measure, store, workload


def arguments(argv):
    parser = argparse.ArgumentParser(prog="python3 -m inference_lab", allow_abbrev=False)
    parser.add_argument("--lab", required=True, help="existing, private 0700 directory")
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init", allow_abbrev=False, help="import a private working copy")
    inputs = init.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--csv", action="store_true", help="read UTF-8 CSV on standard input")
    inputs.add_argument("--example", action="store_true", help="generate reproducible ticket data")
    init.add_argument("--where", action="append", required=True, metavar="COLUMN=VALUE")
    init.add_argument("--group", required=True, help="column whose values are counted")
    init.add_argument("--min-pct", required=True, type=int, help="minimum latency reduction")
    init.add_argument("--reads", required=True, type=int, help="expected reads per index build")
    init.add_argument("--budget-kib", required=True, type=int, help="maximum live index KiB")
    for action in ("baseline", "status", "history", "report"):
        commands.add_parser(action)
    for action in ("trial", "keep", "restore"):
        cmd = commands.add_parser(action, allow_abbrev=False)
        cmd.add_argument("--run", required=True)
        if action != "restore":
            cmd.add_argument("--choice", required=True, choices=tuple(measure.INDEXES))
    return parser.parse_args(argv)


def run(argv, stdin):
    opts = arguments(argv)
    new = opts.action == "init"
    with store.private_lab(opts.lab, create=new) as path:
        if new:
            source = workload.example_rows() if opts.example else workload.csv_rows(stdin)
            spec, rows = workload.prepare(source, opts.where, opts.group, opts.min_pct,
                                          opts.reads, opts.budget_kib)
            store.reserve(path)
            with store.connect(path, new=True) as db:
                return engine.initialize(db, spec, rows)
        with store.connect(path) as db:
            return engine.operate(db, path, opts.action, getattr(opts, "run", None),
                                  getattr(opts, "choice", None))


def interrupted(_signum, _frame):
    raise KeyboardInterrupt


def main():
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    try:
        result = run(sys.argv[1:], sys.stdin.buffer)
        print(encode(result))
        return 0
    except KeyboardInterrupt:
        message, code = "interrupted; inspect status before proceeding", 130
    except Refused as exc:
        message, code = str(exc), 2
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as exc:
        message, code = type(exc).__name__ + "; inspect status before proceeding", 1
    print(encode({"error": message}), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
