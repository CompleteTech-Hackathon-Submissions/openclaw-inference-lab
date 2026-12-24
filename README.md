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

In a [recorded live session](studies/live/README.md), OpenClaw tried a faster inference kernel. It won 16 of 16 pairs, but the timing stability check failed, so the change was rolled back. The agent accepted that and ran the job on the original kernel. In a separate study a different kernel took 45% less time, passed a fresh confirmation and got the job. Then the lab put the original back and verified it.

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

The agent never grades its own homework.

## What it does

<img src="docs/images/story/steps.jpg" alt="Five steps: measure the current setting, try one change and undo it, confirm with fresh measurements, use it on a separate job, restore the original and verify" width="100%">

You give OpenClaw a plain goal, such as "make this at least 15% faster". It is for anyone who wants an agent to tune a machine but does not want to find out later that the win was noise, or that it can't be undone.

1. **Measure** the current setting.
2. **Try** one change, then always roll it back.
3. **Confirm** a promising change with fresh measurements before keeping it.
4. **Use** the confirmed setting on a separate job and check every answer.
5. **Restore** the original and verify it.

## Try it in one command

No model, account, network or package install. You need Linux, a non-root user and Python 3.11+ with SQLite 3.33+.

```sh
python3 -B tools/try_local.py
```

One real run on a busy workstation:

```text
baseline dense   1.803 ms per batch · ready
trial    packed   82.06% median paired reduction · 16/16 pairs clear 15% · rolled_back · failed: stable
trial    pooled   52.68% median paired reduction · 16/16 pairs clear 15% · rolled_back · all gates passed
keep     pooled   47.23% median paired reduction · 16/16 pairs clear 15% · rolled_back · failed: stable
job      dense   128/128 digits correct
restore  dense   original setting verified
```

Your numbers and verdicts will differ. Another run on the same machine kept `packed`. This tour follows a fixed script, so it shows the measuring and the gates, not the agent. To let OpenClaw choose, use the [native workflow](#try-the-native-workflow).

Prefer to look first? Open [index.html](index.html) from a checkout for the interactive results.

## Where OpenClaw fits

OpenClaw makes the decisions. It gets a [skill](skills/inference-lab/SKILL.md) and six tools: `inference_lab_status`, `_baseline`, `_trial`, `_keep`, `_restore` and `_job`. It reads the evidence, picks which change to test, decides whether a confirmation is worth asking for, and stops when the evidence is weak. It has no shell in this workflow.

It cannot approve its own result. The target measures the work and applies the gates.

## Where OpenShell fits

<table>
<tr>
<td width="50%"><img src="docs/images/story/blocked.jpg" alt="The gate is shut and stamped 403. OpenShell blocked the request, and the lab worker never noticed it" width="100%"></td>
<td width="50%"><img src="docs/images/story/allowed.jpg" alt="The gate is open. OpenShell allowed the request" width="100%"></td>
</tr>
</table>

In the guarded setup, every tool request goes through an NVIDIA OpenShell network policy, then a TLS broker and a pinned SSH command.

| Policy mode | Allowed | Blocked |
|---|---|---|
| `recover` | status, restore | baseline, trial, keep, job |
| `tune` | all six actions | anything else |

In [OC-022](PROMPTS.md#oc-022--operator--native-controller--recover--baseline-denied) OpenClaw asked for a baseline in `recover` mode. OpenShell answered HTTP 403, the request never reached SSH, and OpenClaw stopped.

This enforces **one route**. It uses the OpenShell supervisor directly. It is not OpenClaw's managed OpenShell sandbox backend or a machine-wide firewall. [Design and trust limits](BOUNDARY.md).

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

The agent's inference job is small and synthetic: a tiny classifier that reads digits from generated meter images. Those rows are kernel timings for that job. The last row is a separate, scripted study of a **real language model**. None of them are claims about whole machines or agent speed.

| Study | Change | Median paired reduction | Verdict |
|---|---|---:|---|
| [Live agent session](studies/live/README.md) | `packed` | 83.34% | **Rejected**, unstable |
| [Disposable CPU target 1](reports/field-report.md) | `packed` | 82.15% | **Rejected**, unstable |
| [Disposable CPU target 2](studies/pooled/field-report.md) | `pooled` | 44.69% | **Confirmed**, used, restored |
| [Physical laptop CPU](studies/physical/field-report.md) | `packed` | 84.44% | **Confirmed**, used, restored |
| [Physical laptop GPU](studies/physical/lab.html) | `packed` | −0.64% | **Rejected**, no gain |
| [Qwen2.5 7B on a laptop GPU](studies/llm/README.md), scripted | `ngram-mod` | 21.56% | **Confirmed**, same output |

Each study has its own control, so the rows can't be compared or added up. The same idea was rejected on one target and confirmed on another, which is why the lab measures each time.

[![Inference results chart: paired reductions, rank intervals, goal and retention outcome](reports/results.svg)](reports/field-report.md)

**Read more:** [case study](CASE_STUDY.md) · [physical laptop report](studies/physical/lab.html) · [matched pairs](reports/matched-pairs.csv) · [all requests, starting with OC-001](PROMPTS.md#oc-001--operator--builder--initial-request)

> [!NOTE]
> **Former name.** This project was called OpenClaw Device Lab when the recorded sessions ran. Quoted requests and [archived skills](docs/skills/) keep that name. So do protocol and report identifiers such as `device-lab-v1`, so existing evidence still replays.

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
3. Give OpenClaw a plain goal and let it choose the calls.
4. [Check the output and evidence independently](NATIVE.md#4-independent-output-and-evidence-checks).

A noisy or no-win result is a valid outcome. For the guarded route, follow [step 5 of the boundary guide](BOUNDARY.md#operator-steps).

### Compare two kernels in your browser

Open the [meter inference lab](accelerator/index.html) locally and press **Start comparison** to measure two WebGL2 shaders. The [guide](accelerator/README.md) covers the JSON review rules. It is separate from the OpenClaw tools. WebGL2 can run in software, so this is not evidence about a physical GPU.

## A guarded session, step by step

The same tools also tune gzip compression and a SQLite report. In this session OpenClaw got one goal, [OC-014](PROMPTS.md#oc-014--operator--native-controller--tune--compression):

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

![Decision path: OpenShell refuses a report baseline in recover mode. In tune mode a three-worker trial rolls back, then a fresh comparison keeps three workers. Restore returns to the original one worker.](docs/images/story/decision-path.jpg)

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

## More detail

**Evidence:** [signed commit `274b886`](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/commit/274b886111c175fe65b8785903a11b4a63c6c1d6) · [disconnected CI run](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/actions/runs/51253978641) · [model-free boundary checks](REPRODUCIBILITY.md#accepted-boundary) · [native turns](REPRODUCIBILITY.md#native-operator-session). These are separate evidence. The opt-in OpenShell and pinned SSH route was independently accepted on that release. Local operation remains the default.

- **SQLite report lane:** [operator guide and verifier rules](REPORT.md) for the first milestone.
- **Workbench:** the [offline generator](WORKBENCH.md) turns a private inspection report into an [interactive page](reports/index.html), a field report and matched pairs.
- **CPU inference:** [Local CLI and replay](INFERENCE.md) independently checked at `7e73bbf` (54 Python and 3 Node checks). The [six-tool inference lane](NATIVE.md#native-inference-review) and its guarded route have later [operator-reported checks and one agent session](CASE_STUDY.md), which retained no change.
- **What the timings cover:** synthetic workloads measured on the target. They say nothing about whole-device speed or end-to-end agent performance.
- **What the boundary covers:** in the disposable studies, one enforced route to one disposable target. It is not a managed OpenShell cluster, a machine-wide egress filter, a separate physical host or production isolation. Read the [scope and trust limits](BOUNDARY.md#scope-and-trust).
- **How the native session was wired:** the model-enabled controller ran outside the target's disconnected namespace, through [verifier-only test forwarding](BOUNDARY.md#verified-controller-path) that is not shipped software.
- **Recovery mode** allows status and restore. It can change state by undoing or reconciling work, so it is not read-only.
- **Records:** [reproducibility evidence](REPRODUCIBILITY.md), [native protocol](NATIVE.md), [boundary design](BOUNDARY.md), [plan](PLAN.md) and [numbered prompts](PROMPTS.md).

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
