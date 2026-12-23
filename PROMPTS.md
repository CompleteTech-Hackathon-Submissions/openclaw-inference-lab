# Submission appendix · numbered prompts

Public-safe task content only. Exclude transport/runtime envelopes, private instructions, hidden reasoning, identities, secrets, machine paths, device data and raw tool output. Number each new user or authored agent prompt in order, including retries, corrections and failed attempts; never overwrite an earlier entry to hide a failure. Mark redactions in place. Link versioned local prompt files rather than repeating them. Record verification failures as outcomes, not imaginary prompts.

## OC-013 · operator → builder · initial request

> You are the lead builder inside OpenClaw. Create OpenClaw Device Lab for CompleteTech LLC as a clean, original project. I want an operator to give OpenClaw a performance goal for a laptop, desktop or server and have it actually improve useful work on that computer. A specification report or a hard-coded demonstration will not meet this goal. Decide which problems to solve first, create and keep your own task plan with progress_card, and choose the implementation yourself. Record your plan, milestone criteria and what you need from the independent verifier in the workspace.
>
> The finished workflow must establish a repeatable baseline, use evidence to select bounded experiments, measure real work and correctness on the target, keep only verified improvements, and prove restoration on failure, interruption or an inconclusive comparison. It should be possible to run a real local optimization in a private non-root Linux sandbox now. Retain a path for broader hardware and separately activated system tuning. Unmeasured hardware stays unknown. OpenClaw must meaningfully own the optimization decisions, state and tools. The design must accommodate an isolated SSH target, meaningful NVIDIA OpenShell enforcement, and a judge-reproducible sandbox for Workshop Wonders and North Pole Security. Keep all prompts numbered for a safe submission appendix, including retries and failures. We will handle presentation separately in OpenClaw.
>
> Only use your available native workspace tools. This is an empty project and you own the files you create. Do not contact real devices or outside services, modify the host, use credentials, publish, or activate a campaign. The operator will verify your work independently with real commands outside your workspace and commit reviewed changes. No invented execution or measurements.
>
> For this turn, create your plan and implement your first testable milestone, with runnable tests. Stop at the first review point. Tell me what files you changed, how to check them, any assumptions or limitations, and what you would do next if the checks pass.

Outcome: local report only, independently accepted per OC-014. This was the sole operator prompt in the original session.

### Authored procedure · revision 1 (historical label P002)

[Archived skill revision 1](docs/skills/P002.md). An authored instruction file, not an operator prompt. Discovery was confirmed by the independent reviewer.

### Internal event · historical label P003, not an operator prompt

OpenClaw automatically resumed after a 120-second idle timeout. Completed workspace writes were preserved; authoring continued at the transaction layer. No human retry occurred. Internal recovery instructions are omitted.

## OC-014 · operator → builder · second milestone

> OC-014. Independent review of your first milestone passed for a local report only. Python 3.11.2, SQLite 3.40.1, 18 tests passed, zero skipped. A separate 45,427-row workload survived process death, reopened a confirmed index and restored the original fingerprint. Other runs rejected noise. Your skill was discovered by OpenClaw. GitHub verified the first signed code commit. I held the appendix for a correction. The native session received exactly one operator prompt, OC-013. P003 was OpenClaw's automatic recovery from a 120s idle timeout, not a human request. Attribute it correctly and summarize that internal event without quoting runtime instructions. Keep exact numbered operator prompts including this one, plus links to authored skill revisions.
>
> Proceed to your second milestone. Make it possible for a fresh real OpenClaw turn to take a plain performance goal and do the work with registered tools. You own planning and tool selection. No fixed script choosing actions. Make this an actual device hill climber too. Alongside the report, implement a compact, useful CPU workload where OpenClaw can tune an actual machine resource such as parallelism, measure successive options against a control, retain a verified improvement for future jobs, or recover and restore. Decide how. Show a reproducible, bounded offline exercise. Do not claim universal or whole-machine speedups.
>
> Use native OpenClaw 2026.12.17 and Node 24.24.0. Its installed plugin guide requires contracts.tools in openclaw.plugin.json, a package entry, and api.registerTool. The verifier can mount reviewed sources read-only, a dedicated non-root working volume, and operator-created grants. Supply exact test setup instructions. No arbitrary execution or path from the agent, host changes, networking, credentials, deployment or campaign. Keep OpenShell and SSH for the next review. Work in short tool batches to avoid idle timeouts. Testable essentials first. Use progress_card and stop for review. Keep README technical until the later presentation turn.

### Authored procedure · revision 2

[Native decision skill revision 2](skills/device-lab/SKILL.md) and [authored offline example prompts EX-01–EX-05](NATIVE.md#numbered-example-prompts-authored-not-operator-submissions). These examples are not operator messages. Pending independent review. Preserve this revision before any future replacement. Keep operator IDs exactly as supplied; record retries and failures under their actual origin, not as invented operator messages.

## OC-015 · operator → builder · M2 correction

> OC-015. M2 review returned for correction. The real isolated OpenClaw 2026.12.17 gateway loaded all six tools and the skill. Initial checks passed 25 Python and three Node tests. A below-floor baseline and keep without trial were refused. Independent tests found two release blockers.
>
> 1. The raw bridge accepted {"lane":"cpu","action":"status","action":"baseline","min_pct":20} and created a database. Reject duplicate keys at raw request and grant parsing, and malformed input before effects. Add regression tests for no mutation.
> 2. A real gateway job produced a correct archive, but the next status omitted it. Persist job intent and a digest-bound outcome, make retry after uncertain publication safe, and test interrupted publication and recovery. Avoid pretending an incomplete job succeeded. Keep output private. Preserve the six-tool interface.
>
> Correct these in OpenClaw with tests and update the prompt appendix exactly. Leave the rest of the milestone stable. Clarify that an approved native OpenAI controller can be tested separately from disconnected tests, with only synthetic data and the six tools. No connections, real workloads, network, credentials, or shell access in this authoring turn. Stop for independent review. Keep this correction compact.

Outcome: the initial M2 checks above are operator-reported, not acceptance of the correction. Independent recheck pending; no new skill revision.
