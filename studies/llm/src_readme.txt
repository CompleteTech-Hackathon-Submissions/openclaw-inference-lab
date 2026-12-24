<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="openclaw-inference-lab by CompleteTech LLC" width="100%">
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

## What it does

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

OpenClaw makes the decisions. It gets a [skill](skills/inference-lab/SKILL.md) and six tools: `inference_lab_status`, `_baseline`, `_trial`, `_keep`, `_restore` and `_job`. It reads the evidence, picks which change to test, decides whether a confirmation is worth asking for, and stops when the evidence is weak. It has no shell in this work