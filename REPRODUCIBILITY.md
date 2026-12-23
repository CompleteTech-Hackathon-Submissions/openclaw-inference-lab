# Device Lab · M2 reproducibility record

**Signed release:** `7eadcb66dab85e9fd893310be6ea83c28d2c6675`. Source: independent operator verification reported in [OC-021](PROMPTS.md#oc-021--operator--builder--evidence-checkpoint). This checkpoint did not rerun the release.

**Disconnected checks:** 30 Python and 3 Node tests passed, zero skipped. Duplicate-key request and grant tests left no database. After SIGKILL at output rename, recovery reconciled the archive and retry left it untouched.

**Separate native exercise:** Fresh OpenClaw 2026.12.17 with OpenAI GPT-6.3 Astra Max, the [reviewed skill](skills/device-lab/SKILL.md) as bootstrap, six lab tools only, private non-root Linux sandbox. Synthetic inputs, real timings. No OpenShell or SSH.

| Prompt | Observed result |
|---|---|
| OC-016 · 10 calls | Compression confirmation: 1 → 2 workers, 19.071 → 10.296 ms; then 2 → 3 workers, 9.921 → 7.596 ms. Both trials and both confirmations won 12/12 pairs each. GNU gzip decoded the distinct job byte-exactly. |
| OC-017 | After gateway restart, status and job showed three workers persisted. Prior output was reused, **not timed again**. |
| OC-018 | Status → restore → status returned to one worker and the original fingerprint. |
| OC-019 · 6 calls | Selected `cover`. Warm query confirmation: 1.422502 → 0.059690 ms, or **0.086083 ms** charging construction over 1,000 reads. Trial and confirmation each won 12/12 pairs. Independent CSV counts matched. |
| OC-020 · 3 calls | Restored the original index-free state. Both private outputs remained intact. |

## Reproduce

1. Use the signed revision and run [the disconnected checks](NATIVE.md#1-run-the-offline-checks). The new [CI workflow](.github/workflows/tests.yml) runs only the test suites, not a controller or benchmark acceptance test.
2. Follow [the disposable setup](NATIVE.md#2-operator-only-create-one-disposable-exercise) and native allowlist. Submit [OC-016 through OC-020](PROMPTS.md) unchanged, one at a time, restarting the gateway before OC-017 while preserving grants and work storage.
3. Check the private receipts, decode the archive, recount the CSV and compare restored fingerprints as in [the verification protocol](NATIVE.md#4-independent-output-and-evidence-checks). Retain noisy or inconclusive results. Each CPU step has its own control; do not combine reductions or extrapolate to whole-device performance.
