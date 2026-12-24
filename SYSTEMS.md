# OC-038 · guarded systems comparison

**Separate operator exercise, not a rehearsal step.** [Normal offline setup](NATIVE.md) and the [disposable proxy lab](BOUNDARY.md) provision neither a systems grant nor devices. Leave them unchanged. Check the signed build first with the existing non-root offline suites (`python3 -B -m unittest discover -s tests -v` and `node --test tests/plugin.test.mjs`). Test doubles do not establish physical results or policy enforcement.

## Target preparation

Use the exact reviewed signed release read-only, trusted Python 3.11+ and system libraries, dedicated non-root identity, private process and disconnected network namespaces, trusted local storage with flock, atomic rename and directory fsync. The operator, not the agent, supplies approved device nodes, live temperature, occupancy and free-space guards and a hard watchdog over **all** target processes. Stop if any prerequisite is uncertain. No host tuning or credential forwarding.

- Set canonical absolute, disjoint private `INFERENCE_LAB_GRANTS` and `INFERENCE_LAB_WORK` on the **target** only. Use owned 0700 roots and a new 0700 `INFERENCE_LAB_WORK/systems` per independent authorization, outside source. Preserve it across reconnects. Provide only `INFERENCE_LAB_GRANTS/systems.json`, an owned single-link regular 0400 file on a read-only mount, ≤1024 bytes. No symlinks. Exactly three fields, no duplicate keys. Example **deliberately expired**:

  ```json
  {"choice":"cuda_compare","run":"0123456789abcdef","until":1}
  ```

  Choose `cuda_compare` **or** `guest_compare`. Generate a fresh unpredictable run from 8 random bytes (16 lowercase hex characters); `until` is a positive integer Unix time in seconds, in the future by at most 86400 seconds. Do not reuse, rotate or extend a grant in place. Keep it available for inspection after expiry.
- **CUDA:** leave `systems` empty. Meet [CUDA admission](CUDA.md) before granting the trial, including the one built-in job. Only the target starts the fixed CLI from the release root using its own Python and only `CUDA_CACHE_DISABLE=1`. No standalone run as a preflight.
- **Guest:** the only initial entry is `INFERENCE_LAB_WORK/systems/guest` (0700). Follow [guest preparation](guest/README.md) there and complete exactly one independently verified control `baseline`. Stop before `trial`. Require the original pinned grant and intact journal. Keep the target controller single-threaded. The tool cannot prepare, baseline, drill or recover.

## Wiring and checks

Load the [six-tool profile and current skill](NATIVE.md#3-native-discovery-and-fresh-turn) with only `INFERENCE_LAB_BOUNDARY` for routing. The operator wires the real OpenShell policy proxy and existing bound TLS broker to the already enrolled, pinned, fixed OpenSSH transport **outside** the plugin. Use the existing forced command contract, one bounded strict JSON request on stdin to the signed `native_bridge.py` (`-I -B -S`, fixed target roots), one JSON result on stdout, exit 0 or refusal 2. No new endpoint, arbitrary command, client, policy override or local fallback. Check target/session/nonce binding; only mode and `bound` accompany a bound result.

1. In `recover`, `POST /v1/status` with `{"action":"status","lane":"systems"}` is read-only. Check one `offers` entry and `run` only when `ready`. A valid `PUT /v1/trial` must get a proxy 403 with no forwarding or debit. Verify independently, not by a target refusal.
2. Only under separate authorization in `tune`, use `inference_lab_trial` with exactly `lane`, offered `run` and `choice` once. The bridge adds `action: trial`. A durable `debit.json` precedes launch. Keep `receipt.json` and any partial files private. Reopen same-route status and compare the decision and verified restoration. A rejection is not a gain. Only two passing CUDA splits can qualify packed for the one local job. Guest timings are descriptive. Nothing is kept.

## Deadlines and recovery

The JS child has 60 s, the guarded socket 49 s and the shipped broker 51 s. The disposable SSH test has a 44 s command and 42 s target limit; verify the separate operator transport's own limits. CUDA has 20 s internal checks and a 30 s child I/O deadline. Guest probe (3 s), two boots (up to 30 s each), kill/reap (up to 2 s each) and I/O can exceed the route. Budget for the inverse independently. Never count on a reply, weaken guards, or assume disconnect cancels work.

On denial, timeout, missing reply, `hold` or mismatch, **never retry the trial**. Preserve both roots. Have the operator confirm process exit, device safety and no surviving VM. Inspect only guarded systems status on the same target; it cannot finish work. If necessary, only the operator may use the separate [guest recovery procedure](guest/README.md) after confirming safe isolation. Its CLI status can itself boot a reconciliation control. Unexpected recovery ends the study, never reopens it. Do not edit, delete or rewind records. Checksums and replay detect inconsistency, not a malicious same-UID writer. No host restoration or general hardware gain is established.
