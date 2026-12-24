<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="OpenClaw Inference Lab: My AI agent found an 83% speedup. The lab said no. A stern lobster in a lab coat stamps a sheet while a small orange lobster cheers." width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**CompleteTech-Hackathon-Submissions** · [All repositories](https://github.com/CompleteTech-Hackathon-Submissions) · [Docs](docs/) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
<!-- showcase:nav:end -->

<div align="center">

# OpenClaw Inference Lab

<!-- showcase:badges:start -->
![Language Python](https://img.shields.io/badge/language-Python-1E3A8A)
![Type Plugin](https://img.shields.io/badge/type-Plugin-005ADD)
<!-- showcase:badges:end -->

<!-- showcase:tagline:start -->
<!-- showcase:tagline:generated sha256=97b1059728649035f8f582c100ac1fbb3f79ac189f66b6f38b003224a825cbc9 -->
**Run guarded CPU inference tuning with OpenClaw and OpenShell, keeping only verified gains and restoring the original.**
<!-- showcase:tagline:end -->

</div>

---

**The agent found an 83% speedup. The lab threw it out.**

In a [recorded live session](studies/live/README.md), OpenClaw's faster kernel won 16 of 16 pairs but failed the stability check. The lab rolled it back, and the agent ran the job on the original.

OpenClaw Inference Lab lets an AI agent tune real work without having to trust the agent's word for it.

## Meet the cast

<table>
<tr>
<td width="33%"><img src="docs/images/story/cast-openclaw.jpg" alt="OpenClaw, a small orange lobster in a blue scarf, holding up a gold star" width="100%"></td>
<td width="33%"><img src="docs/images/story/cast-openshell.jpg" alt="NVIDIA OpenShell, a blue shell-shaped gate" width="100%"></td>
<td width="33%"><img src="docs/images/story/cast-lab-worker.jpg" alt="The lab worker, a tall red lobster in a lab coat, checking a stopwatch" width="100%"></td>
</tr>
<tr>
<td valign="top"><b>Has the ideas.</b> The agent reads the evidence and picks what to try next.</td>
<td valign="top"><b>Guards the door.</b> The policy decides which requests get through.</td>
<td valign="top"><b>Holds the stopwatch.</b> The target measures the work and decides what counts.</td>
</tr>
</table>

## What it does

<img src="docs/images/story/steps.jpg" alt="Five steps: measure the current setting, try one change and undo it, confirm with fresh measurements, use it on a separate job, restore the original and verify" width="100%">

Give OpenClaw a plain goal, such as "make this at least 15% faster". Every trial is undone, every win is measured again, and the original can always come back.

## Try it in one command

No model, account, network or package install. You need Linux, a non-root user and Python 3.11+ with SQLite 3.33+.

```sh
python3 -B tools/try_local.py
```

```text
baseline dense   1.803 ms per batch · ready
trial    packed   82.06% median paired reduction · 16/16 pairs clear 15% · rolled_back · failed: stable
trial    pooled   52.68% median paired reduction · 16/16 pairs clear 15% · rolled_back · all gates passed
keep     pooled   47.23% median paired reduction · 16/16 pairs clear 15% · rolled_back · failed: stable
job      dense   128/128 digits correct
restore  dense   original setting verified
```

That is one real run on a busy workstation. Yours will differ. It follows a fixed script, so it shows the gates, not the agent. To let OpenClaw choose, use the [native workflow](#try-the-native-workflow), or open [index.html](index.html) from a checkout to browse the results.

## Where OpenClaw fits

OpenClaw makes the decisions, using a [skill](skills/inference-lab/SKILL.md) and six tools: `inference_lab_status`, `_baseline`, `_trial`, `_keep`, `_restore` and `_job`. It has no shell in this workflow, and it cannot approve its own result.

## Where OpenShell fits

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/policy-403.jpg">
  <img src="docs/images/story/motion/policy-403.webp" alt="Animation: in recover mode a status call passes OpenShell and reaches SSH. The report baseline gets HTTP 403, OpenClaw stops and no report state is created." width="100%">
</picture>

Every guarded request passes an NVIDIA OpenShell network policy, then a TLS broker and a pinned SSH command. Here ([OC-012](PROMPTS.md#oc-012--operator--native-controller--recover--baseline-denied)) a valid request was refused because of the policy mode. The same happened in the inference lane ([OC-022](PROMPTS.md#oc-022--operator--native-controller--recover--baseline-denied)).

| Policy mode | Allowed | Blocked |
|---|---|---|
| `recover` | status, restore | baseline, trial, keep, job |
| `tune` | all six actions | anything else |

This enforces **one route**, using the OpenShell supervisor directly. It is not OpenClaw's managed OpenShell sandbox backend or a machine-wide firewall. [Design and trust limits](BOUNDARY.md).

## Results

<table>
<tr>
<td width="50%"><img src="docs/images/story/rejected.jpg" alt="83 percent, rejected. It won 16 of 16 pairs but the timing was not stable" width="100%"></td>
<td width="50%"><img src="docs/images/story/confirmed.jpg" alt="84.44 percent, confirmed. Measured again, used and restored" width="100%"></td>
</tr>
<tr>
<td valign="top">The <a href="studies/live/README.md">live agent session</a>. A big win with shaky timing gets thrown out.</td>
<td valign="top">A separate <a href="studies/physical/field-report.md">laptop CPU study</a>. This one held up when measured again.</td>
</tr>
</table>

<img src="docs/images/story/results-board.jpg" alt="Six studies. Rejected: live agent session 83.34%, CPU target 1 82.15%, laptop GPU -0.64%. Confirmed: CPU target 2 44.69%, laptop CPU 84.44%, Qwen2.5 7B 21.56%. The table below has the same numbers." width="100%">

The first five are timings of a small synthetic job: a tiny classifier reading digits from generated meter images. The last is a separate, scripted study of a **real language model**. Each has its own control, so don't compare or add them. None are claims about whole machines or agent speed.

<details>
<summary>Exact numbers, reports and chart</summary>

| Study | Change | Median paired reduction | Verdict |
|---|---|---:|---|
| [Live agent session](studies/live/README.md) | `packed` | 83.34% | **Rejected**, unstable |
| [Disposable CPU target 1](reports/field-report.md) | `packed` | 82.15% | **Rejected**, unstable |
| [Disposable CPU target 2](studies/pooled/field-report.md) | `pooled` | 44.69% | **Confirmed**, used, restored |
| [Physical laptop CPU](studies/physical/field-report.md) | `packed` | 84.44% | **Confirmed**, used, restored |
| [Physical laptop GPU](studies/physical/lab.html) | `packed` | −0.64% | **Rejected**, no gain |
| [Qwen2.5 7B on a laptop GPU](studies/llm/README.md), scripted | `ngram-mod` | 21.56% | **Confirmed**, same output |

[![Inference results chart: paired reductions, rank intervals, goal and retention outcome](reports/results.svg)](reports/field-report.md)

</details>

**Read more:** [case study](CASE_STUDY.md) · [physical laptop report](studies/physical/lab.html) · [matched pairs](reports/matched-pairs.csv) · [all requests, starting with OC-001](PROMPTS.md#oc-001--operator--builder--initial-request)

## A guarded session, step by step

The same tools also tune gzip compression and a SQLite report. OpenClaw got one goal, [OC-014](PROMPTS.md#oc-014--operator--native-controller--tune--compression):

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/worker-steps.jpg">
  <img src="docs/images/story/motion/worker-steps.webp" alt="Animation of two confirmations. One to two workers: 18.34 ms against 9.57 ms. Two to three workers: 9.28 ms against 7.12 ms. Each won 12 of 12 pairs and was kept." width="100%">
</picture>

This ran on one disposable Linux target with synthetic inputs. The separate authorized job was then compressed and verified.

<details>
<summary>The same numbers as a table</summary>

| Confirmation | Control median | Candidate median | Paired wins |
|---|---:|---:|---:|
| 1 → 2 workers | 18.34 ms | 9.57 ms | 12/12 |
| 2 → 3 workers | 9.28 ms | 7.12 ms | 12/12 |

Two separate comparisons, not one combined gain. [Exact values and trial results](REPRODUCIBILITY.md#native-operator-session).

</details>

### Who decided what

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/who-decided.jpg">
  <img src="docs/images/story/motion/who-decided.webp" alt="Animation: the operator sets the goal, grants and policy mode, OpenClaw chooses every call, NVIDIA OpenShell enforces which requests may use the route, and the SSH target checks grants, measures and decides." width="100%">
</picture>

<details>
<summary>Roles, decision path and sequence diagram</summary>

| Who | Decided or enforced |
|---|---|
| Operator | Set the goal and grants, and switched policy mode between completed prompts |
| OpenClaw (OpenAI GPT-6.3 Astra Max) | Chose every call from six lab tools |
| OpenShell | Enforced which requests could use the route |
| SSH target | Checked grants, measured work and decided whether a change qualified |

![Decision path: OpenShell refuses a report baseline in recover mode. In tune mode a three-worker trial rolls back, then a fresh comparison keeps three workers. Restore returns to the original one worker.](docs/images/story/decision-path.jpg)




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

### A faster index, rejected

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/index-rejected.jpg">
  <img src="docs/images/story/motion/index-rejected.webp" alt="Animation: the index trial takes 0.078 ms against 1.54 ms and wins 12 of 12 pairs, but fails the stability gate and is stamped rejected." width="100%">
</picture>

The index build is included in its time (OC-013). The report's counts and digest were checked independently against the CSV.

### How we know the original came back

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/restore-check.jpg">
  <img src="docs/images/story/motion/restore-check.webp" alt="Animation: status, restore, status. Three workers return to one, then the original, active and verified fingerprints match." width="100%">
</picture>

All three fingerprints matched after the restore (OC-015), and the report state was original too.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/call-tally.jpg">
  <img src="docs/images/story/motion/call-tally.webp" alt="Animation counting the calls in OC-012 to OC-015: 20 calls, one denied, and 19 receipts matching 19 SSH executions." width="100%">
</picture>

Every allowed call left a receipt bound to one SSH execution on the one target.

## Install

There are no packages to install. Use a reviewed checkout in a disposable environment.

<details>
<summary>Requirements for each workflow</summary>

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

</details>

## Quick Start

### Run the tests without a model

```sh
/usr/bin/python3 -B -m unittest discover -s tests -v
node --test tests/plugin.test.mjs
```

These check local behavior, not live policy enforcement or a speedup. The boundary test needs the [isolated setup](BOUNDARY.md#operator-steps) first, and only exit code 0 is a pass:

```sh
/usr/bin/python3 -I -B tools/boundary_lab.py --test
```

### Try the native workflow

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/native-workflow.jpg">
  <img src="docs/images/story/motion/native-workflow.webp" alt="Animation of the four steps: create a disposable exercise, load the plugin with its six tools, give OpenClaw a plain goal, then check the evidence yourself." width="100%">
</picture>

Guides: [1. create the exercise](NATIVE.md#2-operator-only-create-one-disposable-exercise) · [2. load the plugin](NATIVE.md#3-native-discovery-and-fresh-turn) · [4. check the evidence](NATIVE.md#4-independent-output-and-evidence-checks) · [add OpenShell and SSH](BOUNDARY.md#operator-steps)

A noisy or no-win result is a valid outcome.

### Compare two kernels in your browser

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/story/motion/browser-kernels.jpg">
  <img src="docs/images/story/motion/browser-kernels.webp" alt="Animation of the browser page. After Start comparison, dense kernel A reads 35 cells one by one while pooled kernel B reads seven rows of five. B is used only if it passes both phases, otherwise A." width="100%">
</picture>

Open the [meter inference lab](accelerator/index.html) locally and press **Start comparison**. It is separate from the OpenClaw tools, and WebGL2 can run in software, so it is not evidence about a physical GPU. [Guide](accelerator/README.md).

## More detail

- **Guides:** [SQLite report](REPORT.md) · [workbench](WORKBENCH.md) and its [interactive page](reports/index.html) · [CPU inference](INFERENCE.md) · [native inference lane](NATIVE.md#native-inference-review)
- **Records:** [reproducibility](REPRODUCIBILITY.md) · [native protocol](NATIVE.md) · [boundary design](BOUNDARY.md) · [plan](PLAN.md) · [numbered prompts](PROMPTS.md)
- **Evidence:** [signed commit `274b886`](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/commit/274b886111c175fe65b8785903a11b4a63c6c1d6) · [disconnected CI run](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/actions/runs/51253978641) · [model-free boundary checks](REPRODUCIBILITY.md#accepted-boundary) · [native turns](REPRODUCIBILITY.md#native-operator-session)

<details>
<summary>Scope and limits</summary>

- **Timings** cover synthetic workloads on the target, not whole-device speed or end-to-end agent performance.
- **The boundary** is one enforced route to one disposable target. It is not a managed OpenShell cluster, a machine-wide egress filter, a separate physical host or production isolation. [Scope and trust limits](BOUNDARY.md#scope-and-trust).
- **The native session** ran its model-enabled controller outside the target's disconnected namespace, through [verifier-only test forwarding](BOUNDARY.md#verified-controller-path) that is not shipped software.
- **CPU inference:** the local CLI and replay were independently checked at `7e73bbf`. The six-tool lane and its guarded route have [operator-reported checks and one agent session](CASE_STUDY.md), which retained no change.
- **Recovery mode** is not read-only. Restore can change state by undoing or reconciling work.
- **Former name:** this was OpenClaw Device Lab when the sessions ran. Quoted requests, [archived skills](docs/skills/) and identifiers such as `device-lab-v1` keep that name so the evidence still replays.

</details>

<img src="docs/images/story/finale.jpg" alt="OpenClaw Inference Lab. Keep only what you can prove." width="100%">

## License

[MIT](LICENSE). Copyright (c) 2026 CompleteTech LLC. OpenClaw, NVIDIA OpenShell, AsyncSSH and the other tools it works with are separate projects under their own licenses. The OpenClaw and NVIDIA OpenShell logos belong to their owners, and their use here implies no endorsement. The characters and scenes are illustrations made with OpenAI image generation. The numbers on them come from the linked studies.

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
