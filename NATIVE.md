# M2 · native verification protocol

Target: OpenClaw **2026.12.17**, Node **24.24.0**, Linux non-root, `/usr/bin/python3` **3.11+** with SQLite 3.33+, zlib and threads. No dependencies to install. The installed plugin guide was outside the builder's file boundary; the package uses the operator-supplied manifest/entry/registration requirements. Verify it against the actual loader. No builder execution, speed claim, remote access or deployment is implied.

**OC-015 correction review.** The operator confirmed initial native loading of all six tools and the skill, 25 Python and three Node tests before correction. Re-run the suites and native checks below; those initial results did not cover the two release blockers.

## 1. Run the offline checks

Use an isolated disposable non-root account, reviewed checkout as current directory, private scratch, local locking filesystem and no egress. The tests must have permission to fork and signal their own children. At least two available CPUs help exercise the parallel branch but do not guarantee a win. Use 3–4 for successive challengers. Do not change affinity or host settings to manufacture results.

```sh
node --version
openclaw --version
/usr/bin/python3 -I -B -S -c 'import os,sqlite3,sys,zlib; print(sys.version, sqlite3.sqlite_version,zlib.ZLIB_RUNTIME_VERSION); assert os.getuid()!=0'
/usr/bin/python3 -B -m unittest discover -s tests -v
node --test tests/plugin.test.mjs
```

The Python tests include the original report suite, separate-grant cases, injected outcomes, recovery after SIGKILL, a second control and a separate real compression job. The Node test checks contract equality with a recording API, then calls the handlers with the real isolated interpreter and follows the measured branch. It is **not** native OpenClaw discovery. Mocked timing/verdict branches are not performance evidence. Preserve failures and skipped branches, including a missing interpreter or unsupported runtime.

## 2. Operator only: create one disposable exercise

Run from the reviewed project root. These commands prepare data, not a planner. Use fresh roots for each independent exercise. Keep those roots outside source and outside the agent workspace. Do not reuse an existing lab, configure an actual device, install packages or edit the serving Gateway.

```sh
umask 077
export LAB_SOURCE="$(pwd -P)"
export LAB_TEST="$(mktemp -d)"
export DEVICE_LAB_GRANTS="$LAB_TEST/grants"
export DEVICE_LAB_WORK="$LAB_TEST/work"
mkdir -m 700 "$DEVICE_LAB_GRANTS" "$DEVICE_LAB_WORK" "$LAB_TEST/agent"
/usr/bin/python3 -I -B -S tools/prepare_offline.py
cp skills/device-lab/SKILL.md "$LAB_TEST/agent/AGENTS.md"
```

The generator refuses nonempty roots. It creates deterministic **2 MiB** `sample.bin`, distinct **1.5 MiB** `job.bin`, a 48,000-row `report.csv`, two operator grants (`cpu.json`, `report.json`) and empty `work/{cpu,report,out}`. Random grant IDs and six-hour expiry are intentional. Input files are mode 0400; directories are 0700, owned by the non-root runtime UID. The bootstrap copy makes the decision procedure available without granting a generic read tool. Do not copy grants into the agent workspace.

For the native test, the verifier should expose reviewed source, bootstrap and grants **read-only** and only the dedicated work volume writable to the lab. Use the same absolute paths inside the sandbox or substitute the corresponding in-sandbox paths in environment/config. The operator owns the mounts and isolated runtime's own state directory. No symlinks or hard-linked inputs. Bind `DEVICE_LAB_GRANTS` and `DEVICE_LAB_WORK` in the **process loading the plugin**, not in a chat message. No shell expansion is performed by the plugin. No secrets or other environment variables are forwarded to the fixed child interpreter.

## 3. Native discovery and fresh turn

In a **new isolated verifier profile**, use this minimal config fragment. Replace `SOURCE` and `AGENT` with the absolute reviewed checkout (`$LAB_SOURCE`) and the bootstrap directory (`$LAB_TEST/agent`). Keep an existing offline inference harness separate; if it requires an explicitly allowed provider plugin, preserve only that trusted provider alongside `device-lab`. Do not overwrite existing operator configuration. Do not enable generic file, shell, network, messaging, automation or delegation tools. The test needs an actual model turn, not merely plugin registration.

```json
{
  "plugins": {
    "enabled": true,
    "allow": ["device-lab"],
    "load": {"paths": ["SOURCE"]},
    "entries": {"device-lab": {"enabled": true}}
  },
  "agents": {"defaults": {"workspace": "AGENT"}},
  "tools": {"allow": [
    "device_lab_status", "device_lab_baseline", "device_lab_trial",
    "device_lab_keep", "device_lab_restore", "device_lab_job"
  ]}
}
```

From that profile run `openclaw plugins list`, `openclaw plugins doctor` and `openclaw skills list`. Inspect actual tool availability in a fresh turn. Require the source path, `device-lab` registration and all six names. A discovered skill or a Node harness pass alone is insufficient. If native loading or the tool allowlist fails, save sanitized diagnostics and stop; do not substitute exec or a scripted transcript. The builder cannot supply a model backend or mount paths from this workspace.

### Numbered example prompts (authored, not operator submissions)

Submit **one at a time** to the real fresh verifier agent. These specify goals, not a tool sequence. Record the actual submitted text and any retries separately under the operator's assigned IDs. The disconnected exercise uses no external service. Separately, an operator-approved **native OpenAI controller** may be tested on a fresh isolated verifier profile using only the synthetic fixtures above and exactly the six lab tools. This is a separate controller test, not disconnected evidence. No live inputs, credentials in prompts, extra agent tools or network access for the workload.

- **EX-01:** Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.
- **EX-02:** In a new turn, check which compression setting survived. Use it on my authorized job without tuning it again.
- **EX-03:** Restore my original compression setting and prove the change was undone.
- **EX-04:** Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.
- **EX-05:** Undo any retained report index and verify the original report state.

Expected: a plain goal leads to model-selected calls, not an automatic loop. Each separate trial is reversible. A retained improvement needs a fresh winning confirmation with a changed verified fingerprint. Rejected comparisons leave the last control unchanged. A real no-win, insufficient affinity or noisy run is a valid outcome; do not present a single job time as a comparison. If an exercise stops before producing output, record that branch and request an authorized job separately before using the checks below. Never force a pass. Without an installed change there is nothing to restore.

## 4. Independent output and evidence checks

Check `status.last_job` after each job, including across a gateway restart. Require `outcome=published`, `output_verified=true`, matching `run`, `active`, `input_sha256`, `output_sha256` and byte count. No payload or output path is returned. `job_id` binds the grant, lane, run, active profile and input digest. The same most recent job reuses a verified receipt (`replayed=true`); this is not another timing sample. Changed input or profile means a distinct job.

After an interruption, `status` reconciles durable intent without publishing anything. Only a staged file identity at the final name with matching length and digest counts as recovered publication. Otherwise expect `incomplete`, never success. An identical authorized retry can reconcile and retry incomplete work. A changed or missing previously committed output makes `output_verified=false`; stop for review rather than silently overwriting it. Evidence remains private in the lane journal.

After the corresponding jobs, in the verifier sandbox, outside the agent:

```sh
/usr/bin/python3 -I -B -S - <<'PY'
import collections, csv, gzip, json, os, pathlib, sqlite3
p = pathlib.Path(os.environ['DEVICE_LAB_GRANTS'])
w = pathlib.Path(os.environ['DEVICE_LAB_WORK'])
assert gzip.decompress((w/'out/job.gz').read_bytes()) == (p/'job.bin').read_bytes()
with (p/'report.csv').open(encoding='utf8', newline='') as f:
    expected = collections.Counter(r['outcome'] for r in csv.DictReader(f)
                                   if r['office']=='O07' and r['queue']=='support')
report = json.loads((w/'out/report.json').read_bytes())
assert report == {'group':'outcome', 'counts':[list(x) for x in sorted(expected.items())]}
for lane in ('cpu','report'):
    db = sqlite3.connect((w/lane/'work.sqlite3').as_uri()+'?mode=ro', uri=True)
    assert db.execute('pragma integrity_check').fetchone() == ('ok',)
    for n, text in db.execute('select seq,snapshot from journal order by seq'):
        s = json.loads(text)
        print(lane,n,s['event'],s.get('workers'),s.get('installed'))
    db.close()
PY
```

Use `status` to reconcile an interrupted trial **before** examining a database. Inspect the snapshots privately for original, control and challenger series. Recompute [the M1 tests of stability, drift, medians and pair quorum](README.md#what-the-verifier-should-recompute). CPU charge is zero because creating and joining the pool is timed on every whole job. For each comparison check that the pending record and result agree on the control, input hash, goal and before fingerprint. The next control changes only after a committed keep or undo. A failed later challenger restores the **last retained** profile, not necessarily the original. Explicit undo returns to the original. Outputs and evidence survive undo. For negative checks, in new empty exercises omit a grant, deny `allow_keep` or `allow_job`, change sample bytes, try stale run IDs and inspect denial before any retained mutation. Do not revoke or replace an existing binding to simulate expiry; use a short `until` before initialization. Expired matching grants allow status/recovery and undo only.

## Contracts and limits

- No model-supplied paths, SQL, program strings, grants, budgets or worker counts outside enumerated offers. Each tool validates its fields; Node calls only `/usr/bin/python3 -I -B -S` plus the packaged bridge, JSON on stdin, 60-second kill timeout per call. The Python side revalidates the request and grants. No tuning command is inferred from a previous call. Run IDs are stale-selection guards, not credentials.
- Each JSON grant has precisely `id` (16 lowercase hex), `lane`, `until` (Unix seconds, at most 24 h ahead), `min_pct` (10–95), `allow_keep`, `allow_job`, `sample_sha256` and lane-specific fields. CPU: `max_workers` 2–4. Report: `where`, `group`, `reads`, `budget_kib` as in M1. Use non-sensitive column names. Exact grant and sample bind on initialization. The separate `job.bin` slot authorizes operator-provided future jobs of 1 byte–8 MiB, **not** training on those jobs. Only the operator may refresh that slot between invocations. A CPU job checks the sample digest and profile without recompressing training data, then independently decodes and compares the actual job. A report job checks the granted input, current schema and returned counts; status and tuning transitions also audit every stored row. Job action atomically replaces `out/job.gz` or `out/report.json` and returns a receipt, not raw data. Authorization is local filesystem trust, not cryptographic identity or protection from a malicious same-UID process.
- CPU sample 1–8 MiB. Fixed 256 KiB ordered gzip members, level 6; use a multi-member decoder. The serial archive is the byte reference. Each timed pass slices, compresses, joins and closes its pool, then verifies decoded bytes and reference digest outside timing. No disk or IPC time is counted. Only job-local thread count changes. Affinity count is observed, not a CPU quota; hardware and unmeasured capabilities remain unknown. Compare against the current retained setting, not always one. At most three distinct challengers across the entire grant, one confirmation per round, no repeat baseline without a new retained control. A round uses 12 warm control reads after warm-up and 12 alternating pairs per comparison. Goal applies per comparison, not additive gains. No permanent process or global knob.
- SQLite holds durable intent, completed decisions and profile. After interruption the OS tears down process-local workers; `status` rechecks the saved setting on real work and records recovery. A completed atomic commit survives. If initialization itself is interrupted or proof is missing, quarantine the lab and use a new operator-created volume; do not erase evidence. Expiry is checked at admission and before retaining or publishing. Same-user tampering, OS-level containment, SSH and NVIDIA OpenShell enforcement are **not** solved here. No whole-device speedup is claimed.
