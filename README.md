<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="openclaw-device-lab by CompleteTech LLC" width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**CompleteTech-Hackathon-Submissions** · [All repositories](https://github.com/CompleteTech-Hackathon-Submissions) · [Docs](docs/) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · Internal
<!-- showcase:nav:end -->

<div align="center">

# OpenClaw Device Lab



<!-- showcase:tagline:start -->
<!-- showcase:tagline:generated sha256=28bbcc7e0f8fc6ff843615c5678df093e0a117b27a84d31c142715939a97c596 -->
**Run bounded gzip and SQLite tuning experiments with OpenClaw and keep only verified gains.**
<!-- showcase:tagline:end -->

</div>

---

[OC-001 · initial request](PROMPTS.md#oc-001--operator--builder--initial-request)

## New: physical laptop lab

Open **[studies/physical/lab.html](studies/physical/lab.html)** from a local checkout. Three native OpenClaw runs (OC-035, OC-039, OC-040) on a physical Dell Inspiron 16 Plus 7630 over OpenSSH. The CPU change cleared the 15% gate and was restored. The GPU change was rejected. The guest kernel run is descriptive only.

This is different from the earlier overview below, whose two studies ran on **disposable control targets on the controller machine**. See also the [CPU workbench](studies/physical/index.html) and [case study](CASE_STUDY.md#physical-laptop-studies).

## Start here: the research overview

Open [index.html](index.html) from a local checkout. No server or connection is needed. **The 82% cut was rejected. The 45% cut got the job.**

Reading path for a developer:

1. [Overview](index.html): paired reductions, rank intervals, the 15% goal and each phase.
2. Study 1, packed rejected: [report](reports/field-report.md), [CSV](reports/matched-pairs.csv), [workbench](reports/index.html).
3. Study 2, pooled confirmed, kept, then restored: [report](studies/pooled/field-report.md), [CSV](studies/pooled/matched-pairs.csv), [workbench](studies/pooled/index.html).
4. [Case study](CASE_STUDY.md) for calls, policy and sources, and [OC-029 and OC-030](PROMPTS.md#oc-029--operator--native-controller--tune--pooled) for the exact requests.
5. Offline checks: `/usr/bin/python3 -B -m unittest tests.test_overview -v` compares the overview with the checked-in CSV and report numbers.

The two studies used separate disposable CPU labs and are never pooled. The classifier is tiny and synthetic. Neither study supports a physical GPU or whole-system claim.

## About

A CompleteTech LLC lab where OpenClaw tunes a bounded workload, the target measures it, and only a verified improvement is kept.

**Evidence:** [signed release `274b886`](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-device-lab/commit/274b886111c175fe65b8785903a11b4a63c6c1d6) · [disconnected CI run](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-device-lab/actions/runs/51253978641) · [model-free boundary checks](REPRODUCIBILITY.md#accepted-boundary) · [native turns](REPRODUCIBILITY.md#native-operator-session). These are separate evidence. The opt-in OpenShell and pinned SSH route was independently accepted on that release. Local operation remains the default.

One actual operator request, [OC-014](PROMPTS.md#oc-014--operator--native-controller--tune--compression):

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

Here, “this computer” was one disposable Linux target running synthetic inputs. OpenClaw raised the compression setting from one worker to two, then to three. Each step had to pass its own fresh confirmation against the setting then in place.

| Confirmation | Control median | Candidate median | Paired wins |
|---|---:|---:|---:|
| 1 → 2 workers | 18.34 ms | 9.57 ms | 12/12 |
| 2 → 3 workers | 9.28 ms | 7.12 ms | 12/12 |

These are two separate comparisons of a timed compression workload, not one combined gain. [Exact values and trial results](REPRODUCIBILITY.md#native-operator-session). The separate authorized job was then compressed and verified.

### Who decided what

| Who | Decided or enforced |
|---|---|
| Operator | Set the goal and grants, and switched policy mode between completed prompts |
| OpenClaw (OpenAI GPT-6.3 Astra Max) | Chose every call from six lab tools |
| OpenShell | Enforced which requests could use the route |
| SSH target | Checked grants, measured work and decided whether a change qualified |

![Decision path: OpenShell refuses a report baseline in recover mode. In tune mode a three-worker trial rolls back, then a fresh comparison keeps three workers. Restore returns to the original one worker.](docs/images/decision-path.svg)

<details>
<summary>Editable Mermaid source for the sequence</summary>

```mermaid
sequenceDiagram
    participant C as OpenClaw
    participant P as OpenShell
    participant B as TLS broker
    participant T as SSH target
    Note over C,P: OC-012 · recover
    C->>P: Report baseline
    P-->>C: HTTP 403 · stop
    Note over B,T: No baseline forwarded
    Note over C,P: OC-014 · tune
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
    Note over C,P: OC-015 · recover
    C->>P: Request restore
    P->>B: Allow
    B->>T: Restore original profile
    T->>T: Verify 1 worker and original fingerprint
```

</details>

### A valid request, stopped by policy

In `recover` mode (OC-012), OpenClaw asked for a report baseline. The request was valid, but that mode does not allow it. OpenShell returned HTTP 403 and OpenClaw stopped. Only the earlier status call reached SSH, and no report state was created.

### A faster index, rejected

In `tune` mode (OC-013), a report index trial won 12/12 pairs, with medians of 1.54 ms for the control and 0.078 ms for the candidate, including the index build charge. It still **failed the stability gate**. OpenClaw made no keep call, the trial rolled back, and the report came from the original configuration. Its counts and digest were checked independently against the CSV.

### How we know the original came back

In OC-015, OpenClaw called status, restore, then status. The target reopened at three workers. After restore, the `original`, `active` and `verified` fingerprints matched at one worker. The report state was also original.

Across OC-012 to OC-015 there were 20 calls: one denied, and 19 bound receipts matching 19 SSH executions on the one target.

### Inference workbench

A [guarded inference run](CASE_STUDY.md) saw a much faster trial, rejected it as unstable and stayed on the original setting. The [offline workbench generator](WORKBENCH.md) turns a private inspection report into an [interactive page](reports/index.html), a [field report](reports/field-report.md) and [matched pairs](reports/matched-pairs.csv). The included files were generated from that run’s replayed snapshot. Open the page from a local checkout.

[![Inference results chart: paired reductions, rank intervals, goal and retention outcome](reports/results.svg)](reports/field-report.md)

### Offline browser companion

Open the [meter inference lab](accelerator/index.html) locally and press **Start comparison** to measure two WebGL2 integer shaders. The browser checks every score and digit, chooses a kernel for one synthetic job and returns to dense. [Guide and JSON review rules](accelerator/README.md). This is separate from the six-tool OpenClaw loop. WebGL2 can run in software, and these measurements are not physical GPU or native CPU evidence.

## Install

There are no packages to install. Use a reviewed checkout of this repository in a disposable environment.

**Local workflow and offline tests**

- Linux, running as a non-root user
- `/usr/bin/python3` 3.11+ with SQLite 3.33+, zlib and threads
- A local filesystem that supports SQLite locks, fsync and directory `flock`
- Node 24.24.0 for the plugin and browser companion tests

**Native workflow**, in addition

- OpenClaw 2026.12.17 with a model controller, in a new isolated profile

**OpenShell and SSH boundary test**, in addition

- An isolated loopback-only network namespace with a private hosts fixture
- Python 3.11, Node 24, OpenSSL and Linux procfs
- AsyncSSH 2.25.0, `openshell-supervisor` 0.1.13 and `sandbox-policy.rego`, staged read-only at the required paths

See the [boundary setup steps](BOUNDARY.md#operator-steps) for paths and required SHA-256 values.

## Quick Start

### Run the tests without a model

From the checkout:

```sh
/usr/bin/python3 -B -m unittest discover -s tests -v
node --test tests/plugin.test.mjs
```

These check local behavior. They do not prove live policy enforcement or a speedup. The separate real boundary test also uses no model, but needs the [isolated setup](BOUNDARY.md#operator-steps) first:

```sh
/usr/bin/python3 -I -B tools/boundary_lab.py --test
```

Only exit code 0 is a pass.

### Try the native workflow

This is the local route, without OpenShell or SSH.

1. [Create one disposable exercise](NATIVE.md#2-operator-only-create-one-disposable-exercise) with synthetic inputs and operator grants.
2. [Load the plugin in a new profile](NATIVE.md#3-native-discovery-and-fresh-turn) and confirm all six tools are available.
3. Give OpenClaw a plain goal, such as the request above, and let it choose the calls.
4. [Check the output and evidence independently](NATIVE.md#4-independent-output-and-evidence-checks).

A noisy or no-win result is a valid outcome. For the guarded route, follow [step 5 of the boundary guide](BOUNDARY.md#operator-steps).

## Usage

The native tools are `device_lab_status`, `device_lab_baseline`, `device_lab_trial`, `device_lab_keep`, `device_lab_restore` and `device_lab_job`. The [current skill](skills/device-lab/SKILL.md) describes the OpenClaw decision procedure.

The rest of this section is the standalone operator guide for local report optimization.

### M1: local report optimization (independently reviewed)

The operator supplies a recurring count-by-group report, minimum latency reduction, expected reads and maximum index size. The lab imports a CSV into its own SQLite database. Only a verified index can survive in that working copy. Future `report` invocations use the retained index naturally. The source CSV and host configuration are not modified. This is not a claim about overall machine performance.

See [PLAN.md](PLAN.md) for review criteria and future lanes, [current skill](skills/device-lab/SKILL.md) for the OpenClaw decision procedure and [PROMPTS.md](PROMPTS.md) for the public-safe prompt ledger. The following standalone CLI exercise is for the operator and uses a separate, disposable M1 lab. Do not give the agent CLI access or use this CLI on native grant volumes. No network, external service, system tuner or campaign is needed.

### Independent checks

Use a disposable private **non-root Linux** sandbox with Python 3.11+, standard-library `sqlite3` (SQLite 3.33+), and a local filesystem supporting SQLite locks, fsync and directory `flock`. Use a trusted checkout as the working directory. No package install or elevation. Keep scratch on private writable storage via the sandbox's existing temporary-directory settings. The source can be read-only. Do not use a shared production account or import secrets.

```sh
python3 -B -c 'import os,sqlite3,sys; print(sys.version,sqlite3.sqlite_version); assert os.getuid()!=0'
python3 -B -m unittest discover -s tests -v
```

The tests create their own temporary directories. Policy tests use synthetic vectors. Fault and transaction tests control verdicts to exercise both branches with real SQL. The kill test terminates **its own forked test child** after index creation. The live subprocess test invokes the unmodified CLI, checks the observed branch and never requires a speedup. No synthetic test result constitutes performance evidence.

### First real comparison

In the same sandbox, use a fresh, empty, owned mode-0700 directory **outside the source tree**. These are operator commands, not a transcript of a run. Save command output privately outside the lab directory. Do not paste the whole workflow blindly: inspect each decision point.

```sh
LAB=$(mktemp -d) || LAB=
lab() { python3 -B -m device_lab --lab "${LAB:?no temporary directory, stop}" "$@"; }
lab init --example --where site=S07 --where channel=web --group status \
  --min-pct 20 --reads 1000 --budget-kib 4096
lab report
lab baseline
lab status
```

`--example` generates 60,000 deterministic tickets. It does not supply performance results or decisions. `report` returns actual counts, answer digest, query time and plan. The initialized goal above asks for at least 20% lower warm query latency, charging index construction across 1,000 future reports, with at most 4,096 KiB of live index pages. `baseline` starts a new run, invalidating older selections. Do not rebaseline on resume: use `status`.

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
LAB=$(mktemp -d) || LAB=
lab init --csv --where region=west --where queue=support --group outcome \
  --min-pct 25 --reads 500 --budget-kib 2048 < tickets.csv
lab report
lab baseline
```

CSV: UTF-8, header plus 1–100,000 rows, at most 16 MiB input, 2–12 distinct case-sensitive headers matching `[A-Za-z][A-Za-z0-9_]{0,31}`, at most 256 UTF-8 bytes per field, no NUL. Values are exact text, not numbers. Use 1–3 distinct equality filters and a separate grouping column, up to 2,048 output groups. Bounds: 10–95% minimum reduction, 1–1,000,000 reads and 1–65,536 KiB. Arguments may be visible to local processes. Use only non-sensitive labels/values. Do not share raw data, paths, counts or unredacted evidence publicly.

### Cleanup after review

Cleanup is manual. Delete only a disposable directory that you created for this exercise, after you have reviewed it and saved the evidence you need. Do not delete a lab that is still in use, has an installed index you want, or has a failed or unresolved check.

Each example creates its own directory, so note each path. Set `LAB` to the one reviewed directory, check the printed path, then remove it:

```sh
printf '%s\n' "${LAB:?nothing selected}"
```

Run the next command only if that path is correct:

```sh
rm -rf -- "${LAB:?nothing selected}"
```

### What the verifier should recompute

- A Python counter computes the expected ordered counts during import. Every SQL result is fully fetched and independently checked against that answer's SHA-256. Timings use `perf_counter_ns` for SQL execution through materialization, excluding digesting, import, CLI startup and audit. This is a static, warmed, read-only workload, not write throughput or end-to-end application latency.
- A baseline uses a warm-up and 12 reads. A scan, nonempty matches, selectivity of at most 25% for the proposed keys, and a text payload within budget are required. Sort filters by measured matching row counts, then column position. `narrow` indexes the first. `cover` includes all plus the grouping column. No forced query plans or user SQL.
- Trial and confirmation each use a separate reader pinned to the original on-disk snapshot and a writer with an uncommitted index. Both connections use private caches and uncached statement preparation. Require actual planner use and positive incremental live page bytes within budget. The budget limits retained index pages, not temporary memory, journal space or total DB size. `build_ns` measures CREATE INDEX, not commit/fsync or future write maintenance.
- After warm-up, take 12 pairs, alternating AB and BA. For **each** series, all times must be positive and at least 10 of 12 must be within 25% of its median. The control median must be within 25% of the original baseline median. Charge `ceil(build_ns / reads)` to each candidate time. At least 10 pairs **and** the adjusted median must meet the minimum reduction: `100 × (candidate + charge) <= (100 − min_pct) × control`. This is a conservative operational rule, not a statistical confidence claim.
- Each offered choice can be tried once per run and only one confirmation is allowed. The journal records pending intent before DDL. A retained index and terminal decision commit together. Ordinary failures, handled interruptions, trials and failed confirmations roll back and recheck the prior logical fingerprint. After a hard kill or uncertain exit, **run `status` first**. SQLite resolves its journal. Device Lab reconciles unfinished intent, verifies the pre-change state and records recovery. If a commit already completed, report that state rather than pretending it was undone. Do not continue on missing proof. Preserve a mismatched lab for review; never edit the DB to clear a guard. Interrupted initialization may require a new empty lab.
- Logical proof checks SQLite integrity, all workload rows including row IDs, the exact report, spec/goal and table/index schema. It excludes evidence history, free pages and file layout: restoration is not byte-for-byte file replacement. The log is local, not signed or resistant to a malicious same-user process. Use only trusted lab-created files in an exclusive sandbox. Directory checks and locks are **not** OS-level confinement. Hardware remains unknown. There is no OpenShell enforcement, SSH access or privileged tuning in M1.

## Notes

- **CPU inference:** [Local CLI and replay](INFERENCE.md) independently checked at `7e73bbf` (54 Python and 3 Node checks). The [six-tool inference lane](NATIVE.md#native-inference-review) and its guarded route have later [operator-reported checks and one agent session](CASE_STUDY.md), which retained no change.
- **What the timings cover:** synthetic workloads measured on the target. They say nothing about whole-device speed or end-to-end agent performance.
- **What the boundary covers:** one enforced route to one disposable target. It is not a managed OpenShell cluster, a machine-wide egress filter, a separate physical host or production isolation. Read the [scope and trust limits](BOUNDARY.md#scope-and-trust).
- **How the native session was wired:** the model-enabled controller ran outside the target's disconnected namespace, through [verifier-only test forwarding](BOUNDARY.md#verified-controller-path) that is not shipped software.
- **Recovery mode** allows status and restore. It can change state by undoing or reconciling work, so it is not read-only.
- **Records:** [reproducibility evidence](REPRODUCIBILITY.md), [native protocol](NATIVE.md), [boundary design](BOUNDARY.md), [plan](PLAN.md) and [numbered prompts](PROMPTS.md).

<!-- showcase:credit:start -->
<!-- generated-by: github-showcase-skill v=1.0.0 std=ct-std-v1 -->
<p align="center"><sub>README styled with <a href="https://github.com/CompleteTech-Skills/github-showcase-skill">github-showcase-skill</a> by CompleteTech LLC · <a href="https://github.com/CompleteTech-Skills/github-showcase-skill#quick-start">Get the skill</a></sub></p>
<!-- showcase:credit:end -->

<!-- showcase:footer:start -->
<p align="center">
  <a href="https://www.complete.tech">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/CompleteTech-Skills/github-showcase-skill/main/assets/brand/logo-dark.png">
      <img src="https://raw.githubusercontent.com/CompleteTech-Skills/github-showcase-skill/main/assets/brand/logo.png" alt="CompleteTech LLC" width="200">
    </picture>
  </a>
  <br>
  Built by <a href="https://www.complete.tech">CompleteTech LLC</a> · Innovation at Every Integration
</p>
<!-- showcase:footer:end -->
