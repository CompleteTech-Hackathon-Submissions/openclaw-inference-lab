# OpenClaw Device Lab · CompleteTech LLC

**Independently accepted: the opt-in OpenShell and pinned SSH route** on [signed release `274b886`](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-device-lab/commit/274b886111c175fe65b8785903a11b4a63c6c1d6). Local operation remains the default. [Disconnected CI](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-device-lab/actions/runs/51253978641), [model-free boundary checks](REPRODUCIBILITY.md#accepted-boundary) and the [four native turns](REPRODUCIBILITY.md#native-operator-session) are separate evidence.

## Who decided what

The operator selected the mode between prompts. OpenClaw chose calls from six tools. OpenShell enforced the route; the target checked grants, measured work and decided whether a change qualified. Selected calls from the native session:

```mermaid
sequenceDiagram
    participant C as OpenClaw
    participant P as OpenShell
    participant B as TLS broker
    participant T as SSH target
    Note over C,P: OC-024 · recover
    C->>P: Report baseline
    P-->>C: HTTP 403 · stop
    Note over B,T: No baseline forwarded
    Note over C,P: OC-026 · tune
    C->>P: Choose trial 3
    P->>B: Allow
    B->>T: Test 3 workers against 2
    T-->>B: 11/12 wins, rolled back
    B-->>P: Trial evidence
    P-->>C: Eligible for confirmation
    C->>P: Request keep 3
    P->>B: Allow
    B->>T: Compare again
    T->>T: 12/12 wins, gates pass, retain 3
    Note over C,P: OC-027 · recover
    C->>P: Request restore
    P->>B: Allow
    B->>T: Restore original profile
    T->>T: Verify 1 worker and original fingerprint
```

**A faster median alone was insufficient.** In OC-025, the report trial won 12/12 pairs but failed stability. OpenClaw made no keep call and used the original report configuration. Across all four turns, 20 calls produced one denial and 19 bound receipts matching 19 SSH executions on one disposable target.

See [boundary setup and trust limits](BOUNDARY.md), [local native setup](NATIVE.md) and [exact prompts](PROMPTS.md). The timings cover synthetic workloads measured on the target, not whole-device or end-to-end agent performance.

## M1: local report optimization (independently reviewed)

The operator supplies a recurring count-by-group report, minimum latency reduction, expected reads and maximum index size. The lab imports a CSV into its own SQLite database. Only a verified index can survive in that working copy. Future `report` invocations use the retained index naturally. The source CSV and host configuration are not modified. This is not a claim about overall machine performance.

See [PLAN.md](PLAN.md) for review criteria and future lanes, [current skill](skills/device-lab/SKILL.md) for the OpenClaw decision procedure and [PROMPTS.md](PROMPTS.md) for the public-safe prompt ledger. The following standalone CLI exercise is for the operator and uses a separate, disposable M1 lab. Do not give the agent CLI access or use this CLI on native grant volumes. No network, external service, system tuner or campaign is needed.

## Independent checks

Use a disposable private **non-root Linux** sandbox with Python 3.11+, standard-library `sqlite3` (SQLite 3.33+), and a local filesystem supporting SQLite locks, fsync and directory `flock`. Use a trusted checkout as the working directory. No package install or elevation. Keep scratch on private writable storage via the sandbox's existing temporary-directory settings. The source can be read-only. Do not use a shared production account or import secrets.

```sh
python3 -B -c 'import os,sqlite3,sys; print(sys.version,sqlite3.sqlite_version); assert os.getuid()!=0'
python3 -B -m unittest discover -s tests -v
```

The tests create their own temporary directories. Policy tests use synthetic vectors; fault and transaction tests control verdicts to exercise both branches with real SQL. The kill test terminates **its own forked test child** after index creation. The live subprocess test invokes the unmodified CLI, checks the observed branch and never requires a speedup. No synthetic test result constitutes performance evidence.

### First real comparison

In the same sandbox, use a fresh, empty, owned mode-0700 directory **outside the source tree**. These are operator commands, not a transcript of a run. Save command output privately outside the lab directory. Do not paste the whole workflow blindly: inspect each decision point.

```sh
LAB=$(mktemp -d)
lab() { python3 -B -m device_lab --lab "$LAB" "$@"; }
lab init --example --where site=S07 --where channel=web --group status \
  --min-pct 20 --reads 1000 --budget-kib 4096
lab report
lab baseline
lab status
```

`--example` generates 60,000 deterministic tickets; it does not supply performance results or decisions. `report` returns actual counts, answer digest, query time and plan. The initialized goal above asks for at least 20% lower warm query latency, charging index construction across 1,000 future reports, with at most 4,096 KiB of live index pages. `baseline` starts a new run, invalidating older selections. Do not rebaseline on resume: use `status`.

**Stop if `baseline.stop` is present.** Otherwise examine `baseline.hits`, `plan`, `samples_ns`, and `offers`. Copy the `run` value from this baseline. Select only an offered name; for the two-predicate example consider `cover` if the payload fits comfortably. `narrow` instead tests only the most selective key. The skill explains how to choose. These variables are placeholders, not measured values.

```sh
RUN='replace-with-run-from-status'
CHOICE='cover'
lab trial --run "$RUN" --choice "$CHOICE"
lab status
```

A trial **always rolls back**. Require `event.outcome=rolled_back`, `event.before == event.after`, `verified == original` and `installed=null`. Inspect `trials[CHOICE]`. No pass means no permission to keep. A second offered choice may be tested once if the first result justifies it. Do not retry noise until it passes. A zero exit code means the operation was handled, **not** that a change was retained.

Only for a passing trial and with explicit retention authorization for this copy:

```sh
lab keep --run "$RUN" --choice "$CHOICE"
lab status
lab report
```

Keep rebuilds the selected index and performs a fresh comparison. Only count a win if `confirmation.passed` is true, `installed` matches, `verified == active != original`, the reopened plan uses that index and the report still matches the original answer. Otherwise require the original proof and no index. Never report a failed or inconclusive comparison as a gain.

If installed, test undo. Then inspect the full chronological local journal:

```sh
lab restore --run "$RUN"  # only if installed
lab status
lab report
lab history
```

Require `verified == original`, `installed=null`, the original plan and identical report counts. Preserve the run evidence even if nothing won. The lab directory is deliberately not deleted by the CLI.

### Operator data instead of the example

Start a **different** empty directory and reuse the shell function above. Replace the column names and public filter values with those for a real operator-approved file. Check returned counts independently before any optimization. The input is read from standard input, not opened by the lab.

```sh
LAB=$(mktemp -d)
lab init --csv --where region=west --where queue=support --group outcome \
  --min-pct 25 --reads 500 --budget-kib 2048 < tickets.csv
lab report
lab baseline
```

CSV: UTF-8, header plus 1–100,000 rows, at most 16 MiB input, 2–12 distinct case-sensitive headers matching `[A-Za-z][A-Za-z0-9_]{0,31}`, at most 256 UTF-8 bytes per field, no NUL. Values are exact text, not numbers. Use 1–3 distinct equality filters and a separate grouping column, up to 2,048 output groups. Bounds: 10–95% minimum reduction, 1–1,000,000 reads and 1–65,536 KiB. Arguments may be visible to local processes. Use only non-sensitive labels/values; do not share raw data, paths, counts or unredacted evidence publicly.

## What the verifier should recompute

- A Python counter computes the expected ordered counts during import. Every SQL result is fully fetched and independently checked against that answer's SHA-256. Timings use `perf_counter_ns` for SQL execution through materialization, excluding digesting, import, CLI startup and audit. This is a static, warmed, read-only workload, not write throughput or end-to-end application latency.
- A baseline uses a warm-up and 12 reads. A scan, nonempty matches, selectivity of at most 25% for the proposed keys, and a text payload within budget are required. Sort filters by measured matching row counts, then column position. `narrow` indexes the first; `cover` includes all plus the grouping column. No forced query plans or user SQL.
- Trial and confirmation each use a separate reader pinned to the original on-disk snapshot and a writer with an uncommitted index. Both connections use private caches and uncached statement preparation. Require actual planner use and positive incremental live page bytes within budget. The budget limits retained index pages, not temporary memory, journal space or total DB size. `build_ns` measures CREATE INDEX, not commit/fsync or future write maintenance.
- After warm-up, take 12 pairs, alternating AB and BA. For **each** series, all times must be positive and at least 10 of 12 must be within 25% of its median. The control median must be within 25% of the original baseline median. Charge `ceil(build_ns / reads)` to each candidate time. At least 10 pairs **and** the adjusted median must meet the minimum reduction: `100 × (candidate + charge) <= (100 − min_pct) × control`. This is a conservative operational rule, not a statistical confidence claim.
- Each offered choice can be tried once per run and only one confirmation is allowed. The journal records pending intent before DDL; a retained index and terminal decision commit together. Ordinary failures, handled interruptions, trials and failed confirmations roll back and recheck the prior logical fingerprint. After a hard kill or uncertain exit, **run `status` first**. SQLite resolves its journal; Device Lab reconciles unfinished intent, verifies the pre-change state and records recovery. If a commit already completed, report that state rather than pretending it was undone. Do not continue on missing proof. Preserve a mismatched lab for review; never edit the DB to clear a guard. Interrupted initialization may require a new empty lab.
- Logical proof checks SQLite integrity, all workload rows including row IDs, the exact report, spec/goal and table/index schema. It excludes evidence history, free pages and file layout: restoration is not byte-for-byte file replacement. The log is local, not signed or resistant to a malicious same-user process. Use only trusted lab-created files in an exclusive sandbox. Directory checks and locks are **not** OS-level confinement. Hardware remains unknown. There is no OpenShell enforcement, SSH access or privileged tuning in M1.
