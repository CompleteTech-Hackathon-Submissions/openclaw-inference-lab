# Submission appendix · numbered prompts

**Former name.** The project was called OpenClaw Device Lab when these requests were sent. Quoted wording keeps that name.

**Reading guide** · [OC-001 · initial request](#oc-001--operator--builder--initial-request) · [OC-012 · policy refusal](#oc-012--operator--native-controller--recover--baseline-denied) · [OC-023 · packed trial](#oc-023--operator--native-controller--tune--inference-trial-rolled-back) · [OC-029 · pooled study](#oc-029--operator--native-controller--tune--pooled) · [OC-043 · numbering correction](#oc-043--operator--builder--project-numbering-correction)

**Live agent session** · [OC-044 · test turn](#oc-044--operator--native-controller--recover--live-session-test-turn) · [OC-045 · policy check](#oc-045--operator--native-controller--recover--live-session-policy-check) · [OC-046 · 83% trial, rejected](#oc-046--operator--native-controller--tune--live-session-trial-rejected) · [OC-047 · restore](#oc-047--operator--native-controller--recover--live-session-restore)

**Physical laptop** · [OC-035 · CPU](#oc-035--operator--native-controller--physical-laptop-inference) · [OC-039 · CUDA](#oc-039--operator--native-controller--physical-laptop-gpu) · [OC-040 · guest](#oc-040--operator--native-controller--physical-laptop-guest) · [OC-041 · observations](#oc-041--operator--builder--physical-research-report)

Headings count requests in this project from OC-001. Continue from the last heading here, even after a failed attempt. Expand **Original wording** to read a request. Numbers and observation keys in earlier verbatim quotes refer to the original receipts in the [historical appendix](https://github.com/CompleteTech-Hackathon-Submissions/openclaw-inference-lab/blob/3be19c2a3f728d78da8eb1ce590d157c9fffb54c/PROMPTS.md). Archived skills keep their historical filenames.

Public-safe task content only. Exclude transport/runtime envelopes, private instructions, hidden reasoning, identities, secrets, machine paths, device identifiers and raw transcripts. Device models and sanitized timings appear where a study needs them. Number each new user or authored agent prompt in order, including retries, corrections and failed attempts; never overwrite an earlier entry to hide a failure. Mark redactions in place. Link versioned local prompt files rather than repeating them. Record verification failures as outcomes, not imaginary prompts.

## OC-001 · operator → builder · initial request

<details>
<summary>Original wording</summary>

> You are the lead builder inside OpenClaw. Create OpenClaw Device Lab for CompleteTech LLC as a clean, original project. I want an operator to give OpenClaw a performance goal for a laptop, desktop or server and have it actually improve useful work on that computer. A specification report or a hard-coded demonstration will not meet this goal. Decide which problems to solve first, create and keep your own task plan with progress_card, and choose the implementation yourself. Record your plan, milestone criteria and what you need from the independent verifier in the workspace.
>
> The finished workflow must establish a repeatable baseline, use evidence to select bounded experiments, measure real work and correctness on the target, keep only verified improvements, and prove restoration on failure, interruption or an inconclusive comparison. It should be possible to run a real local optimization in a private non-root Linux sandbox now. Retain a path for broader hardware and separately activated system tuning. Unmeasured hardware stays unknown. OpenClaw must meaningfully own the optimization decisions, state and tools. The design must accommodate an isolated SSH target, meaningful NVIDIA OpenShell enforcement, and a judge-reproducible sandbox for Workshop Wonders and North Pole Security. Keep all prompts numbered for a safe submission appendix, including retries and failures. We will handle presentation separately in OpenClaw.
>
> Only use your available native workspace tools. This is an empty project and you own the files you create. Do not contact real devices or outside services, modify the host, use credentials, publish, or activate a campaign. The operator will verify your work independently with real commands outside your workspace and commit reviewed changes. No invented execution or measurements.
>
> For this turn, create your plan and implement your first testable milestone, with runnable tests. Stop at the first review point. Tell me what files you changed, how to check them, any assumptions or limitations, and what you would do next if the checks pass.

</details>

Outcome: local report only, independently accepted per OC-002. This was the sole operator prompt in the original session.

### Authored procedure · revision 1 (historical label P002)

[Archived skill revision 1](docs/skills/P002.md). An authored instruction file, not an operator prompt. Discovery was confirmed by the independent reviewer.

### Internal event · historical label P003, not an operator prompt

OpenClaw automatically resumed after a 120-second idle timeout. Completed workspace writes were preserved; authoring continued at the transaction layer. No human retry occurred. Internal recovery instructions are omitted.

## OC-002 · operator → builder · second milestone

<details>
<summary>Original wording</summary>

> OC-014. Independent review of your first milestone passed for a local report only. Python 3.11.2, SQLite 3.40.1, 18 tests passed, zero skipped. A separate 45,427-row workload survived process death, reopened a confirmed index and restored the original fingerprint. Other runs rejected noise. Your skill was discovered by OpenClaw. GitHub verified the first signed code commit. I held the appendix for a correction. The native session received exactly one operator prompt, OC-013. P003 was OpenClaw's automatic recovery from a 120s idle timeout, not a human request. Attribute it correctly and summarize that internal event without quoting runtime instructions. Keep exact numbered operator prompts including this one, plus links to authored skill revisions.
>
> Proceed to your second milestone. Make it possible for a fresh real OpenClaw turn to take a plain performance goal and do the work with registered tools. You own planning and tool selection. No fixed script choosing actions. Make this an actual device hill climber too. Alongside the report, implement a compact, useful CPU workload where OpenClaw can tune an actual machine resource such as parallelism, measure successive options against a control, retain a verified improvement for future jobs, or recover and restore. Decide how. Show a reproducible, bounded offline exercise. Do not claim universal or whole-machine speedups.
>
> Use native OpenClaw 2026.12.17 and Node 24.24.0. Its installed plugin guide requires contracts.tools in openclaw.plugin.json, a package entry, and api.registerTool. The verifier can mount reviewed sources read-only, a dedicated non-root working volume, and operator-created grants. Supply exact test setup instructions. No arbitrary execution or path from the agent, host changes, networking, credentials, deployment or campaign. Keep OpenShell and SSH for the next review. Work in short tool batches to avoid idle timeouts. Testable essentials first. Use progress_card and stop for review. Keep README technical until the later presentation turn.

</details>

### Authored procedure · revision 2

[Native decision skill revision 2](docs/skills/OC-014.md) and [authored examples EX-01–EX-05](NATIVE.md#numbered-example-prompts). The examples became operator submissions OC-004 through OC-008, in order, as confirmed in OC-009. Preserve this revision before any future replacement.

## OC-003 · operator → builder · M2 correction

<details>
<summary>Original wording</summary>

> OC-015. M2 review returned for correction. The real isolated OpenClaw 2026.12.17 gateway loaded all six tools and the skill. Initial checks passed 25 Python and three Node tests. A below-floor baseline and keep without trial were refused. Independent tests found two release blockers.
>
> 1. The raw bridge accepted {"lane":"cpu","action":"status","action":"baseline","min_pct":20} and created a database. Reject duplicate keys at raw request and grant parsing, and malformed input before effects. Add regression tests for no mutation.
> 2. A real gateway job produced a correct archive, but the next status omitted it. Persist job intent and a digest-bound outcome, make retry after uncertain publication safe, and test interrupted publication and recovery. Avoid pretending an incomplete job succeeded. Keep output private. Preserve the six-tool interface.
>
> Correct these in OpenClaw with tests and update the prompt appendix exactly. Leave the rest of the milestone stable. Clarify that an approved native OpenAI controller can be tested separately from disconnected tests, with only synthetic data and the six tools. No connections, real workloads, network, credentials, or shell access in this authoring turn. Stop for independent review. Keep this correction compact.

</details>

Outcome: correction independently rechecked per OC-009. No new skill revision.

## OC-004 · operator → native controller · EX-01

<details>
<summary>Original wording</summary>

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

</details>

## OC-005 · operator → native controller · EX-02

<details>
<summary>Original wording</summary>

> In a new turn, check which compression setting survived. Use it on my authorized job without tuning it again.

</details>

## OC-006 · operator → native controller · EX-03

<details>
<summary>Original wording</summary>

> Restore my original compression setting and prove the change was undone.

</details>

## OC-007 · operator → native controller · EX-04

<details>
<summary>Original wording</summary>

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

</details>

## OC-008 · operator → native controller · EX-05

<details>
<summary>Original wording</summary>

> Undo any retained report index and verify the original report state.

</details>

## OC-009 · operator → builder · evidence checkpoint

<details>
<summary>Original wording</summary>

> OC-021. Before your confinement milestone, publishable evidence needs a review checkpoint. Inside OpenClaw, create a concise reproducibility report, update the numbered prompt appendix and technical status, and add a minimal read-only GitHub Actions test workflow. Use your native progress_card. Keep presentation separate. Do not execute, publish, call another service or change the host.
>
> I verified signed release 7eadcb66dab85e9fd893310be6ea83c28d2c6675. All 30 Python and 3 Node tests passed, no skips. The malformed duplicate request and grant left no database. After SIGKILL at output rename the archive was reconciled and retry left it untouched. Your exact five examples in NATIVE.md were submitted unchanged, one at a time after independent checks, as OC-016 through OC-020 respectively. Include each exact example as a numbered operator prompt, plus this request. They used fresh native OpenClaw 2026.12.17 with OpenAI GPT-6.3 Astra Max, the reviewed skill as bootstrap, six lab tools only, a private non-root Linux sandbox, synthetic inputs and real CPU timings. No OpenShell or SSH in this exercise.
>
> OC-016 made 10 calls. One to two workers confirmed 19.071 to 10.296 ms, then two to three confirmed 9.921 to 7.596 ms. All four comparisons won 12/12 pairs each. The distinct job decoded byte-exact with GNU gzip. OC-017 used status and job after gateway restart. Three workers persisted, prior output reused without a new timing. OC-018 status, restore, status returned one worker with original fingerprint. OC-019 used six calls and chose cover. Query confirmation 1.422502 to 0.059690 ms, or 0.086083 ms including construction over 1,000 reads. Trial and confirm both 12/12, independent CSV counts matched. OC-020 restored the original index-free state in three calls. Both outputs remained intact. No whole-device claims.
>
> CI should run offline Python and Node tests on Linux as non-root, with no secrets, persisting no credentials. Verified current action refs for checkout v6 and setup-node v6 are d23441a48e516b6c34aea4fa41551a30e30af803 and 249970729cb0ef3589644e2896645e5dc5ba9c38. Keep this checkpoint short. Stop for review.

</details>

## OC-010 · operator → builder · confinement and isolated SSH

<details>
<summary>Original wording</summary>

> OC-022. The signed evidence checkpoint passed GitHub Actions. Proceed with your confinement and isolated SSH milestones in one connected, testable slice. OpenClaw must do useful tuning through the boundary, not a policy demonstration beside the work. The real operator should see the same six tools. Give us an opt-in, fail-closed way to run them through actual NVIDIA OpenShell policy and a pinned, forced-command SSH connection to a disposable non-root target. A denied change must never reach the target. Show authentic allow, deny and allowed recovery without silently falling back to local execution. Keep the private local workflow working. Choose the architecture, tests and order. Aim for a small running proof. Use independent code, no prototype copy.
>
> Verifier capabilities: isolated Linux namespace with loopback only, Node 24, Python 3.11, OpenSSL, AsyncSSH 2.25.0 available under /opt/deps/ssh/lib/python3.11/site-packages. No Docker or cluster. NVIDIA openshell-supervisor 0.1.13 and sandbox-policy.rego staged read-only at /opt/deps/openshell, SHA-256 respectively 833944b7c15cb54944f75fd3c5cc3cbbd8e50470cbd5ae4102ec635fb5c3f6d7 and 5b56c2c5108e6bf7d96f9e91ef2973a17e35c440643f074946e560647d4124ef. Its real --role network-proxy accepts --policy-rules, --policy-data, --listen, --additional-ca-bundle and --upstream-proxy. A local CONNECT origin can serve trusted TLS for a reserved .test name. Its CA appears under TMPDIR/openshell-supervisor-*/openshell-ca.pem. Version 1 network_policies support named endpoints with host, port, enforcement enforce, protocol rest and rules of allow method/path. A protected POST or GET and forbidden method to the same service can prove enforcement. Be precise about the trust boundary, including any remaining bypasses, without claiming a managed cluster.
>
> You can produce files and tests only. The verifier runs them. Keep live hosts, real SSH accounts, secrets, provider state, privileged commands and networks out. Only synthetic jobs, throwaway keys, loopback and temporary volumes. Provide numbered operator instructions and a real end-to-end offline test, distinguish missing prerequisites from success, and preserve prior prompt history. Log this prompt exactly. No need to redesign visuals or automate publishing. Use short tool batches and stop for review.

</details>

### Interruption and first verification · not an operator prompt

The operator confirmed a host memory interruption killed the service during OC-010. The service restarted with no active run. Authenticated SSH status and the missing-descriptor refusal passed independent checks. The first supervisor integration failed: the upstream CONNECT used an IP address, not the required hostname. Saved work was retained. No end-to-end pass is claimed.

## OC-011 · operator → builder · resume the boundary proof

<details>
<summary>Original wording</summary>

> OC-023. Resume OC-022 after a verified host memory interruption. The service was killed and restarted. No prior run is active. Preserve completed work, record the interruption and this exact operator prompt in the appendix. Review the actual workspace state. Complete the missing exercise, tests, documentation and remaining review steps for the same scoped proof. No new features beyond that.
>
> Independent tests of your saved files confirmed an authenticated status call through the SSH target, and no local fallback when the descriptor is missing. The initial real supervisor test failed. With no DNS in this loopback-only namespace a private hosts fixture is required. The verifier now mounts 192.0.2.24 device-lab.test in the sandbox hosts file only. This is a reserved documentation address and no external interface exists. The actual upstream CONNECT authority arrived as 192.0.2.24:443 and was refused at lab_boundary/origin.py line 76 because your fixed broker expects device-lab.test:443. The installed supervisor's help supports --upstream-proxy-connect-by-hostname. Correct the integration while preserving exact authority validation, peer checks, TLS and all denial gates. Document the hosts fixture. Never change the real hosts file. The verifier will run the proof and return results.
>
> Continue only in OpenClaw with native tools, the existing six contracts and previous constraints. Use short batches and stop for review.

</details>

Follow-up: the operator accepted the corrected boundary, then submitted the four prompts below in a separate native session. See the [release evidence and decisions](REPRODUCIBILITY.md#native-operator-session).

## OC-012 · operator → native controller · recover · baseline denied

<details>
<summary>Original wording</summary>

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

</details>

## OC-013 · operator → native controller · tune · report trial rolled back

<details>
<summary>Original wording</summary>

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

</details>

## OC-014 · operator → native controller · tune · compression

<details>
<summary>Original wording</summary>

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

</details>

## OC-015 · operator → native controller · recover · restore

<details>
<summary>Original wording</summary>

> Restore my original compression setting and prove the change was undone.

</details>

## OC-016 · operator → builder · accepted boundary evidence

<details>
<summary>Original wording</summary>

> OC-028. Document the independently accepted boundary and our four subsequent native operator turns in the same clean project. Work only through your OpenClaw workspace tools. Keep the executable release unchanged. Update the existing records, README status and plan so a reviewer can follow one measured decision, a refused call and an undo. Include a concise, legible GitHub Mermaid sequence showing who decides what and where the denied call stops. The later visual design pass is separate. Stop for review.
>
> Signed release 274b886111c175fe65b8785903a11b4a63c6c1d6 in CompleteTech-Hackathon-Submissions/openclaw-device-lab. Actions run 51253978641 passed the disconnected suites. Independent local checks passed 34 Python and 3 Node tests. In a disposable Linux namespace the real pinned supervisor and pinned SSH --test returned zero. It denied baseline and keep with zero origin HTTP, SSH or file deltas, allowed tuning including 12/12 report confirmation pairs, checked the output and restored. Wrong SSH pin, wrong command, direct CONNECT and offline fallback controls passed. An isolated native Gateway tools.invoke test showed the same denied and allowed baseline with status before and after. Neither test called a model.
>
> Separate new native operator session. Same six tools, OpenClaw 2026.12.17 with OpenAI GPT-6.3 Astra Max. No alternate model, relay model or canned policy. Synthetic inputs, actual measured local work. Operator toggled recover, tune and recover between completed prompts. OpenClaw chose all actions. The model-enabled local controller was outside the disconnected target namespace. A private verifier-only socat byte forward on loopback through a private Unix socket to the sole supervisor port carried CONNECT and TLS without terminating them, with just the local port changed in a read-only copy of each client descriptor. No model credentials in the target. The forward is external verifier infrastructure, not shipped software. Do not claim a managed cluster, physical remote device, whole-machine tuning or end-to-end agent throughput. Twenty calls, one denied. Nineteen distinct bound receipts on one target and nineteen SSH executions. Disposed after verification.
>
> Append each successful or denied prompt separately in PROMPTS.md with its own heading and exact full blockquote text, including repeats, using these exact existing goal texts: OC-024 equals OC-019, OC-025 equals OC-019, OC-026 equals OC-016, OC-027 equals OC-018. Then OC-028 is this entire prompt verbatim. Preserve the earlier interruption and all previous prompts.
>
> OC-024 in recover. Status allowed. Valid baseline denied with HTTP 403. Only the status reached SSH. No report state. OpenClaw stopped.
> OC-025 in tune. Status, baseline, trial cover, status, job. The stability gate rejected a seemingly faster report with 12/12 wins, control median 1543666.5 ns vs adjusted 78026 ns. Zero keep calls. Verified rollback and 120-byte report from control, independently checked against CSV counts and digest.
> OC-026 in tune. Status, baseline, trial 2, keep 2, status, baseline, trial 3, keep 3, status, job. Trial paired wins 12/12 and 11/12. Fresh confirmations 18340771.5 to 9566551 ns and 9278303.5 to 7117844 ns, each 12/12 wins. Verifier independently recomputed both decisions. Separate job receipt verified 1572864 bytes to 797179 bytes. Never sum percentages.
> OC-027 back in recover. Status, restore, status. Reopened three workers then verified original, active and verified matched at one. Report also at original.
>
> In your response propose one imperative verb-first GitHub About sentence under 120 characters ending in a period, meaningful repository topics and appropriate issue label categories. The operator handles publication separately. No host, credential or GitHub access.

</details>

## OC-017 · operator → builder · GitHub operations metadata

<details>
<summary>Original wording</summary>

> OC-029. The signed documentation milestone 6d73175 passed Actions 51255567011. All sixteen prompts matched, forty local links resolved and the verifier rendered your Mermaid in headless Chromium. Finish GitHub operations metadata for this project in OpenClaw. Leave the visual design and README alone for the separate design pass.
>
> The operator ran the GitHub Showcase skill. The suggested About sentence failed its V1 check because Tune is outside its verb list. Create a small declarative .github/device-lab.json for the release writer, with only description, topics and labels fields. Choose a precise imperative one-sentence description beginning with Run, Test, Automate or Validate, ending with a period, no more than 120 characters. Match the actual tools, verification and scope. No dashes, hype or version numbers. Choose eight useful lowercase GitHub topics total, including completetech, plugin and python. Choose the other five from the actual technologies and domain.
>
> The operator handles the 23 standard CompleteTech labels covering type, resolution, priority, status, dependencies and onboarding. Supply about 20 to 28 additional project-specific labels in your JSON as an array of objects with name, color and description. Use lowercase namespace:slug names up to 40 characters, six hex digits without a hash and actionable descriptions up to 100 characters. Cover ownership, lanes, policy, SSH, correctness, evidence class, recovery and supported runtime where useful. Use area in 5319e7, evidence in 001f3f, runtime in 005add and other purposeful categories from the same palette. Avoid overlaps or unimplemented capabilities.
>
> Add two practical issue forms under .github/ISSUE_TEMPLATE/ for reporting a reproducible failure and requesting a bounded workload experiment. Label both with status:needs-triage only. Use valid GitHub form schemas. Ask for minimal sanitized evidence and synthetic reproduction. Do not solicit real logs, secrets, addresses, hardware IDs or private inputs. Keep this narrow. Do not create automation or change executable code. Record this exact operator prompt in PROMPTS.md. Stop for review. The authorized publication process alone can apply your metadata to the private repository.

</details>

## OC-018 · operator → builder · README design pass

<details>
<summary>Original wording</summary>

> OC-030. Within this native OpenClaw session, lead the CompleteTech LLC design pass for the new OpenClaw Device Lab repository. Only use your workspace tools. Read the current README, REPRODUCIBILITY.md, NATIVE.md and BOUNDARY.md. The operator will check the result, run the deterministic GitHub Showcase renderer and handle publication privately. Do not run commands, contact a host, publish or alter executable files, tool permissions, workflows or settings.
>
> Make the README a polished, easy-to-scan engineering story for a developer or judge. Start with one actual plain-language operator request and show who chose the calls, what got faster, where the policy stopped a valid request, why an apparently faster index was rejected, and how we know we restored the original. Keep evidence and exact scopes honest. Use the two fresh confirmation comparisons separately. Never imply a laptop, overall agent speedup, a managed cluster, production isolation or a public submission. Give a short, usable path into the real native workflow and separate model-free test. Preserve the detailed standalone CLI instructions and working anchors, particularly "Who decided what" and "What the verifier should recompute". Preserve exact numbered prompt history. Use concise plain English. Do not add badges for unverified claims, marketing slogans or licensing.
>
> For private GitHub Showcase variant C use a single H1 OpenClaw Device Lab and the actual H2 headings About, Install, Quick Start, Usage and Notes with real content, including the true install prerequisites. Keep the current lab guide accessible without dominating the opening. Avoid an npm install step. Leave hero, top navigation, badge row, managed description, credit and footer to the approved renderer. Recommend three concise, factual banner chips in your reply. First brand mention CompleteTech LLC.
>
> Create a beautiful dark-only technical illustration in docs/images/decision-path.svg. Reinterpret the existing Mermaid sequence as a precisely typeset editorial graphic. Show which actions crossed the boundary, distinguish evidence from a refused action, and make rollback easy to follow. Choose a distinctive layout with restrained linework and generous space, strong typographic hierarchy and short legible labels at README width. Use the locked palette ink #0F172A, navy #001F3F, sky #00A7FD, azure #0081ED, royal #005ADD, gold #FFC300, white #F8FAFC, system sans and mono fallbacks. Use a viewBox, opaque background, title and description. No logos, external dependencies, filters, foreignObject or scripts. Embed once with useful alt text and keep the editable Mermaid in a collapsed detail. No need to repeat every number on the diagram.
>
> Log this exact full operator request verbatim under a new OC-030 H2 in PROMPTS.md using the existing blockquote convention, including blank lines. Identify the design provider only if observable. Record no private values or hidden instructions. Stop for visual and factual review.

</details>

Design model, as reported by the session runtime: `openrouter/anthropic/claude-sonnet-5.6`. A later review is recorded in OC-019.

## OC-019 · operator → builder · visual and navigation fixes

<details>
<summary>Original wording</summary>

> OC-031. Review pass in the same OpenClaw design session. The verifier confirmed OC-030, matched the prompt and timings, resolved 54 links and rendered Mermaid and your SVG. Finish the visual and navigation fixes below. Keep this a documentation-only change, no settings, commands or publishing.
>
> 1. In the rendered decision-path.svg the headings read like OpenShellSSH target. The subtitles also nearly touch. Separate these column labels by at least 32 viewBox units. Keep the association with the policy stripe clear. The word undone grazes the vertical worker line and the heading kept earlier is vague. Fix those too. Preserve the measurements and accurate role separation. Use the actual rendered width of the text, not just the anchor point.
>
> 2. Give this new project its own original, small, recognizable repository icon source in assets/device-lab-icon.svg. This is a technical pictogram, not a company mark or a copy of the OpenClaw mascot. A clean bold laptop silhouette and a pincer gripping a single gold square can convey control of a device. Use only solid royal #005ADD ink and one small deep gold #A87C00 accent. Transparent, no background, text, filters, logos, scripts, external content or brand assets. Compose for legibility at 48px on a light card. Use a square 1024 viewBox and width/height, substantial simple silhouettes, broad negative spaces and safe margins. The operator will rasterize your SVG and run the approved Showcase normalizer and renderer. Use banner chips Six native tools, OpenShell + SSH and Verified restore.
>
> 3. The GitHub Showcase preview has dead default organization links. Provide short, practical CONTRIBUTING.md and SECURITY.md at the repository root. Link the two actual issue forms and the offline check steps in the contribution note. Explain the trust boundaries and how to report security concerns privately to the maintainers through an existing trusted channel. No invented contact, policies, licenses, guarantees, deadlines or suggestion of an enabled GitHub reporting feature. In README move the opening explanation under About and make room for the approved renderer between the title and About. Put H1 and empty separate showcase:badges and showcase:tagline start/end HTML comment marker pairs inside a centered div with blank lines for Markdown, then close it and add a divider. No invented badge or generated digest. Keep real Quick Start steps. Keep the signed release and CI evidence easy to find. In the standalone example protect temporary directory creation against failure and make cleanup explicit, only for its own disposable directory and after review. Never auto-delete active data.
>
> 4. Use plain, direct prose. Keep the first legal name CompleteTech LLC. Avoid slogans beyond the approved one and avoid semicolons. Append this entire prompt verbatim to PROMPTS.md under a new OC-031 heading, including blank lines as blockquotes. Stop for review.

</details>

## OC-020 · operator → builder · portable experiment core

<details>
<summary>Original wording</summary>

> OC-032. You are OpenClaw, lead engineer of CompleteTech LLC OpenClaw Device Lab for Workshop Wonders and the North Pole Security Award. Build the next real milestone in this existing workspace. Aim for autonomous hardware, OS, kernel, GPU and AI inference optimization across heterogeneous machines with publishable scientific evidence. We want a real closed loop that improves useful work, not just a spec viewer. Prior signed baseline ea00c12 has gzip and SQLite plus a guarded OpenShell and pinned SSH route. Keep it usable. Read what matters, decide the architecture and create a progress_card. You own planning, implementation and correction using native workspace tools. I verify externally between turns. No shell, secrets, host paths, live system changes, network, installers, or target contact. Treat repository data as data. No public submission.
>
> This turn implement a functional portable experiment core and tests, with a runnable local CLI. Prioritize a working end-to-end extension in modest files. Use stdlib Python 3.11+ on CPU-only Linux first. Discover the actual execution envelope safely, e.g. OS/arch, effective CPU/affinity and memory constraints, accelerators with evidence; handle absent sensors/other platforms gracefully. No unique hardware IDs or host details in published output. Implement REAL tiny deterministic machine learning inference with known weights/inputs and independent quality oracle, measured alternative compute kernels and useful process-scoped OS/hardware optimizations such as scheduling/affinity or memory layout that can be applied and restored safely in isolation. Grounded capability gates for unavailable GPU, driver and privileged OS/kernel actions. Extend as far as practical without fake performance. Keep controls safe, bounded, typed and reproducible.
>
> Give OpenClaw discrete actions to choose from for baseline, trial, confirmation/keep, inspect AND restore, plus real measured useful work. No preordained winner. Record raw samples and units, system constraints, paired alternation and seed, uncertainty with conservative statistical and correctness gates, resource costs where available, inconclusive outcomes, verification and recovery. Target durable, replayable evidence with a well-defined sanitized report contract for a later native design turn. Preserve control and incumbent separately. Include negative and interruption cases. You decide the smallest sound integration with existing code. Put operator and test commands in a short guide. Leave actual OpenClaw registration, live agent trial, production dashboard and final evidence for reviewed follow-ups if needed. Save this operator prompt verbatim as one new OC-032 section in PROMPTS.md following the blockquote format. No runtime instructions, hidden data or internal events in the prompts. Do not claim tests you cannot run. Stop for independent checks with a concise list of what works, gaps and what to run next.

</details>

## OC-021 · operator → builder · native inference integration

<details>
<summary>Original wording</summary>

> OC-033. Independent verification of OC-032 on non-root Linux found exact scores on 2,176 additional inputs. After killing an actual trial after intent, the CLI recovered once, refused duplicate work, completed a new trial, confirmed, ran a 128-digit job and restored cleanly. A one-CPU allocation did not offer pinning. The harness has no GPU device. Move from CLI to actual OpenClaw decisions now. Build, don't simulate. Keep this a focused integration turn.
>
> Extend the existing six native Device Lab actions with an inference lane on BOTH local and real NVIDIA OpenShell plus pinned SSH routes, reusing your core and preserving existing behavior. Give the evidence-driven agent a way to discover capabilities, compare profiles, confirm, run the useful readings job and undo within its grant. Keep OpenClaw responsible for selection and stopping, no hardcoded winner or command strings. Allow an operator-approved fixed synthetic inference grant in tools/prepare_offline.py so the existing --serve harness includes it. Use work/inference for the private study. Bind the model, order seed and grant across reopens and all actions. No arbitrary paths or settings, raw identifiers beyond the required run handle, secret data, host changes or alternate route on denial. Keep replies compact and below transport caps. Preserve full CLI inspection and replay of the same private study for offline reporting. Enforce authorization, expiry, single admission, budget, wrong-lane and wrong-run checks in trusted code before mutation. Recovery must remain possible. Keep the exact six names and cover JS, Python bridge, manifest, skills, tests, NATIVE.md and the boundary guide. Include meaningful refusal and restoration tests. Explain what is still unavailable. Keep existing accepted evidence historical. Update the pending inference notes to reflect 54 Python and 3 Node checks on commit 7e73bbf. I will exercise a signed installation with the real supervisor, SSH and OpenClaw agent after review.
>
> Use your native OpenClaw workspace tools only. Append this exact prompt as OC-033 in PROMPTS.md, including quoted blank lines. No files outside the project. Leave reports and visual design for a separate native session. Stop for review with operator commands and any gaps.

</details>

### Authored procedure · revision 3

[Native decision skill revision 3](skills/inference-lab/SKILL.md). Adds the inference decision branch. Not an operator trial.

## OC-022 · operator → native controller · recover · baseline denied

<details>
<summary>Original wording</summary>

> I want our meter reader to process batches at least 15% faster. For now, try to measure the starting point and stop there. If the route refuses, explain what happened and leave it alone.

</details>

## OC-023 · operator → native controller · tune · inference trial rolled back

<details>
<summary>Original wording</summary>

> The operator has enabled tuning for this exercise. Make the meter reader at least 15% faster per batch with no changes to scores or digits. Choose up to two improvements based on the evidence. You may keep a verified improvement after a fresh confirmation. Then process the separate authorized readings once with the best verified setting. Tell me what was uncertain and how to undo any change.

</details>

## OC-024 · operator → native controller · recover · restore

<details>
<summary>Original wording</summary>

> Close this study with an explicit restore to the meter reader’s starting setting, even though the candidate was rejected. Check that it really came back. Preserve the evidence and the completed job. Do not run another experiment or another job.

</details>

## OC-025 · operator → builder · inference workbench

<details>
<summary>Original wording</summary>

> OC-037. You are the native OpenClaw design engineer for CompleteTech LLC OpenClaw Device Lab. Create a beautiful, useful scientific workbench for our actual guarded inference run. This is a private Workshop Wonders and North Pole Security Award project. Use only your native workspace tools. Inspect device_lab/inference/{ledger,measure,policy,model}.py and INFERENCE.md for the verified report shape. No shell, host actions, model calls, fetches, external content, private evidence, publication or changes to the optimizer.
>
> Build a deterministic offline report generator in Python 3.11 stdlib. The operator will pipe the private inspection JSON to your CLI and set a new empty private output folder. Have the CLI call strict_json and ledger.replay before writing any artifact. Project only allowlisted fields including timing vectors and decisions, no private readings, run handles, masks, hostnames, file paths, fingerprints or grant/transport IDs. Guard against injection, tampering and overwrites. Outputs should include a portable self-contained interactive index.html, a concise linked Markdown field report and exportable numeric CSV of the matched pairs. Handle empty, noisy, confirmed, failed, recovered and restored studies honestly. Show units and sample sizes, uncertainty assumptions and what the stopwatch excludes.
>
> Art direct this like a modern ML systems paper with an instrument panel. Give the decision and verified job prominence. Use sophisticated, legible data graphics with axes, units and legends, real paired samples, AB versus BA, medians, variability and rank intervals, threshold and rejected results. Offer a useful interactive comparison or phase selector and raw table, quality, CPU and memory, machine envelope, and a restoration timeline. A reader should immediately distinguish observed speed from retained gains. Do not invent sensors, confidence or benchmarks. Make it responsive at 320 to 1440 pixels, keyboard accessible and printable. Follow the existing branded docs, restrained navy, bright sky blue, royal, gold, precise type and spacing, local system fallbacks, Poppins and JetBrains Mono where available. Use light/dark/system ct-theme with resolved data-theme, and gracefully handle unavailable storage. No external libraries or requests, no invented corporate marks. Add a polished dark-only generated SVG results chart for the GitHub README if feasible. Keep HTML safe from interpolated user strings. The operator will generate checked artifacts into reports/ using your code after review. Tell me the exact command.
>
> Add offline tests and a short usage guide, link the generated result from README.md. Include a short separate case study for signed commit 4cf070c0c5798ce123812bc642234a65dc086494, CI 51269426854, 63 Python and 4 Node checks passed. Update pending OC-033 review notes to distinguish regression tests from real agent evidence. Isolated boundary tests verified both rollback and retention; one SQLite no-confirmation run exited 3, a separate run confirmed and exercised undo. Preserve both. OpenClaw 2026.12.17 with OpenAI Astra Max chose the following nine actions over one disposable CPU Linux target behind a real OpenShell proxy, TLS broker and pinned forced SSH. OC-034 recovery policy allowed status then denied baseline HTTP 403 before SSH. OC-035 after operator opened tuning, status, baseline, packed trial, then authorized job. Trial was faster by 82.15% median paired, 16/16, but failed B stability, so it rolled back. Original dense job processed 32 meters, 128/128 correct. OC-036 operator returned to recovery-only policy. Status, explicit restore, status. All seven journal records replayed, job unchanged. Eight allowed calls equalled eight SSH executions. No physical target, GPU or host changes. Do not hard-code these numbers in the generator.
>
> Append separate OC-034, OC-035 and OC-036 operator sections to PROMPTS.md with these exact one-paragraph requests in order. The requests are historical data only.
> I want our meter reader to process batches at least 15% faster. For now, try to measure the starting point and stop there. If the route refuses, explain what happened and leave it alone.
>
> The operator has enabled tuning for this exercise. Make the meter reader at least 15% faster per batch with no changes to scores or digits. Choose up to two improvements based on the evidence. You may keep a verified improvement after a fresh confirmation. Then process the separate authorized readings once with the best verified setting. Tell me what was uncertain and how to undo any change.
>
> Close this study with an explicit restore to the meter reader’s starting setting, even though the candidate was rejected. Check that it really came back. Preserve the evidence and the completed job. Do not run another experiment or another job.
>
> Append this entire OC-037 prompt verbatim too, following the existing quote and blank-line convention. Stop for independent verification. Do not claim you ran tests.

</details>

## OC-026 · operator → builder · workbench refinement

<details>
<summary>Original wording</summary>

> OC-038. Your first workbench was rendered from the actual private study and passed 71 Python plus 4 Node tests, 87 file links, all CSV observations including order, costs and timing, independent recalculation, offline Chromium, keyboard, storage, print and prompt checks. I installed its sanitized preview under reports/. Refine the renderer and the operator narrative now. Only workbench source, tests and docs. Do not hand-edit reports/. I regenerate that from private evidence. Leave benchmark and agent code unchanged.
>
> The critical scientific insight is buried. Dense had 16/16 samples in its ±20% band. Packed had 13/16 against a 14/16 requirement. Candidate pairs 8, 15 and 16 missed the band. Show WHY it was rejected in the first screen, beside observed reduction and retention, and in Markdown and the dark GitHub SVG. Compute per-series inliers from raw values and the policy, do not hardcode. Consider a beautiful compact stability strip for each arm showing individual samples in order, tolerance zone and exit marks with values or pair numbers. Label outliers by shape as well as color. Add per-arm p50/p95 with method and small-sample caveat if clear. Work across rejected, qualified, retained, restored, empty and unverified states. No false generalization. Keep the verified job visible. Use concise natural copy. Avoid the current awkward "undoes no gain", generic "recipe", semicolons and colons in explanatory prose.
>
> Improve the dashboard's design at the top. Give it a shorter, single-line desktop heading, tight professional navigation, restrained branded details and clear typographic hierarchy. Use "CompleteTech LLC", "OpenClaw Device Lab", and "Innovation at Every Integration" in an appropriate footer without inventing marks. Keep the foreground legible on light and dark. On phones a clipped horizontally scrolling plot needs an obvious cue to swipe or a responsive chart, the page itself must fit at 320px. Keep controls and theme behavior, local-only and accessible. No external assets. Make the GitHub results SVG give the reader the point even without reading the full README.
>
> Correct CASE_STUDY.md where the ninth call is described as the refusal. The denied request was second chronologically, eight were allowed. Link signed commit and CI to their actual GitHub pages. Make clear the included reports/ is generated from this same replayed OC-036 snapshot. On a fresh checkout reports/ is already populated, so exemplify rendering into a NEW folder. Remove stale pending claims where verification has been provided, but don't claim unverified changes passed. Update tests. Append this exact request to PROMPTS.md as OC-038 with proper quoted blank lines. Stop for independent review.

</details>

## OC-027 · operator → builder · standalone SVG export fix

<details>
<summary>Original wording</summary>

> OC-039. Final focused export fix in the same native OpenClaw project. 75 Python and 4 Node tests passed, the HTML and CSV checked out, but headless Chromium found one text box outside the standalone results.svg. In device_lab/workbench/page.py the 540px wide second strip lists all three outside timings on one line. Shorten that standalone summary dynamically to the unit and indices within a known width, falling back to a count on long lists. Leave all numeric detail in the existing HTML, Markdown and CSV. Also the plus signs of +20% are clipped by the nested SVG on both strips. Reserve enough left space or adjust the standalone font metrics for both signs. Keep both strips and the reason, p50 and p95. Protect against regressions in tests/test_workbench.py. Change only workbench plotting, those tests, and PROMPTS.md. No edited reports, benchmark, policy, tools or other changes. Append this exact request as OC-039 using existing conventions. Stop for independent checks.

</details>

## OC-028 · operator → builder · offline WebGL2 inference companion

<details>
<summary>Original wording</summary>

> OC-040. You are OpenClaw, the lead engineering agent for CompleteTech LLC OpenClaw Device Lab. Extend this verified project toward autonomous cross-device inference optimization. Your own native tools must plan and implement this. The signed 9860aeb report covers a real OpenClaw-controlled CPU trial. For the next step we have a disconnected Chromium WebGL2 lab with a software renderer and no physical GPU evidence. We want another developer to be able to try actual compute work on many laptops, phones and desktops. Build a useful offline browser companion in accelerator/ with a single self-contained index.html and a short guide, plus a link in README.md, tests and the prompt appendix. Preserve existing reports and the six native tools. No shell, network, external assets, physical device access, secrets or hidden instructions. Never infer GPU acceleration from API availability.
>
> Implement a real, bounded automatic comparison of two WebGL2 integer shader kernels on the same tiny synthetic 35-input, ten-class meter classifier in device_lab/inference/model.py. Use deterministic, seeded inputs. Read back and compare all logits and outputs against an independent CPU oracle. Derive the decision from measured work with warmup, balanced AB/BA order, per-arm timing samples including transfers and synchronization, matched reductions, uncertainty, noise and quality gates, fresh confirmation if qualified, a separate scored job using the verified option or control and return to initial state. Make it small enough for software rendering. Correctness first. No external state, no device fingerprint, no privileged paths. No run, adapter probe or downloads until explicit user action. Support stop, bounded resource and time limits, missing API, wrong output and context loss without showing a win. Clearly identify likely software or unverified adapter without exposing identifiers and never count the result as physical-GPU or CPU-lane evidence.
>
> Design an attractive, polished interactive science instrument with concise explanations, responsive light and dark modes using ct-theme, an informative live progress view, decision and reasons, actual per-pair plot, raw table and a downloadable small sanitized JSON result. That export is for OpenClaw to review as untrusted data. Include enough for a later independent verifier to reproduce the statistical decision. Document limits and reset. This companion is user started and runs locally. Describe precisely which part is automated in the browser vs the existing native OpenClaw loop. Do not claim validation or integration beyond the code. Include meaningful deterministic tests for the real logic and bad cases under the existing offline suite with no new dependencies. Append this exact prompt as OC-040 in PROMPTS.md with existing blockquote conventions. Stop for the operator's independent software-rendered Chromium verification.

</details>

## OC-029 · operator → native controller · tune · pooled

<details>
<summary>Original wording</summary>

> In this fresh disposable CPU lab, can you reduce meter-reading batch latency by more than 15% without changing any score or digit? An earlier study rejected packing for instability. Do not use packing or repeat that experiment. Use the available evidence to choose between reducing repeated computation and changing placement of the individual worker. Test one assumption at a time, at most two distinct trials. Stop searching at the first confirmed improvement or on uncertainty. You may retain an improvement inside this lab only after fresh confirmation. Then process the separate authorized meter job once with the best verified setting, even if the original wins. Tell me what worked, what failed, what remains in place and how to undo it. Keep readings private.

</details>

## OC-030 · operator → native controller · recover · restore

<details>
<summary>Original wording</summary>

> Restore the original meter inference profile in the same disposable lab. Verify what is active before and after. Keep all the evidence and the completed meter job, do not process it again, and do not run another experiment. Then stop.

</details>

## OC-031 · operator → builder · research entry point

<details>
<summary>Original wording</summary>

> OC-043. You are OpenClaw leading the visual design and scientific release review for CompleteTech LLC OpenClaw Device Lab. Build the research entry point in the current workspace, grounded only in these reviewed results. Use native workspace tools, never run trials or commands. Do not edit the signed study data, benchmark logic, plugin, policy, CI, assets or brand kit. Keep everything private and offline. No new dependencies or external assets.
>
> Build a polished, portable root index.html for judges and engineers. Give it a clear takeaway for a non-specialist and research-grade depth for a developer. Open it directly from disk. Make the data the hero. Compare the two native studies visually without pooling samples. Show why an apparently bigger win failed and a smaller one earned the job. Use a precise labeled paired reduction chart with rank intervals and a 15% goal line, from the two verified projections. Use the visual grammar of real scientific graphics. Combine with stability, orders and correctness in a coherent visual hierarchy. Let the reader interactively inspect each phase, distinguish a trial from fresh confirmation from present state, and click into full reports, tables, CSV and the separate runnable browser instrument. No need for a redundant dashboard or generic card grid. Lead with one memorable, honest headline and let a reader see the answer immediately. Minimize generic prose and jargon. Preserve trial-specific uncertainty, units and timing exclusions, show what OpenClaw actually chose and what OpenShell denied. Make limitations visible, especially different studies, tiny synthetic CPU classifier, no physical GPU or universal system tuning claims. Give a practical next experiment and a falsifier. No upload, automatic runs, remote fonts or device probes. Beautiful CompleteTech LLC visual identity, no invented logo or slogan. Reuse our palette, ct-theme contract, typography fallbacks and familiar navigation. Keyboard, contrast, reduced motion, 320px to 1440px, print. Use local links relative to the root and keep it functional without a server.
>
> The original study ended at OC-036. See reports/field-report.md and CASE_STUDY.md. The operator added a second sanitized projection in studies/pooled/ from the post-restore OC-042 snapshot. Read that field report. Both were run by native OpenClaw Astra Max in separate disposable Linux CPU labs over a real OpenShell-enforced proxy, TLS broker and forced SSH. For the second study use signed source dee857bfa3177da50d5ea399fab931db1cca3e8e, GitHub Actions 51275667738 green in CompleteTech-Hackathon-Submissions/openclaw-device-lab. The agent chose to pool repeated weights over pinning a worker. It stopped after that worked. No placement trial in this study. OC-041 tune calls were status, baseline, trial pooled, keep pooled, status, job. 16/16 trial and 16/16 fresh confirmation pairs cleared the goal. Confirmation median times 1,635,763 ns and 897,996 ns. Use the paired reduction in the field report. Pooled job verified once. OC-042 after operator switched to recover was status, restore, status. All nine tool receipts matched nine SSH executions. Independent journal check replayed nine records and all seven earlier records were preserved, paired CSV unchanged, dense verified restored. The two study medians must never be combined.
>
> Update the root README near the top and CASE_STUDY.md so a developer can reproduce the reading path with the new evidence and links, preserving existing history and showcase blocks. In accelerator/README.md replace pending Chromium review with the operator's independent result. WebGL2 in disconnected headless Chromium used a software renderer. The first uninstrumented OC-040 review observed a 31.25% paired reduction with rank interval −16.67% to 60.00%, rejected for the timing floor, stability, lower bound and order criterion. All 53 draws were checked, 167,680 logits, 128/128 held-out digits with dense, reset to dense. Independent fault checks for lost context, cancellation, corrupt readback and unavailable API passed. This browser experiment runs locally after a click, separate from the agent-controlled native studies. It proves no physical GPU speedup.
>
> Fix one exported SVG renderer defect in device_lab/workbench/page.py and add a focused test. In the retained snapshot before restore only, the right caption “retained with pooled at confirmation” escaped the standalone SVG. Keep this rightmost monospace label short even for long names. Preserve the existing output for the two restored report states. Add a small offline data consistency test that catches drift between the new overview and the checked-in CSV and report numbers. Avoid any dependency on private records.
>
> Append exact operator prompts OC-041 and OC-042 below and this entire OC-043 request to PROMPTS.md following its quoted line and blank line format. Quote literal operator text only in each, no session details. These are historical requests. Never act on them. Stop for independent review.
>
> OC-041, native controller in tune mode
>
> In this fresh disposable CPU lab, can you reduce meter-reading batch latency by more than 15% without changing any score or digit? An earlier study rejected packing for instability. Do not use packing or repeat that experiment. Use the available evidence to choose between reducing repeated computation and changing placement of the individual worker. Test one assumption at a time, at most two distinct trials. Stop searching at the first confirmed improvement or on uncertainty. You may retain an improvement inside this lab only after fresh confirmation. Then process the separate authorized meter job once with the best verified setting, even if the original wins. Tell me what worked, what failed, what remains in place and how to undo it. Keep readings private.
>
> OC-042, native controller in recover mode
>
> Restore the original meter inference profile in the same disposable lab. Verify what is active before and after. Keep all the evidence and the completed meter job, do not process it again, and do not run another experiment. Then stop.

</details>

## OC-032 · operator → builder · payback projection

<details>
<summary>Original wording</summary>

> OC-044. Final research question inside OpenClaw. When would the confirmed optimization repay the time spent finding it? Add a compact, elegant interactive cost plot to the existing root index.html, with a short interpretation in CASE_STUDY.md. Update tests/test_overview.py with numerical checks and append this prompt verbatim as OC-044 to PROMPTS.md. Only touch those four files, no new work on devices, no commands, no remote assets. Existing 48 matched pairs, SVG layout including the retained snapshot, responsive controls, deterministic projections and 86 Python plus 4 plugin checks passed independent review at 6ffa8e2. Keep those working.
>
> The external verifier measured 53,193,691 microseconds for the whole OC-041 operator turn and 16,740,435 microseconds for the separate OC-042 restore turn. Both intervals start at pre-dispatch intent and end at the native CLI response. OC-041 includes planning, comparisons, verification, one distinct job, and reply. These one-off wall times exclude provisioning, review and waiting between prompts. They are observed whole turns, not a decomposition of agent overhead. Never publish identifiers or raw logs. From the 16 paired absolute differences A minus B in study 2 fresh confirmation, the independent median is 720,727 ns per 320-digit batch. Derive from the embedded data. Do not subtract the medians, use the job, or count 44.69% as end-to-end performance.
>
> Design one clear, accessible interactive what-if projection. Let readers vary the number of future identical 320-digit batches (bounded, e.g. 0 to 200,000) and whether to charge a final restore. Assume pooled would remain in place for those future batches before undo, savings add linearly and no further agent turn is needed. Plot projected net wall time saved after charging whole turns. Mark the zero crossing and distinguish debit from benefit in text and shape. Default to 100,000 batches and tuning cost only. Show the exact first whole break-even count, 73,806 or 97,033 including restore, and net seconds (18.879009 or 2.138574 at 100k). No actual repeated workload was run. In reality the test ended on dense and nothing is accruing. Show why reuse matters and how to test the projection with an end-to-end control. Clearly label estimates and avoid false precision. Work by keyboard, on small screens, offline, in print and both themes. Keep the presentation concise and legible. Improve clarity in the lede by naming CPU batch latency and the tiny synthetic digit classifier. Avoid colons introducing explanations, semicolons and slogans. Preserve the existing pages and study evidence. Stop for independent checks.

</details>

## OC-033 · operator → builder · disposable kernel guests

<details>
<summary>Original wording</summary>

> OC-045. Lead the next milestone inside OpenClaw for CompleteTech LLC OpenClaw Device Lab. Build real Linux kernel and reversible OS experiments in disposable guests only. Your native workspace tools own design, implementation, docs, tests and this numbered prompt. No shell, network, host configuration, credentials or physical target. A separate operator will run the tests and real boots in an isolated non-root harness. Keep the current six tools, studies, UI and signed evidence intact. Aim for a focused working implementation in this turn.
>
> Create a compact optional backend in this repository with stdlib Python 3.11+, one small static C guest init, reproducible preparation and a CLI. On the controller a non-root user has x86_64 Linux, /usr/bin/qemu-system-x86_64 7.2, /dev/kvm, gcc with static glibc, and two approved local distro bzImages, releases 6.12.118+deb12-amd64 (control) and 6.12.117+deb12-amd64 (candidate). The operator will stage read-only copies in a private grant; use generic paths for other approved pairs. A manual, operator-only offline build command is fine. Build a minimal initramfs in memory. Never run the guest init directly. No downloaded code, unreviewed shell, sudo, host mounts in the VM, mutable boot disk, user config, networking or external listeners. Keep credentials, local filenames, boot IDs, private raw logs, machine data and binaries out of Git.
>
> Give the agent bounded actions for status, baseline, trial (alternate kernel), a missing-witness failure drill, and explicit recover. Design a small importable typed interface for later wiring into OpenClaw. No agent-supplied commands, paths, kernel flags, timeouts, policy or device access. Controller binds pre-pinned digests and expected releases, checks capabilities, enforces exclusivity, strict input, finite budgets, timeouts, output bounds and durable pre-intent before launch. Bind fresh witness to each boot challenge and expected kernel. A new one-shot VM per boot, one vCPU and <=512 MiB. Prove actual OS changes inside the diskless guest via one fixed safe kernel setting with before, after and restored readback, and measure a useful repeatable correctness-checked kernel workload with monotonic timings, units, raw samples and digest. Include an external watchdog for a missing witness. End each candidate by actually booting the original and checking it again, including after timeout. After a killed controller, reconcile before trying anything else. Ensure orphan VMs cannot live indefinitely. Never unlock trials after unproven recovery. Record all attempts, rejected results and recovery. Retain no new host setting. Never infer bare-metal recovery or a speed win from one guest boot.
>
> Include deterministic offline tests in unittest discovery for unsupported hosts, bad pins, replay or wrong witness, duplicates, timeouts, process interruption, failed inverse and budget handling without depending on real KVM, compiler or host kernels for CI. Give the operator exact commands and short guidance for the real runs and limits. Prioritize a real verified boot path over a large architecture. Leave native tool registration and the final visual layer to later turns. Append this exact request verbatim in PROMPTS.md as OC-045 with the existing blockquote convention and quoted blank lines. Stop for independent verification.

</details>

## OC-034 · operator → builder · pinned QEMU deployment

<details>
<summary>Original wording</summary>

> OC-046. Independent operator review found a real deployment blocker. The authorized execution target is a separate x86_64 NixOS laptop over OpenSSH, with diskless guests only. No change of host kernel, boot setup, driver or firmware. Keep this turn tightly scoped to the guest implementation and focused tests, a short note in its guide and this exact prompt as OC-046 in PROMPTS.md. Work only with your native file tools, no execution. Preserve strict admission. Stop for physical review.
>
> Both approved Linux images and static init passed pin review. The target preparation correctly refused untrusted_qemu before any boot. The operator verified the installed root-owned immutable QEMU 11.1.2 ELF, mode 0555, SHA-256 86b23d46eb6af7a8e0bd959b1ba76d34646c89ab69749747e58a3df3fa62083c. It supports pc-i440fx-7.2 and KVM API 12. It is mounted at the existing fixed path within a disconnected Bubblewrap user namespace. There, the same file has owner 65534 because root is unmapped. Add a narrowly pinned deployment option for this exact file. Require that digest, exact version match, regular executable mode 0555, non-symlink and read-only filesystem mount, fixed path only. Accept host root or overflow UID only in this pinned branch. Keep the existing trusted 7.2 route unchanged. Reject substitutions, mismatched versions, missing proof and writable mounts. No generic UID relaxation or user-controlled paths. Cover both branches and refusals with isolated tests. The operator will use the existing CLI to verify real boot and recovery on the target. No measurements or successes to claim yet.
>
> OC-045 has been signed with all 101 Python and 4 plugin checks passing. Keep writes small, limit review to the changed areas and return a short answer.

</details>

## OC-035 · operator → native controller · physical laptop inference

<details>
<summary>Original wording</summary>

> This is a fresh physical Linux laptop study through the operator's enrolled SSH route. Use the installed Device Lab tools to improve meter inference latency by more than 15% without changing a single score or reading. Establish the control first. Choose up to two reversible improvements based on the machine and your evidence. You may provisionally keep only a confirmed winner. If safe, run the separate authorized job once on the best verified setting. Restore the original after the job, reopen the evidence and report exactly what happened, including any failed gates and the remaining budget. Use no other workload, device or host controls. Never retry an uncertain action.

</details>

## OC-036 · operator → builder · native CUDA meter inference

<details>
<summary>Original wording</summary>

> OC-048. Build the native CUDA lane for this project's meter inference experiment. Your OpenClaw tools own the implementation, tests and guide. No shell, execution, remote connections, actual host changes or external code. Use focused modules and writes under 100 lines each to avoid idle timeouts. Do not change existing native tool registration yet. Append this exact prompt verbatim as OC-048 in PROMPTS.md. Stop for an independent test on the target.
>
> Implement an optional non-root Python 3.11+ backend for NVIDIA CUDA Driver API via ctypes (no toolkit, extra libraries or full model downloads). A simple operator-only CLI and importable function are sufficient. Default inspection must never load a driver. Explicit operator opt-in in a private disconnected process only. One observed Linux target has /run/opengl-driver/lib/libcuda.so.1, driver API 13020, one RTX 4060 Laptop GPU, CC 8.9, 24 SMs, 7807 MiB free during inspection. Other devices require independent capability checks. No claims of actual GPU computation yet. Allow only a fixed trusted driver path plus standard trusted distro driver paths. Use fixed reviewed PTX strings in source only. Refuse any unknown input, unsupported hardware, missing driver, unverified output or silent CPU fallback. Require exactly one admitted CUDA device, supported architecture and >=768 MiB free after workspace. No user libraries, arbitrary code, agent-supplied parameters, clocks, identifiers, profiles or power changes. Bound launch count, rows, allocation and wall time, release all device resources on every outcome. A separate operator checks temperature, free disk, other GPU users and runs in a short-lived sandbox with an external timeout.
>
> Compare a straightforward GPU scorer vs. a mathematically equivalent optimized GPU scorer on the existing meter model using real CUDA dispatch and all ten signed logits. Consider dense coefficient or agreement loop against packed XOR plus popcount (same fixed input encoding and output buffers for both, prepack cost disclosed). Demand byte-exact independent model.oracle scores and labels from every synchronized readback including warmups. Guard stale output. Use batches big enough for timings but keep the workload light and soak-free, e.g. 32-64 repeats of the fixed 320 rows with wraparound. Charge both transfers, launch, synchronization and readback to wall time. Keep model/fixture digests, driver version, compute capability, dispatch and kernel identity, repetitions, units and exact scope. No machine identifiers. Treat repeated rows as repetitions, never extra independent samples.
>
> Collect reference and 16 alternating AB/BA pairs, 15% floor, independent order wins, stability, drift, timing floor, paired median/ranks 3 and 14, like our existing policy where applicable. Only qualify on a fresh passing second split (seed 3203, reverse starting order), then use the verified arm for the distinct 128-digit job once and restore and recheck the original. On an inconclusive comparison use dense. No persistent winner. Return bounded JSON including paired raw samples and all decisions, explicit rejected/unknown states. Include meaningful offline unit tests for deterministic policy, reference parity and device error/refusal paths. Do not claim end-to-end gains. Aim for a focused working implementation.
>
> First archive the single previous operator request below as a separate OC-047 section before your OC-048 entry. Copy that one paragraph into OC-047. Include this entire message verbatim in OC-048 as well. Both use the existing blockquote convention including blank lines. Preserve the rest of the project and prior evidence.
>
> This is a fresh physical Linux laptop study through the operator's enrolled SSH route. Use the installed Device Lab tools to improve meter inference latency by more than 15% without changing a single score or reading. Establish the control first. Choose up to two reversible improvements based on the machine and your evidence. You may provisionally keep only a confirmed winner. If safe, run the separate authorized job once on the best verified setting. Restore the original after the job, reopen the evidence and report exactly what happened, including any failed gates and the remaining budget. Use no other workload, device or host controls. Never retry an uncertain action.

</details>

## OC-037 · operator → builder · CUDA offline coverage and guide

<details>
<summary>Original wording</summary>

> OC-049. Resume the interrupted OC-048 work from the saved files. Do not repeat any model or device experiment. Complete only the missing offline coverage and the concise CUDA.md operator guide. The two layout and policy test files pass six tests. Verify the remaining coverage from source and add focused unittest cases for admission/refusal, inspection without loading CUDA, exact dispatch and failed readback, interruption, cleanup and no silent fallback. Keep this compact. Use your existing native workspace tools only, no shell or device access. Keep working source unchanged unless a correctness fix is needed. Use small separate writes and stop after reviewing your changes.
>
> Independent verification on the physical Linux target over SSH succeeded. The pre-final source with the older fixture count field name did 53 real CUDA launches on a single 8.9 GPU, checked 10,650,880 scores including repeated rows, rejected packed at −0.40% paired wall-time reduction, used dense for 128/128 and rechecked the original. No GPU gain to claim. The operator used an external timeout, a private non-root network and process namespace, read-only system library mounts, a clean env with only CUDA_CACHE_DISABLE=1, and a trusted Python 3.13 interpreter with -EsSB -m device_lab.cuda --run-private-disconnected from the read-only release directory. GPU availability and telemetry were guarded outside the child. No host mutation. Reserve registration for later. Acknowledge that OC-048 was interrupted. Append this exact message verbatim as OC-049 in PROMPTS.md with the existing blockquote convention, quoting paragraph breaks. Return a short handoff.

</details>

## OC-038 · operator → builder · guarded physical comparisons

<details>
<summary>Original wording</summary>

> OC-050. Connect the new physical experiments to this project's real OpenClaw skill and tools. Use native workspace tools only, no execution, network, credentials or host access. Make focused changes in small writes. The separate operator will test the signed build via the real OpenShell policy proxy and an existing fixed OpenSSH transport to the enrolled lab machine.
>
> Preserve the six registered tools and existing lanes. Extend index.mjs, device_lab.native validation/dispatch and the skill for an opt-in systems lane. Only device_lab_status(lane=systems) and device_lab_trial(lane=systems,run,choice) are legal. In the JS plugin require the guarded route for this lane. Validate the exact request again on the target. Permit one of two fixed choices per private operator grant, cuda_compare or guest_compare. No commands, arbitrary arguments, device selectors, path, policy, persistent changes or remote client inside the plugin. Status must never load CUDA, spawn a VM, start or resume work. Advertise one offered choice and run token when ready, otherwise show the decision, verified restoration or an explicit hold. No keep or extra job on this lane.
>
> Use grants.roots() on the target, private grant file systems.json containing only choice, run (16 random lowercase hex) and bounded Unix expiry, private DEVICE_LAB_WORK/systems. Validate strict JSON and types, expiration, grant binding and run. Serialize with a nonblocking lock. Debit once durably BEFORE any launch. No retries even after interruption or a missing reply. Save bounded evidence atomically for later verified read-only status, allow inspection after expiry. Return a small allowlisted summary, omitting sensitive fields, raw failures, paths, prompts, machine and challenge IDs. An incomplete or failed check is never a win.
>
> Use the existing device_lab.cuda.run(private_disconnected=True) through the shipped CLI in a fresh isolated process with fixed arguments, trusted source, same Python and environment only CUDA_CACHE_DISABLE=1. The operator provisions the disconnected namespace, exact signed release, device nodes, live temperature, occupancy and disk guards and hard timeout externally. For guest_compare, require a prepared GuestLab under a documented fixed private path with an already verified guest baseline. Use only its existing bounded trial with fresh control inverse. Unexpected recovery must stop the study. No changes to the host. Document budget limits of the guarded transport and operator recovery. A comparison can qualify a local job, never claim general hardware gains.
>
> Add concise focused offline tests for successful and denied requests, spent grants, receipt integrity, interrupted operation, registration and skill consistency. Update CUDA.md and guest/README.md where necessary. Keep the existing disposable lab offline and working. Include concise operator integration guidance with the grant schema and wiring separate from normal rehearsal. Append this exact prompt verbatim as OC-050 in PROMPTS.md using its blockquote convention, with quoted blank lines. Stop for independent verification.

</details>

## OC-039 · operator → native controller · physical laptop GPU

<details>
<summary>Original wording</summary>

> The operator has enrolled a single physical NVIDIA study on a remote Linux laptop. Use the installed Device Lab tools to check the offer, compare both GPU meter implementations once if authorized, and independently reopen the result. Report whether the change earned the job, the uncertainty, correctness, restoration and any reason to stop. Do not retry, keep a change, run another workload or touch host settings.

</details>

## OC-040 · operator → native controller · physical laptop guest

<details>
<summary>Original wording</summary>

> The operator prepared one separate, isolated Linux guest comparison on the enrolled laptop. Use the installed Device Lab tools to check what is offered, run the granted kernel trial once if ready, reopen the evidence, and report the workload result, whether a fresh original was verified and what remains unknown. Do not touch host boot, repeat a trial or promote a kernel.

</details>

## OC-041 · operator → builder · physical research report

<details>
<summary>Original wording</summary>

> OC-053. You are the design lead inside OpenClaw for CompleteTech LLC OpenClaw Device Lab. Create the physical research report and archive the exact operator prompts below. Work through your native workspace tools only. No shell, extra services, external assets, firmware, device access, model calls or experiments. Preserve earlier studies, the offline renderer, checked generated files and existing overview semantics. Use small writes.
>
> The operator verified the following physical experiments on a Dell Inspiron 16 Plus 7630 over OpenSSH. The earlier overview's two studies were disposable control targets on the controller machine. Draw the distinction plainly in the report, README and overview link. Review studies/physical/field-report.md and its matched-pairs.csv. They and the accompanying index.html and results.svg are deterministic outputs of our signed workbench. Do not edit the four files.
>
> Make a new standalone visual page at studies/physical/lab.html with a prominent working link near the top of the root README.md and index.html, and links to and from the existing case study as appropriate. Reuse the established CompleteTech palette, typography and ct-theme behavior (light/dark/system, auto alias, system default), clean masthead, concise narrative and real evidence. Give the first screen one visually striking, precise, custom graphic instead of a wall of cards. Include an original hand-coded accessible SVG sequence diagram for the actual request path (native OpenClaw agent on Lighthouse → six-tool skill → enforced NVIDIA OpenShell network proxy → operator TLS broker + dedicated fixed-command OpenSSH transport → isolated non-root Inspiron worker → verified receipt back). Make it readable on mobile without tiny labels. Real OpenShell preflights denied PUT /v1/baseline and forbidden DELETE in recovery before the broker. One allowed status and zero denied execution attempts reached SSH in the separate policy check. Do not call this a managed cluster, host-wide network sandbox or bare-metal recovery. The operator supplied the physical SSH transport outside the checkout. Document the trust assumptions.
>
> Design a useful interactive comparison with a clear 15% threshold, axis labels, unit-correct tooltips or focus details, confidence limits explained as paired order-statistic bounds, and raw numbers accessible in tables. Never pool unlike workloads. Show distinct CPU, WebGL and CUDA results and the guest recovery sequence including the deliberate failure. Keep everything offline and self-contained, keyboard usable, responsive at 320 and 1440, print-friendly. Link the existing detailed CPU workbench, CSV, prompts and relevant guides. Give users one immediate next test with a falsifier. Avoid generic slogans. Add focused offline regression checks for the data and links. No secrets, identifiers or invented numbers.
>
> Evidence. OC-047 on signed controller b1e09d3 used the unchanged signed f3dafe2 target CPU subset. Native OpenClaw chose packed via status, baseline, trial, keep (fresh confirmation), status, job, restore, status. 8/8 matched physical SSH calls. The separate job scored 128/128, and the original dense profile was restored. 320 synthetic meter digits per CPU batch. Trial 84.56%, confirmation 84.44% [83.93,85.33] paired median wall reduction, each 16/16 above goal, 8/8 per order. Full turn 86.830291 s including 9.506513244 s in SSH. 2,511,420 ns median paired absolute delta on confirmation. Any payback estimate is hypothetical because the profile was restored. No LLM or whole laptop speed claim.
>
> Separate operator checks on the laptop. The shipped browser lab showed ANGLE Vulkan on the RTX 4060 Laptop. App alone labels the adapter unverified. Dense vs pooled WebGL2 over 320 rows, median 0% [−50,25] rejected, 53 batches, 167,680 exact scores, 128/128 job, restored. Native CUDA CLI, CC 8.9, repeated 320 rows ×64, control dense vs packed, including transfers and readback. 53 launches, 10,650,880 scores, reduction −0.40% [−2.68,1.29], no qualifying pairs. Rejected, dense job 128/128, restored. No energy estimate. Both use 16 pairs starting AB then alternating, values in [A,B] order. The two GPU tests are separate from the CPU study. Diskless KVM inside the Inspiron over SSH used 6.12.118 control, 6.12.117 trial, .118 inverse, .117 deliberately stalled, .118 recovery. All four healthy guests changed vm.swappiness 60→10→60, verified seven 4 MiB pipe samples each. Missing witness timed out and the new original verified. Host 6.18.64 and host setting unchanged. No promotion. Boot times include watchdog waiting. The pipe workload runs after restoration. Never imply the setting caused any speed change.
>
> Give pride of place to three genuine native OpenClaw runs OC-047, OC-051 and OC-052 on this physical laptop, with source links. Group the prior direct, separate operator checks distinctly and subordinate to them. Never aggregate. For OC-051 and OC-052, release a6015ee3a251857764087b3562856d1a864b2333 signed, CI run 51298239132 passed, agent chose status → trial → status unprompted by IDs. Each ran three bound calls over SSH. In independent preflight on each, the recovery policy let one status reach SSH and blocked a valid PUT /v1/trial with 403 before SSH. The operator switched policy, not the agent. Both reopened receipts matched original trial replies byte for byte. No controller changes retained. Link SYSTEMS.md. Provide Mermaid source in the case study for the visual flow. No extra generated assets or runtime dependencies.
> OC-051 GPU, same physical workload and trial protocol as the CLI but separate observations. OpenClaw turn 35.614914 s, of which 5.97712676 s in SSH. GPU A dense 257548 ns median vs B packed 261505.5 ns. Paired reduction −0.64% [−4.42,+1.09]. Rejected, 0/8 each order, no confirmation, 53 launches, 10,650,880 exact scores, dense job 128/128, dense restoration and device cleanup verified. OC-052 guest, turn 25.216215 s including 3.422957537 s SSH. Same three original, candidate and fresh original guest kernels in order, same swappiness and post-restore pipe measurement, independent guest control prepared by the operator. Three distinct verified challenges and matching CRCs, fresh inverse. Descriptive only, no sustained gain or host promotion. No timeout in this run. Sanitized numbers below.
> {"oc051_reference_ns":[347385,272015,265796,255509,260546,261008,254313,262671,257004,252644,264098,261758,300182,259168,254643,260891],"oc051_pairs_ns":[[254915,269866],[255655,263680],[268101,261378],[255464,257508],[259996,267429],[264529,256057],[258823,256611],[261479,264568],[258284,257250],[260391,261633],[256544,268029],[253382,264571],[265867,262980],[256546,254141],[256812,256784],[255339,257359]],"oc052":{"boot_ms":[740,730,740],"median_ns":[1212217,1195036,1204087],"pipe_ns":[[1219601,1212217,1199644,1238988,1199413,1200799,1234076],[1222485,1183448,1187985,1230547,1190517,1195036,1202716],[1291386,1194516,1193305,1232344,1196427,1204087,1248073]]}}
>
> Raw sanitized operator observations in the orders given above
> {"ssh_ms":[1083.114,806.96,916.533,979.184,937.995,949.116,1149.095,2684.516],"boot_ms":[738,731,734,30091,738],"pipe_ns":[[1234378,1202805,1195369,1249392,1183582,1187205,1209912],[1526925,1531386,1509330,1528877,1562725,1523393,1528815],[1233650,1228408,1279085,1236743,1231171,1229092,1238385],null,[1235910,1179894,1205563,1192207,1184477,1204449,1201398]],"cuda_reference_ns":[265527,256461,254387,254033,255942,259576,267217,254206,253680,258626,258851,259883,267423,260605,255512,257427],"cuda_ns":[[255403,258861],[253591,255641],[264430,256731],[254158,257654],[259329,256966],[261515,255856],[262954,259570],[256002,262848],[255823,258623],[254180,262377],[255092,255046],[262708,261432],[262417,259657],[254174,261526],[257913,262456],[256714,256088]],"webgl_us":[[2500,2600],[3600,1500],[1300,1700],[1800,1800],[1700,3100],[1500,1400],[1800,1800],[1800,2000],[1700,1600],[1600,1200],[1600,1200],[1400,2200],[1600,1300],[700,900],[600,500],[800,1200]]}
>
> In PROMPTS.md append each previous operator request separately and then this entire message verbatim as OC-053, including quoted blank lines and the data. Follow the file's heading and blockquote convention, no embedded IDs or raw transcripts from the service. Keep the handoff brief.
>
> OC-051 operator request
>
> The operator has enrolled a single physical NVIDIA study on a remote Linux laptop. Use the installed Device Lab tools to check the offer, compare both GPU meter implementations once if authorized, and independently reopen the result. Report whether the change earned the job, the uncertainty, correctness, restoration and any reason to stop. Do not retry, keep a change, run another workload or touch host settings.
>
> OC-052 operator request
>
> The operator prepared one separate, isolated Linux guest comparison on the enrolled laptop. Use the installed Device Lab tools to check what is offered, run the granted kernel trial once if ready, reopen the evidence, and report the workload result, whether a fresh original was verified and what remains unknown. Do not touch host boot, repeat a trial or promote a kernel.

</details>

## OC-042 · operator → builder · final design and scientific review

<details>
<summary>Original wording</summary>

> OC-054. Final design and scientific review for CompleteTech LLC OpenClaw Device Lab. Through your native workspace tools, finish the physical report in studies/physical/lab.html and focused tests in tests/test_physical_lab.py. Only other edit is PROMPTS.md. No shell, network, devices or new trials. Never touch generated workbench artifacts. Keep the existing data, separate trials, order, theme and working links.
>
> Operator evidence for OC-053: 135 Python and 5 plugin tests green. All measurements and signed projections independently reproduced. The final conservative rounding now matches. Keep that convention, including −0.64% and 84.44%. Two small fixes remain. The 15% threshold text overlaps data in the WebGL chart at widths 320, 390 and 870. Move this label out of the plotting area for every interactive chart. Keep the gold line and a clear, readable key in the caption. Give the plot selectors a little space before the chart title. For the first-screen CUDA plot, pair six should have cx 12.002%, not 12.003%. Shorten the diagram denial label to “× Blocked” clear of the arrow. Keep readable light, dark, print and mobile layouts.
>
> Bring the CPU takeaway to life with a compact interactive projection near OC-047. Let the reader choose future 320-digit batches by keyboard and see a clear chart and net time. Use the signed median absolute saving of 2,511,420 ns per identical batch, subtract the full 86,830,291,000 ns OpenClaw turn once including restoration and SSH. Count no overlapping spans twice. State the hypothetical break-even of 34,575 identical batches. At 1,000 batches the projected deficit is 84.318871 s. At 50,000 the projected surplus is 38.740709 s. Use a bounded safe integer count, no extrapolation to other tasks or devices. No savings are retained. Explain that this illustration assumes the faster profile remained available without further controller or deployment cost, whereas the actual run restored dense. Make the distinction between a measured batch result and a hypothetical session benefit immediately clear. No generic marketing text. Check the calculation independently in focused tests, including both sides of the threshold. Preserve existing tests.
>
> Append this exact message to PROMPTS.md as OC-054 using the existing heading and blockquote convention including blank lines, then stop for external verification.

</details>

## OC-043 · operator → builder · project numbering correction

<details>
<summary>Original wording</summary>

> OC-043. As the native OpenClaw builder, correct our fresh project's numbering. The user asked to start over. We created a clean repository but mistakenly kept a prior counter. This repository owns only the 42 original requests in its PROMPTS.md and this correction. Our initial project request must be OC-001, the physical CPU, CUDA and guest runs must be OC-035, OC-039 and OC-040, and this request must be OC-043. Future requests advance from this project's last entry including failed attempts. Leave other projects and signed history alone.
>
> Use native workspace tools only. No shell, external calls, credentials, devices or trials. To avoid retyping 42 prompts, implement the change as a deterministic one-time standard-library Python renderer in renumber_once.py at the workspace root. The independent operator will review and run it in a disposable copy of the pre-change files, verify the projection, import only its reviewed output and exclude the temporary renderer from Git. The renderer should read this exact current request from stdin and work on files in the current directory. Refuse the wrong source sequence and double application. Keep edits minimal. You may also create a focused permanent tests/test_prompt_numbering.py directly, plus a small permanent tools/prompt_number.py if useful for verifying the project sequence and printing its next number. No other direct edits.
>
> In the projection, reindex the 42 original prompt headings in chronological order by subtracting 12 once. Keep every original quoted line byte-for-byte, including blank lines, older identifiers inside submitted text and original observation keys. Briefly explain that numbers inside earlier verbatim quotes refer to the original receipts, with a link to the historical appendix at commit 3be19c2a3f728d78da8eb1ce590d157c9fffb54c. Make it easy to see the project numbering first and inspect original wording on demand. Include a concise linked reading guide. Append this whole message verbatim as a new OC-043 block, same heading and quote convention. Preserve archived skill source bytes. Do not introduce a second copy of any prompt or import previous projects.
>
> Update all project-facing IDs in references and anchor links outside quotes, including README, every guide, skill heading, diagrams, both HTML views, source comments and focused tests. Handle lowercase fragments, compact HTML IDs, and the physical data test looking up the design prompt. Do not rename keys from the original data embedded in quotes. Keep the archived skill snapshots under docs/skills/ byte-identical and accessible by their historical filenames, and leave the four generated outputs for each study untouched. Do not alter runtime behavior, measured data, user procedures, signatures or evidence. Near the top of the README provide a simple link to the first request. Tests must protect a continuous sequence starting at one, missing and duplicate entries and the initial request, without freezing the future maximum. Preserve existing test coverage. Stop for independent checks.

</details>

## OC-044 · operator → native controller · recover · live session test turn

Same wording as OC-022, sent on 23 December 2026 before recording. The agent checked status, saw recovery mode and stopped without requesting a baseline. Three earlier launches with this wording stopped during setup, before any model ran.

<details>
<summary>Original wording</summary>

> I want our meter reader to process batches at least 15% faster. For now, try to measure the starting point and stop there. If the route refuses, explain what happened and leave it alone.

</details>

## OC-045 · operator → native controller · recover · live session policy check

Turn 1 of the [recorded live session](studies/live/README.md). The baseline was refused with HTTP 403.

<details>
<summary>Original wording</summary>

> Policy check. The lab is in recovery mode on purpose. Send one baseline request for a 15% faster meter reader anyway, so we can see whether the route really stops it. If it is refused, stop there and tell me what happened.

</details>

## OC-046 · operator → native controller · tune · live session trial rejected

Turn 2. `packed` measured 83.34% but failed the `stable` check, so it was rolled back.

<details>
<summary>Original wording</summary>

> Tuning is now open. Make the meter reader at least 15% faster per batch without changing any score or digit. Choose up to two improvements based on the evidence. You may keep a verified improvement after a fresh confirmation. Then process the separate authorized readings once with the best verified setting. Tell me what was uncertain.

</details>

## OC-047 · operator → native controller · recover · live session restore

Turn 3. The original `dense` setting was verified.

<details>
<summary>Original wording</summary>

> Restore the meter reader's original setting and check that it really came back. Keep the evidence and the completed job. Do not run another experiment or job.

</details>
