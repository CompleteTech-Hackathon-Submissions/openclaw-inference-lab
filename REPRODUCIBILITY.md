# Inference Lab · reproducibility record

## Accepted boundary

[Signed release `274b886111c175fe65b8785903a11b4a63c6c1d6`](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/commit/274b886111c175fe65b8785903a11b4a63c6c1d6) · [Actions run 51253978641](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/actions/runs/51253978641) · [operator record OC-016](PROMPTS.md). Results below are independent verifier observations, not a rerun during documentation.

| Check | What passed |
|---|---|
| Disconnected suites | Actions passed. Independent local run: 34 Python and 3 Node tests. CI alone does not verify the boundary. |
| [Real `--test`](BOUNDARY.md#operator-steps), no model | Exit 0 in a disposable Linux namespace with the pinned NVIDIA OpenShell supervisor and pinned SSH. Denied baseline and keep produced zero new origin HTTP requests, SSH activity or target file changes. Allowed report confirmation won 12/12 pairs; output and restoration checked. Wrong pin, wrong command, direct CONNECT and offline no-fallback controls passed. |
| Isolated native Gateway `tools.invoke`, no model | The same valid baseline was denied and allowed under the respective policies, with status checked before and after. |

## Native operator session

A **separate** OpenClaw 2026.12.17 session used OpenAI GPT-6.3 Astra Max and the same six tools. The operator switched modes only between completed prompts. OpenClaw chose every call; no alternate model, relay model or scripted choice policy. The target measured real work on synthetic inputs. See [exact prompts OC-012–OC-015](PROMPTS.md) and [verifier transport](BOUNDARY.md#verified-controller-path).

| Turn and mode | Calls in order | Result |
|---|---|---|
| OC-012 · `recover` | status → baseline | Status alone reached SSH. OpenShell returned HTTP 403 for the valid report baseline. OpenClaw stopped; no report state was created. |
| OC-013 · `tune` | status → baseline → trial `cover` → status → job | Same goal. Despite 12/12 pair wins and medians of 1,543,666.5 ns control vs 78,026 ns adjusted, stability failed. **Zero keep calls.** Rollback verified; the control produced a 120-byte report. CSV counts and digest checked independently. |
| OC-014 · `tune` | status → baseline → trial 2 → keep 2 → status → baseline → trial 3 → keep 3 → status → job | Both decisions below were independently recomputed. A distinct job receipt verified 1,572,864 input bytes → 797,179 compressed bytes. |
| OC-015 · `recover` | status → restore → status | Reopened at three workers. After undo, `original`, `active` and `verified` matched at one worker. Report state was also original. |

**OC-014 · retention evidence.** The goal was at least 15% lower latency. A trial rolls back; `keep` runs a fresh comparison. Each row has its own measured control.

| Workers | Trial wins | Confirmation control (ns) | Confirmation candidate (ns) | Confirmation wins |
|---|---:|---:|---:|---:|
| 1 → 2 | 12/12 | 18,340,771.5 | 9,566,551 | 12/12 |
| 2 → 3 | 11/12 | 9,278,303.5 | 7,117,844 | 12/12 |

For example, 7,117,844 ns is below 85% of the fresh two-worker control, 9,278,303.5 ns. The [other acceptance checks](REPORT.md#what-the-verifier-should-recompute) still matter, as OC-013 shows. Do not add step percentages. The report confirmation in `--test` and the rejected OC-013 trial were different runs.

**Reconciliation:** 2 + 5 + 10 + 3 = 20 calls. One denied, 19 distinct bound receipts on one target and 19 SSH executions. The environment was disposed after verification. These are workload timings, not agent throughput or whole-machine performance.

## Earlier M2 local release

**Signed release:** `7eadcb66dab85e9fd893310be6ea83c28d2c6675`. Source: independent operator verification reported in [OC-009](PROMPTS.md#oc-009--operator--builder--evidence-checkpoint). This checkpoint did not rerun the release.

**Disconnected checks:** 30 Python and 3 Node tests passed, zero skipped. Duplicate-key request and grant tests left no database. After SIGKILL at output rename, recovery reconciled the archive and retry left it untouched.

**Separate native exercise:** Fresh OpenClaw 2026.12.17 with OpenAI GPT-6.3 Astra Max, the [reviewed skill](skills/inference-lab/SKILL.md) as bootstrap, six lab tools only, private non-root Linux sandbox. Synthetic inputs, real timings. No OpenShell or SSH.

| Prompt | Observed result |
|---|---|
| OC-004 · 10 calls | Compression confirmation: 1 → 2 workers, 19.071 → 10.296 ms; then 2 → 3 workers, 9.921 → 7.596 ms. Both trials and both confirmations won 12/12 pairs each. GNU gzip decoded the distinct job byte-exactly. |
| OC-005 | After gateway restart, status and job showed three workers persisted. Prior output was reused, **not timed again**. |
| OC-006 | Status → restore → status returned to one worker and the original fingerprint. |
| OC-007 · 6 calls | Selected `cover`. Warm query confirmation: 1.422502 → 0.059690 ms, or **0.086083 ms** charging construction over 1,000 reads. Trial and confirmation each won 12/12 pairs. Independent CSV counts matched. |
| OC-008 · 3 calls | Restored the original index-free state. Both private outputs remained intact. |

### Reproduce the earlier local exercise

1. Use the signed revision and run [the disconnected checks](NATIVE.md#1-run-the-offline-checks). The new [CI workflow](.github/workflows/tests.yml) runs only the test suites, not a controller or benchmark acceptance test.
2. Follow [the disposable setup](NATIVE.md#2-operator-only-create-one-disposable-exercise) and native allowlist. Submit [OC-004 through OC-008](PROMPTS.md) unchanged, one at a time, restarting the gateway before OC-005 while preserving grants and work storage.
3. Check the private receipts, decode the archive, recount the CSV and compare restored fingerprints as in [the verification protocol](NATIVE.md#4-independent-output-and-evidence-checks). Retain noisy or inconclusive results. Each CPU step has its own control; do not combine reductions or extrapolate to whole-device performance.
