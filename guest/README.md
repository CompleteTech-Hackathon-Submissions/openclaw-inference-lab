# OC-033 · disposable Linux guests

Optional backend. No keep action. The operator runs the [controller](../inference_lab/guest.py) in an isolated, offline, non-root, single-threaded Linux process. Never run [init.c](init.c)'s binary on the controller, even as a test. The only intended execution is as PID 1 inside the VM.

**Guarded `guest_compare` instead of the standalone exercise:** follow [systems setup](../SYSTEMS.md). Use a new private `INFERENCE_LAB_WORK/systems/guest` (0700) as `LAB` instead of `mktemp -d`. Prepare and verify one control `baseline` only. Stop there. The guarded trial consumes the candidate and fresh inverse. Systems status only reads evidence; unlike the CLI status below, it never probes QEMU or reconciles. Leave any recovery to the operator.

## Offline checks

From the reviewed checkout, with Python 3.11+:

```sh
/usr/bin/python3 -B -m unittest tests.test_guest -v
/usr/bin/python3 -B -m unittest discover -s tests -v
```

The new tests use synthetic bytes, real private journal files, pipes and a forked test controller that exits mid-intent. No KVM, QEMU, compiler or kernel images needed. The rest of discovery has the [existing prerequisites](../README.md#install). Passing is not boot evidence.

## Operator only · prepare once

Use an isolated x86_64 Linux account with trusted system QEMU 7.2, firmware, `/dev/kvm` access (API 12), procfs, sealed memfds, static glibc and gcc. No root, downloads, mounts, credentials or network. Use a trusted local filesystem with directory flock, atomic rename and fsync. Keep **all** files and output outside Git. Use an existing private temporary directory outside the source tree. Stop on any error.

**NixOS / Bubblewrap exception:** the same CLI also accepts exactly QEMU 11.1.2 at `/usr/bin/qemu-system-x86_64` with the compiled-in SHA-256 pin, regular non-symlink mode 0555, executable on a read-only mount and owned by UID 0 or unmapped-root UID 65534. Probe and boots use the verified descriptor. No path or policy override; the 7.2 route still requires root ownership.

From the checkout, set `CONTROL` and `CANDIDATE` to absolute paths for the two approved local bzImage inputs and `CONTROL_SHA256` and `CANDIDATE_SHA256` to their **independently approved** lowercase hex hashes, not values learned from the staged copies. Inspect the C source before building. Use a new private directory per authorization, not to reset a failed run.

```sh
SRC=$PWD
CTL=$SRC/inference_lab/guest.py
LAB=$(mktemp -d)
cd "${LAB:?}" || exit 1
mkdir -m 700 grant state
install -m 400 "${CONTROL:?}" grant/control
install -m 400 "${CANDIDATE:?}" grant/candidate
printf '%s  grant/control\n%s  grant/candidate\n' "${CONTROL_SHA256:?}" "${CANDIDATE_SHA256:?}" | sha256sum -c -
```

Build and pin the reviewed init with a fixed toolchain. A repeat build with the same toolchain should match. The command produces **only** a guest artifact; do not use `ldd` or execute it.

```sh
LC_ALL=C SOURCE_DATE_EPOCH=1 /usr/bin/gcc -std=c11 -Os -Wall -Wextra -Werror -static -no-pie -fno-ident -s -Wl,--build-id=none "$SRC/guest/init.c" -o grant/init
chmod 400 grant/init
INIT_SHA256=$(sha256sum grant/init | cut -d ' ' -f 1)
cat > grant/pins.json <<EOF
{"control":{"release":"6.12.118+deb12-amd64","sha256":"${CONTROL_SHA256:?}"},"candidate":{"release":"6.12.117+deb12-amd64","sha256":"${CANDIDATE_SHA256:?}"},"init_sha256":"${INIT_SHA256:?}"}
EOF
chmod 400 grant/pins.json
chmod 500 grant
/usr/bin/python3 -I -B "$CTL" prepare
/usr/bin/python3 -I -B "$CTL" status
```

Other approved pairs use the same slots with their exact distinct releases and hashes. Require x86-64 bzImage headers, initramfs, built-in serial console, proc/sysctl, pipes and the expected initial swappiness of 60. Files must be owned regular single-link copies, kernels ≤64 MiB each and init ≤4 MiB. The controller checks the pins, header releases, static ELF shape and capabilities. `prepare` requires empty `state`; it binds the grant and creates `state/boots.json`. Never edit, replace, rewind or delete this journal to regain access. Preserve the private lab for review if anything is uncertain.

## Real exercise · inspect each JSON response before proceeding

Remain in the same private `$LAB`. Each line is a separate invocation. **Stop** on a nonzero exit or unexpected evidence; use the recovery instructions below. Keep stdout private.

```sh
/usr/bin/python3 -I -B "$CTL" baseline
/usr/bin/python3 -I -B "$CTL" trial
/usr/bin/python3 -I -B "$CTL" drill
/usr/bin/python3 -I -B "$CTL" recover
/usr/bin/python3 -I -B "$CTL" status
```

| Action | Required observation on the intended path |
|---|---|
| `baseline` | `baseline_verified`, control verified |
| `trial` | `trial_verified`, candidate verified **and** a new verified `inverse` on control |
| `drill` | `watchdog_recovered`, candidate `timeout` with `stall_verified:true`, then verified control. The bound stall line is not a result witness. An arbitrary hang is not a passing drill. |
| `recover` | `recovered`, another full verified control boot, not a flag reset |
| `status` | `ready`, `recovery_required:false`, six chronological boots on this exact path, four slots left |

Every boot debits one of ten slots before launch, even if rejected or interrupted. At most two baselines, two trials and one drill. Candidates require a verified baseline and three slots available (candidate, inverse, spare). Recovery, including automatic reconciliation, consumes slots too. `status` otherwise probes capabilities and reads history without booting. Each call probes QEMU version (3 s), then uses at most two VMs (30 s each, plus up to 2 s each for kill/reap and local I/O). Serial plus stderr ≤64 KiB per child. Each boot is a new diskless, KVM-only, 1-vCPU, 384 MiB PC with no guest host shares, NIC, monitor or listeners. Only sealed in-memory kernel and newc initramfs images are supplied. The environment is cleared except for locale.

**Interruption:** the child arms Linux parent-death SIGKILL and checks the parent again before exec. The controller holds the state-directory lock and passes it to the child. A busy response means wait for exit, not bypass the lock. On `reap_uncertain`, stop the controller and have the harness confirm the VM is gone before reopening. On restart run `status` first. A pending intent or a completed candidate without an inverse forces **only** a fresh control `reconcile` on the next valid call, even `status`. Check `reconciled` and the verified original; the interrupted action was not resumed. To independently test, in a separate authorized exercise stop just the test controller during the drill after the pending debit. Confirm no surviving VM, then check `interrupted` and the fresh control on reopen.

**Failure:** `rejected_recovered` is a failed candidate with verified inverse. `recovery_failed` or `recovery_required` blocks further experiments. Only explicit `recover` can retry a completed failed control check; it does not need the candidate image. If no budget, trusted inputs, working isolation or reliable journal remain, stop and preserve the evidence. Never infer success from a timeout, process exit, or mere absence of a VM.

## What to verify

- Every intent has a different SHA-256 commitment to a fresh 128-bit challenge. The init gets the challenge in RAM, not from a shell. Only one complete serial frame matching that challenge and `uname` release, with clean VM exit, can verify. The controller checks the SHA-256 of the actual boot bytes against the pinned slot. Compare `observed_release` to that slot. No raw serial, boot ID or command output is persisted.
- Look for guest-only `vm.swappiness` **60 → 10 → 60**, read back at all three points. No swap or tuning benefit is assumed. After restoration, one discarded warmup and seven measured 4 MiB transfers each perform 1,024 sequential 4 KiB pipe write/read pairs. `pipe.samples` is elapsed `CLOCK_MONOTONIC_RAW` time in ns per full transfer. Setup, verification and boot are excluded. All bytes must match on every pass. Recompute the final CRC-32 with `zlib.crc32`: byte `j` is `(17*j + 31*(j//4096) + j//1048576) % 256`. CRC is a correctness check, not authentication.
- The standalone controller accepts `GuestLab(private_root).act(action)` in a dedicated process. The systems adapter binds the verified baseline under the guest lock and calls only `act('trial')`. No guest CLI, paths, grant, state or launch parameters for the agent. Refusals and I/O exceptions are stops.

This is local evidence under trusted source, kernel, init, QEMU, firmware and private storage, not attestation or protection against a malicious same-user writer. The journal checksum detects accidents, not a hostile rewrite. The external harness owns isolation. The inverse proves a fresh original **guest** ran the checks, not that a physical machine was restored. No host setting is changed. These samples do not establish a speed win; further independent, balanced boots would be needed for comparison.
