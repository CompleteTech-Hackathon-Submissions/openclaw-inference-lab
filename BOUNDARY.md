# Disposable OpenShell → SSH proof

**Independently accepted for the scoped route.** On [signed release `274b886`](REPRODUCIBILITY.md#accepted-boundary) the real pinned `--test` returned 0. The separate native Gateway `tools.invoke` check also passed. Neither used a model. The earlier OC-011 failure remains recorded: the broker refused an IP CONNECT authority. The corrected launcher requests hostname CONNECT and the broker accepts **only** `device-lab.test:443`.

**OC-021 update.** The inference extension uses the same six action paths, host pin and forced command. At signed commit `4cf070c0c5798ce123812bc642234a65dc086494` (CI `51269426854`), 63 Python and 4 Node checks passed. Isolated boundary **regression tests** verified both rollback and retention: one SQLite run reached no confirmation and exited 3, and a separate run confirmed and exercised undo. Both are preserved. **Real agent evidence** is separate: the [OC-022 to OC-024 session](CASE_STUDY.md) retained nothing.

## Verified controller path

For [OC-012 through OC-015](REPRODUCIBILITY.md#native-operator-session), the model-enabled local controller ran **outside** the disconnected target namespace. A private verifier-only `socat` forward carried bytes from loopback through a private Unix socket to the sole supervisor port. It did not terminate CONNECT or TLS. For each mode, the verifier changed only the local port in a read-only copy of the client descriptor. No model credentials entered the target. This forward was external test infrastructure, **not shipped software** or a relay model.

The operator selected `recover` for OC-012, `tune` for OC-013 and OC-014, then `recover` for OC-015, switching only between completed prompts. OpenClaw chose the calls. The same target persisted until disposal after verification. The following steps describe the shipped loopback exercise, not provisioning that external forward.

## Operator steps

1. **Prepare only the disposable verifier sandbox.** Use a private non-root Linux network namespace with just `lo` up, no external interface, no DNS, no agent credentials, no host accounts and no real data. The verifier must supply an isolated, read-only sandbox hosts file with the usual loopback entries and exactly one mapping for this test name:

   ```text
   192.0.2.24 device-lab.test
   ```

   **Never edit the real hosts file.** The documentation address is a resolution fixture, not a destination. `--upstream-proxy-connect-by-hostname` keeps the reserved hostname in CONNECT. The upstream is a fixed TLS terminator on `127.0.0.1`; it never dials that address or relays arbitrary traffic. Do not add an IP alias to the broker or disable TLS checks to handle a failure.

2. **Check dependencies.** Start in the read-only reviewed checkout with private writable scratch via the existing temporary directory settings, Linux procfs exposing the verifier's child socket FDs, SQLite locking and directory fsync. Use `/usr/bin/python3` 3.11, Node 24, OpenSSL, and read-only AsyncSSH 2.25.0 at `/opt/deps/ssh/lib/python3.11/site-packages`. The two read-only files in `/opt/deps/openshell` are checked on every launch:

   | File | Required SHA-256 |
   |---|---|
   | `openshell-supervisor` 0.1.13 | `833944b7c15cb54944f75fd3c5cc3cbbd8e50470cbd5ae4102ec635fb5c3f6d7` |
   | `sandbox-policy.rego` | `5b56c2c5108e6bf7d96f9e91ef2973a17e35c440643f074946e560647d4124ef` |

3. **Check local compatibility first.** In a clean test process with `INFERENCE_LAB_BOUNDARY` unset, run the following. These suites do **not** prove live policy enforcement.

   ```sh
   /usr/bin/python3 -B -m unittest discover -s tests -v
   node --test tests/plugin.test.mjs
   ```

4. **Run the real disconnected integration test** in the isolated environment above. It needs no Gateway, model, Docker, package downloads or privileged setup commands. The launcher provisions temporary synthetic fixtures, throwaway TLS and SSH keys, a separate SSH server process and the real pinned supervisor. The verifier drives the same six registered Node handlers one call at a time, not an alternate implementation.

   ```sh
   /usr/bin/python3 -I -B tools/boundary_lab.py --test
   ```

   - **0:** required route checks and report index retention/undo passed. **77:** missing/unsuitable prerequisite, not a pass. **3:** no confirmed report improvement; the original control must survive, but no installed-index undo was proven. **1** or any other nonzero result: failure or interruption. No exit code alone proves an inference gain. Preserve failed and inconclusive attempts.
   - Before arming each policy, allowed probes must reach the unarmed TLS origin (428), while a forbidden method must get **403 with zero origin HTTP requests**. No probe can dispatch SSH. Wrong host pin, wrong SSH command and a direct non-supervisor CONNECT are separate negative controls.
   - Recovery mode denies a valid baseline. Tuning mode permits the same body, measures a `cover` trial against the control on the target, and checks rollback. A passing trial permits testing **the same keep** under recovery (denied) and tuning (fresh confirmation). Each denied call must leave broker HTTP and forwarding counts, target SSH audit and target work files unchanged. A TLS handshake or upstream CONNECT alone is not HTTP dispatch.
   - Independently recount the synthetic CSV and verify the published report digest. After switching back to recovery, deny a fresh CPU baseline, allow undo, verify the original fingerprint, query plan and intact report. Failed routes are checked with valid decoy local grants, including a stopped proxy, bad descriptor and missing descriptor. Temporary volumes are removed on normal exit. Return sanitized probe/status lines, decisions, comparison samples, refusals and exit codes, not keys or private paths.
   - The added inference check discovers the target capabilities and requires a denied baseline with **zero** HTTP, SSH or file changes in recovery. The same baseline in tune must work. A syntactically valid wrong-run job must reach SSH once, fail on target and leave work files unchanged. If offered, the regression tests one challenger, rejects keep before trial and checks rollback. An eligible keep must be denied in recovery before a fresh tuning confirmation. Verify the reopened recipe, 128-digit job, duplicate refusal and recovery-only restore. A control-only run is reported separately. This branch is for `--test` only.

5. **Optional actual OpenClaw turn, separate from the regression.** In another clean disposable exercise run `/usr/bin/python3 -I -B tools/boundary_lab.py --serve`. It starts in `recover`. Only the operator may enter `counts`, `tune`, `recover` or `stop` on this launcher's stdin. Wait for `READY` after each switch; finish one request before switching. The target and grants persist through policy changes; the proxy, session and trust descriptor rotate.

   Use the isolated [native profile and reviewed bootstrap](NATIVE.md#3-native-discovery-and-fresh-turn) with the same six tools and an already available offline controller. **Do not run the local fixture setup or set local work/grant variables on this controller.** Set only `INFERENCE_LAB_BOUNDARY` for the plugin route to the absolute `route.json` path printed by the launcher. It must be visible to the plugin at the same private path. Never expose the launcher stdin, scratch, shell or filesystem to the model. No controller connectivity is required for step 4.

   Check status and a denied tuning request in `recover`; inspect `counts`. Authorize `tune` on the operator console, then use the [OC-007 report goal](PROMPTS.md). Let OpenClaw choose from measured offers. After a confirmed keep, switch to `recover`, then use OC-008 and inspect the final status. If nothing passed, record that result. Preserve the operator's actual prompts and retries separately. `stop` ends this disposable target. To use the original local workflow, start a **separate** local profile without `INFERENCE_LAB_BOUNDARY` as in [NATIVE.md](NATIVE.md).

6. **Native inference alternative for step 5.** `--serve` runs the same operator fixture generator, including the fixed inference grant. It never calls the regression or selects profiles. Use the [native inference review](NATIVE.md#native-inference-review) with real operator goals and only the six tools. In `recover`, verify status and a denied baseline. Check `counts` before switching. In `tune`, let the agent decide whether to trial, keep or stop and run the separate job if authorized. Switch back to `recover` between turns for undo and status. For inference the client verifies target, nonce and session internally, then returns only `boundary.mode` and `boundary.bound=true`. A proxy denial returns HTTP 403 without that receipt. Never retry via local grants.

   Before `stop`, after native status has resolved any pending work, the operator can inspect the private study **inside the target sandbox** from a second console at the checkout. Set `ROUTE` to the launcher's original descriptor path, not a controller copy. Keep the output private and outside the temporary harness directory. No study path is an agent argument.

   ```sh
   STUDY="${ROUTE:?use the original descriptor}"
   /usr/bin/python3 -B -m inference_lab.inference --lab "${STUDY%/*}/target/work/inference" inspect \
     >"${PRIVATE_REPORT:?choose a fresh private output}"
   /usr/bin/python3 -B -m inference_lab.inference replay <"$PRIVATE_REPORT"
   ```

   The harness does not provision a model, GPU backend, remote production host or privileged actuator. A live supervisor/SSH exercise and a real OpenClaw decision turn are separate checks.

## Scope and trust

- Guarded path: registered handler → fixed isolated Python client → loopback OpenShell network proxy → TLS broker → pinned AsyncSSH forced command `device-lab-v1` → shared target bridge and lane grants. A present but unusable descriptor fails closed. No redirects or local retry. Only the proxy's temporary CA is trusted by the client; the proxy additionally trusts the temporary origin CA. The target host pin travels over a private startup pipe, not SSH first use. No system SSH daemon, user passwords, external listeners or generic command runner.
- [Policy generator](inference_lab/boundary.py): `recover` allows POST `/v1/status` and `/v1/restore`; `tune` adds PUT for `/v1/baseline`, `/v1/trial`, `/v1/keep`, `/v1/job`. Recovery can reconcile unfinished work and undo changes; it is not a read-only mode. The broker checks the supervisor process's TCP socket, session, nonce and exact method/path/body agreement. Its secondary rejection is **not** accepted as a proxy denial. Target grant or correctness refusals are downstream and distinct from proxy denials.
- This tests one enforced route, **not** a managed OpenShell cluster, machine-wide egress filter, separate physical host or protection from the operator. In the shipped loopback test, the tool harness, proxy, broker and target share a disposable kernel and UID. The separate native controller topology is described above. The operator, reviewed source, procfs and mounts are trusted. Arbitrary same-UID code could tamper with files, access process material, call the local bridge or bypass the tool interface. The six-tool allowlist, isolated namespace and absence of agent filesystem/shell access are essential. Do not provide both production access modes. Changing policy does not cancel an already admitted operation. On uncertain transport failure, use guarded status on the same live target before any retry. No automatic remote lease, SSH deployment or broader system tuning is claimed.
