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

[Native decision skill revision 2](docs/skills/OC-014.md) and [authored examples EX-01–EX-05](NATIVE.md#numbered-example-prompts). The examples became operator submissions OC-016 through OC-020, in order, as confirmed in OC-021. Preserve this revision before any future replacement.

## OC-015 · operator → builder · M2 correction

> OC-015. M2 review returned for correction. The real isolated OpenClaw 2026.12.17 gateway loaded all six tools and the skill. Initial checks passed 25 Python and three Node tests. A below-floor baseline and keep without trial were refused. Independent tests found two release blockers.
>
> 1. The raw bridge accepted {"lane":"cpu","action":"status","action":"baseline","min_pct":20} and created a database. Reject duplicate keys at raw request and grant parsing, and malformed input before effects. Add regression tests for no mutation.
> 2. A real gateway job produced a correct archive, but the next status omitted it. Persist job intent and a digest-bound outcome, make retry after uncertain publication safe, and test interrupted publication and recovery. Avoid pretending an incomplete job succeeded. Keep output private. Preserve the six-tool interface.
>
> Correct these in OpenClaw with tests and update the prompt appendix exactly. Leave the rest of the milestone stable. Clarify that an approved native OpenAI controller can be tested separately from disconnected tests, with only synthetic data and the six tools. No connections, real workloads, network, credentials, or shell access in this authoring turn. Stop for independent review. Keep this correction compact.

Outcome: correction independently rechecked per OC-021. No new skill revision.

## OC-016 · operator → native controller · EX-01

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

## OC-017 · operator → native controller · EX-02

> In a new turn, check which compression setting survived. Use it on my authorized job without tuning it again.

## OC-018 · operator → native controller · EX-03

> Restore my original compression setting and prove the change was undone.

## OC-019 · operator → native controller · EX-04

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

## OC-020 · operator → native controller · EX-05

> Undo any retained report index and verify the original report state.

## OC-021 · operator → builder · evidence checkpoint

> OC-021. Before your confinement milestone, publishable evidence needs a review checkpoint. Inside OpenClaw, create a concise reproducibility report, update the numbered prompt appendix and technical status, and add a minimal read-only GitHub Actions test workflow. Use your native progress_card. Keep presentation separate. Do not execute, publish, call another service or change the host.
>
> I verified signed release 7eadcb66dab85e9fd893310be6ea83c28d2c6675. All 30 Python and 3 Node tests passed, no skips. The malformed duplicate request and grant left no database. After SIGKILL at output rename the archive was reconciled and retry left it untouched. Your exact five examples in NATIVE.md were submitted unchanged, one at a time after independent checks, as OC-016 through OC-020 respectively. Include each exact example as a numbered operator prompt, plus this request. They used fresh native OpenClaw 2026.12.17 with OpenAI GPT-6.3 Astra Max, the reviewed skill as bootstrap, six lab tools only, a private non-root Linux sandbox, synthetic inputs and real CPU timings. No OpenShell or SSH in this exercise.
>
> OC-016 made 10 calls. One to two workers confirmed 19.071 to 10.296 ms, then two to three confirmed 9.921 to 7.596 ms. All four comparisons won 12/12 pairs each. The distinct job decoded byte-exact with GNU gzip. OC-017 used status and job after gateway restart. Three workers persisted, prior output reused without a new timing. OC-018 status, restore, status returned one worker with original fingerprint. OC-019 used six calls and chose cover. Query confirmation 1.422502 to 0.059690 ms, or 0.086083 ms including construction over 1,000 reads. Trial and confirm both 12/12, independent CSV counts matched. OC-020 restored the original index-free state in three calls. Both outputs remained intact. No whole-device claims.
>
> CI should run offline Python and Node tests on Linux as non-root, with no secrets, persisting no credentials. Verified current action refs for checkout v6 and setup-node v6 are d23441a48e516b6c34aea4fa41551a30e30af803 and 249970729cb0ef3589644e2896645e5dc5ba9c38. Keep this checkpoint short. Stop for review.

## OC-022 · operator → builder · confinement and isolated SSH

> OC-022. The signed evidence checkpoint passed GitHub Actions. Proceed with your confinement and isolated SSH milestones in one connected, testable slice. OpenClaw must do useful tuning through the boundary, not a policy demonstration beside the work. The real operator should see the same six tools. Give us an opt-in, fail-closed way to run them through actual NVIDIA OpenShell policy and a pinned, forced-command SSH connection to a disposable non-root target. A denied change must never reach the target. Show authentic allow, deny and allowed recovery without silently falling back to local execution. Keep the private local workflow working. Choose the architecture, tests and order. Aim for a small running proof. Use independent code, no prototype copy.
>
> Verifier capabilities: isolated Linux namespace with loopback only, Node 24, Python 3.11, OpenSSL, AsyncSSH 2.25.0 available under /opt/deps/ssh/lib/python3.11/site-packages. No Docker or cluster. NVIDIA openshell-supervisor 0.1.13 and sandbox-policy.rego staged read-only at /opt/deps/openshell, SHA-256 respectively 833944b7c15cb54944f75fd3c5cc3cbbd8e50470cbd5ae4102ec635fb5c3f6d7 and 5b56c2c5108e6bf7d96f9e91ef2973a17e35c440643f074946e560647d4124ef. Its real --role network-proxy accepts --policy-rules, --policy-data, --listen, --additional-ca-bundle and --upstream-proxy. A local CONNECT origin can serve trusted TLS for a reserved .test name. Its CA appears under TMPDIR/openshell-supervisor-*/openshell-ca.pem. Version 1 network_policies support named endpoints with host, port, enforcement enforce, protocol rest and rules of allow method/path. A protected POST or GET and forbidden method to the same service can prove enforcement. Be precise about the trust boundary, including any remaining bypasses, without claiming a managed cluster.
>
> You can produce files and tests only. The verifier runs them. Keep live hosts, real SSH accounts, secrets, provider state, privileged commands and networks out. Only synthetic jobs, throwaway keys, loopback and temporary volumes. Provide numbered operator instructions and a real end-to-end offline test, distinguish missing prerequisites from success, and preserve prior prompt history. Log this prompt exactly. No need to redesign visuals or automate publishing. Use short tool batches and stop for review.

### Interruption and first verification · not an operator prompt

The operator confirmed a host memory interruption killed the service during OC-022. The service restarted with no active run. Authenticated SSH status and the missing-descriptor refusal passed independent checks. The first supervisor integration failed: the upstream CONNECT used an IP address, not the required hostname. Saved work was retained. No end-to-end pass is claimed.

## OC-023 · operator → builder · resume the boundary proof

> OC-023. Resume OC-022 after a verified host memory interruption. The service was killed and restarted. No prior run is active. Preserve completed work, record the interruption and this exact operator prompt in the appendix. Review the actual workspace state. Complete the missing exercise, tests, documentation and remaining review steps for the same scoped proof. No new features beyond that.
>
> Independent tests of your saved files confirmed an authenticated status call through the SSH target, and no local fallback when the descriptor is missing. The initial real supervisor test failed. With no DNS in this loopback-only namespace a private hosts fixture is required. The verifier now mounts 192.0.2.24 device-lab.test in the sandbox hosts file only. This is a reserved documentation address and no external interface exists. The actual upstream CONNECT authority arrived as 192.0.2.24:443 and was refused at lab_boundary/origin.py line 76 because your fixed broker expects device-lab.test:443. The installed supervisor's help supports --upstream-proxy-connect-by-hostname. Correct the integration while preserving exact authority validation, peer checks, TLS and all denial gates. Document the hosts fixture. Never change the real hosts file. The verifier will run the proof and return results.
>
> Continue only in OpenClaw with native tools, the existing six contracts and previous constraints. Use short batches and stop for review.

Follow-up: the operator accepted the corrected boundary, then submitted the four prompts below in a separate native session. See the [release evidence and decisions](REPRODUCIBILITY.md#native-operator-session).

## OC-024 · operator → native controller · recover · baseline denied

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

## OC-025 · operator → native controller · tune · report trial rolled back

> Reduce the warm latency of my granted recurring ticket report by at least 20%. Keep only a verified improvement within the storage budget and produce the private report.

## OC-026 · operator → native controller · tune · compression

> Make my private batch compression jobs at least 15% faster on this computer. You may keep a verified improvement, look for one further gain if the evidence warrants it, and compress the separate authorized job. Tell me what you chose and why, and stop if the evidence is noisy.

## OC-027 · operator → native controller · recover · restore

> Restore my original compression setting and prove the change was undone.

## OC-028 · operator → builder · accepted boundary evidence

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

## OC-029 · operator → builder · GitHub operations metadata

> OC-029. The signed documentation milestone 6d73175 passed Actions 51255567011. All sixteen prompts matched, forty local links resolved and the verifier rendered your Mermaid in headless Chromium. Finish GitHub operations metadata for this project in OpenClaw. Leave the visual design and README alone for the separate design pass.
>
> The operator ran the GitHub Showcase skill. The suggested About sentence failed its V1 check because Tune is outside its verb list. Create a small declarative .github/device-lab.json for the release writer, with only description, topics and labels fields. Choose a precise imperative one-sentence description beginning with Run, Test, Automate or Validate, ending with a period, no more than 120 characters. Match the actual tools, verification and scope. No dashes, hype or version numbers. Choose eight useful lowercase GitHub topics total, including completetech, plugin and python. Choose the other five from the actual technologies and domain.
>
> The operator handles the 23 standard CompleteTech labels covering type, resolution, priority, status, dependencies and onboarding. Supply about 20 to 28 additional project-specific labels in your JSON as an array of objects with name, color and description. Use lowercase namespace:slug names up to 40 characters, six hex digits without a hash and actionable descriptions up to 100 characters. Cover ownership, lanes, policy, SSH, correctness, evidence class, recovery and supported runtime where useful. Use area in 5319e7, evidence in 001f3f, runtime in 005add and other purposeful categories from the same palette. Avoid overlaps or unimplemented capabilities.
>
> Add two practical issue forms under .github/ISSUE_TEMPLATE/ for reporting a reproducible failure and requesting a bounded workload experiment. Label both with status:needs-triage only. Use valid GitHub form schemas. Ask for minimal sanitized evidence and synthetic reproduction. Do not solicit real logs, secrets, addresses, hardware IDs or private inputs. Keep this narrow. Do not create automation or change executable code. Record this exact operator prompt in PROMPTS.md. Stop for review. The authorized publication process alone can apply your metadata to the private repository.

## OC-030 · operator → builder · README design pass

> OC-030. Within this native OpenClaw session, lead the CompleteTech LLC design pass for the new OpenClaw Device Lab repository. Only use your workspace tools. Read the current README, REPRODUCIBILITY.md, NATIVE.md and BOUNDARY.md. The operator will check the result, run the deterministic GitHub Showcase renderer and handle publication privately. Do not run commands, contact a host, publish or alter executable files, tool permissions, workflows or settings.
>
> Make the README a polished, easy-to-scan engineering story for a developer or judge. Start with one actual plain-language operator request and show who chose the calls, what got faster, where the policy stopped a valid request, why an apparently faster index was rejected, and how we know we restored the original. Keep evidence and exact scopes honest. Use the two fresh confirmation comparisons separately. Never imply a laptop, overall agent speedup, a managed cluster, production isolation or a public submission. Give a short, usable path into the real native workflow and separate model-free test. Preserve the detailed standalone CLI instructions and working anchors, particularly "Who decided what" and "What the verifier should recompute". Preserve exact numbered prompt history. Use concise plain English. Do not add badges for unverified claims, marketing slogans or licensing.
>
> For private GitHub Showcase variant C use a single H1 OpenClaw Device Lab and the actual H2 headings About, Install, Quick Start, Usage and Notes with real content, including the true install prerequisites. Keep the current lab guide accessible without dominating the opening. Avoid an npm install step. Leave hero, top navigation, badge row, managed description, credit and footer to the approved renderer. Recommend three concise, factual banner chips in your reply. First brand mention CompleteTech LLC.
>
> Create a beautiful dark-only technical illustration in docs/images/decision-path.svg. Reinterpret the existing Mermaid sequence as a precisely typeset editorial graphic. Show which actions crossed the boundary, distinguish evidence from a refused action, and make rollback easy to follow. Choose a distinctive layout with restrained linework and generous space, strong typographic hierarchy and short legible labels at README width. Use the locked palette ink #0F172A, navy #001F3F, sky #00A7FD, azure #0081ED, royal #005ADD, gold #FFC300, white #F8FAFC, system sans and mono fallbacks. Use a viewBox, opaque background, title and description. No logos, external dependencies, filters, foreignObject or scripts. Embed once with useful alt text and keep the editable Mermaid in a collapsed detail. No need to repeat every number on the diagram.
>
> Log this exact full operator request verbatim under a new OC-030 H2 in PROMPTS.md using the existing blockquote convention, including blank lines. Identify the design provider only if observable. Record no private values or hidden instructions. Stop for visual and factual review.

Design model, as reported by the session runtime: `openrouter/anthropic/claude-sonnet-5.6`. Visual and factual review pending.

## OC-031 · operator → builder · visual and navigation fixes

> OC-031. Review pass in the same OpenClaw design session. The verifier confirmed OC-030, matched the prompt and timings, resolved 54 links and rendered Mermaid and your SVG. Finish the visual and navigation fixes below. Keep this a documentation-only change, no settings, commands or publishing.
>
> 1. In the rendered decision-path.svg the headings read like OpenShellSSH target. The subtitles also nearly touch. Separate these column labels by at least 32 viewBox units. Keep the association with the policy stripe clear. The word undone grazes the vertical worker line and the heading kept earlier is vague. Fix those too. Preserve the measurements and accurate role separation. Use the actual rendered width of the text, not just the anchor point.
>
> 2. Give this new project its own original, small, recognizable repository icon source in assets/device-lab-icon.svg. This is a technical pictogram, not a company mark or a copy of the OpenClaw mascot. A clean bold laptop silhouette and a pincer gripping a single gold square can convey control of a device. Use only solid royal #005ADD ink and one small deep gold #A87C00 accent. Transparent, no background, text, filters, logos, scripts, external content or brand assets. Compose for legibility at 48px on a light card. Use a square 1024 viewBox and width/height, substantial simple silhouettes, broad negative spaces and safe margins. The operator will rasterize your SVG and run the approved Showcase normalizer and renderer. Use banner chips Six native tools, OpenShell + SSH and Verified restore.
>
> 3. The GitHub Showcase preview has dead default organization links. Provide short, practical CONTRIBUTING.md and SECURITY.md at the repository root. Link the two actual issue forms and the offline check steps in the contribution note. Explain the trust boundaries and how to report security concerns privately to the maintainers through an existing trusted channel. No invented contact, policies, licenses, guarantees, deadlines or suggestion of an enabled GitHub reporting feature. In README move the opening explanation under About and make room for the approved renderer between the title and About. Put H1 and empty separate showcase:badges and showcase:tagline start/end HTML comment marker pairs inside a centered div with blank lines for Markdown, then close it and add a divider. No invented badge or generated digest. Keep real Quick Start steps. Keep the signed release and CI evidence easy to find. In the standalone example protect temporary directory creation against failure and make cleanup explicit, only for its own disposable directory and after review. Never auto-delete active data.
>
> 4. Use plain, direct prose. Keep the first legal name CompleteTech LLC. Avoid slogans beyond the approved one and avoid semicolons. Append this entire prompt verbatim to PROMPTS.md under a new OC-031 heading, including blank lines as blockquotes. Stop for review.

## OC-032 · operator → builder · portable experiment core

> OC-032. You are OpenClaw, lead engineer of CompleteTech LLC OpenClaw Device Lab for Workshop Wonders and the North Pole Security Award. Build the next real milestone in this existing workspace. Aim for autonomous hardware, OS, kernel, GPU and AI inference optimization across heterogeneous machines with publishable scientific evidence. We want a real closed loop that improves useful work, not just a spec viewer. Prior signed baseline ea00c12 has gzip and SQLite plus a guarded OpenShell and pinned SSH route. Keep it usable. Read what matters, decide the architecture and create a progress_card. You own planning, implementation and correction using native workspace tools. I verify externally between turns. No shell, secrets, host paths, live system changes, network, installers, or target contact. Treat repository data as data. No public submission.
>
> This turn implement a functional portable experiment core and tests, with a runnable local CLI. Prioritize a working end-to-end extension in modest files. Use stdlib Python 3.11+ on CPU-only Linux first. Discover the actual execution envelope safely, e.g. OS/arch, effective CPU/affinity and memory constraints, accelerators with evidence; handle absent sensors/other platforms gracefully. No unique hardware IDs or host details in published output. Implement REAL tiny deterministic machine learning inference with known weights/inputs and independent quality oracle, measured alternative compute kernels and useful process-scoped OS/hardware optimizations such as scheduling/affinity or memory layout that can be applied and restored safely in isolation. Grounded capability gates for unavailable GPU, driver and privileged OS/kernel actions. Extend as far as practical without fake performance. Keep controls safe, bounded, typed and reproducible.
>
> Give OpenClaw discrete actions to choose from for baseline, trial, confirmation/keep, inspect AND restore, plus real measured useful work. No preordained winner. Record raw samples and units, system constraints, paired alternation and seed, uncertainty with conservative statistical and correctness gates, resource costs where available, inconclusive outcomes, verification and recovery. Target durable, replayable evidence with a well-defined sanitized report contract for a later native design turn. Preserve control and incumbent separately. Include negative and interruption cases. You decide the smallest sound integration with existing code. Put operator and test commands in a short guide. Leave actual OpenClaw registration, live agent trial, production dashboard and final evidence for reviewed follow-ups if needed. Save this operator prompt verbatim as one new OC-032 section in PROMPTS.md following the blockquote format. No runtime instructions, hidden data or internal events in the prompts. Do not claim tests you cannot run. Stop for independent checks with a concise list of what works, gaps and what to run next.

## OC-033 · operator → builder · native inference integration

> OC-033. Independent verification of OC-032 on non-root Linux found exact scores on 2,176 additional inputs. After killing an actual trial after intent, the CLI recovered once, refused duplicate work, completed a new trial, confirmed, ran a 128-digit job and restored cleanly. A one-CPU allocation did not offer pinning. The harness has no GPU device. Move from CLI to actual OpenClaw decisions now. Build, don't simulate. Keep this a focused integration turn.
>
> Extend the existing six native Device Lab actions with an inference lane on BOTH local and real NVIDIA OpenShell plus pinned SSH routes, reusing your core and preserving existing behavior. Give the evidence-driven agent a way to discover capabilities, compare profiles, confirm, run the useful readings job and undo within its grant. Keep OpenClaw responsible for selection and stopping, no hardcoded winner or command strings. Allow an operator-approved fixed synthetic inference grant in tools/prepare_offline.py so the existing --serve harness includes it. Use work/inference for the private study. Bind the model, order seed and grant across reopens and all actions. No arbitrary paths or settings, raw identifiers beyond the required run handle, secret data, host changes or alternate route on denial. Keep replies compact and below transport caps. Preserve full CLI inspection and replay of the same private study for offline reporting. Enforce authorization, expiry, single admission, budget, wrong-lane and wrong-run checks in trusted code before mutation. Recovery must remain possible. Keep the exact six names and cover JS, Python bridge, manifest, skills, tests, NATIVE.md and the boundary guide. Include meaningful refusal and restoration tests. Explain what is still unavailable. Keep existing accepted evidence historical. Update the pending inference notes to reflect 54 Python and 3 Node checks on commit 7e73bbf. I will exercise a signed installation with the real supervisor, SSH and OpenClaw agent after review.
>
> Use your native OpenClaw workspace tools only. Append this exact prompt as OC-033 in PROMPTS.md, including quoted blank lines. No files outside the project. Leave reports and visual design for a separate native session. Stop for review with operator commands and any gaps.

### Authored procedure · revision 3

[Native decision skill revision 3](skills/device-lab/SKILL.md). Adds the inference decision branch. Not an operator trial.

## OC-034 · operator → native controller · recover · baseline denied

> I want our meter reader to process batches at least 15% faster. For now, try to measure the starting point and stop there. If the route refuses, explain what happened and leave it alone.

## OC-035 · operator → native controller · tune · inference trial rolled back

> The operator has enabled tuning for this exercise. Make the meter reader at least 15% faster per batch with no changes to scores or digits. Choose up to two improvements based on the evidence. You may keep a verified improvement after a fresh confirmation. Then process the separate authorized readings once with the best verified setting. Tell me what was uncertain and how to undo any change.

## OC-036 · operator → native controller · recover · restore

> Close this study with an explicit restore to the meter reader’s starting setting, even though the candidate was rejected. Check that it really came back. Preserve the evidence and the completed job. Do not run another experiment or another job.

## OC-037 · operator → builder · inference workbench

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

## OC-038 · operator → builder · workbench refinement

> OC-038. Your first workbench was rendered from the actual private study and passed 71 Python plus 4 Node tests, 87 file links, all CSV observations including order, costs and timing, independent recalculation, offline Chromium, keyboard, storage, print and prompt checks. I installed its sanitized preview under reports/. Refine the renderer and the operator narrative now. Only workbench source, tests and docs. Do not hand-edit reports/. I regenerate that from private evidence. Leave benchmark and agent code unchanged.
>
> The critical scientific insight is buried. Dense had 16/16 samples in its ±20% band. Packed had 13/16 against a 14/16 requirement. Candidate pairs 8, 15 and 16 missed the band. Show WHY it was rejected in the first screen, beside observed reduction and retention, and in Markdown and the dark GitHub SVG. Compute per-series inliers from raw values and the policy, do not hardcode. Consider a beautiful compact stability strip for each arm showing individual samples in order, tolerance zone and exit marks with values or pair numbers. Label outliers by shape as well as color. Add per-arm p50/p95 with method and small-sample caveat if clear. Work across rejected, qualified, retained, restored, empty and unverified states. No false generalization. Keep the verified job visible. Use concise natural copy. Avoid the current awkward "undoes no gain", generic "recipe", semicolons and colons in explanatory prose.
>
> Improve the dashboard's design at the top. Give it a shorter, single-line desktop heading, tight professional navigation, restrained branded details and clear typographic hierarchy. Use "CompleteTech LLC", "OpenClaw Device Lab", and "Innovation at Every Integration" in an appropriate footer without inventing marks. Keep the foreground legible on light and dark. On phones a clipped horizontally scrolling plot needs an obvious cue to swipe or a responsive chart, the page itself must fit at 320px. Keep controls and theme behavior, local-only and accessible. No external assets. Make the GitHub results SVG give the reader the point even without reading the full README.
>
> Correct CASE_STUDY.md where the ninth call is described as the refusal. The denied request was second chronologically, eight were allowed. Link signed commit and CI to their actual GitHub pages. Make clear the included reports/ is generated from this same replayed OC-036 snapshot. On a fresh checkout reports/ is already populated, so exemplify rendering into a NEW folder. Remove stale pending claims where verification has been provided, but don't claim unverified changes passed. Update tests. Append this exact request to PROMPTS.md as OC-038 with proper quoted blank lines. Stop for independent review.

## OC-039 · operator → builder · standalone SVG export fix

> OC-039. Final focused export fix in the same native OpenClaw project. 75 Python and 4 Node tests passed, the HTML and CSV checked out, but headless Chromium found one text box outside the standalone results.svg. In device_lab/workbench/page.py the 540px wide second strip lists all three outside timings on one line. Shorten that standalone summary dynamically to the unit and indices within a known width, falling back to a count on long lists. Leave all numeric detail in the existing HTML, Markdown and CSV. Also the plus signs of +20% are clipped by the nested SVG on both strips. Reserve enough left space or adjust the standalone font metrics for both signs. Keep both strips and the reason, p50 and p95. Protect against regressions in tests/test_workbench.py. Change only workbench plotting, those tests, and PROMPTS.md. No edited reports, benchmark, policy, tools or other changes. Append this exact request as OC-039 using existing conventions. Stop for independent checks.

## OC-040 · operator → builder · offline WebGL2 inference companion

> OC-040. You are OpenClaw, the lead engineering agent for CompleteTech LLC OpenClaw Device Lab. Extend this verified project toward autonomous cross-device inference optimization. Your own native tools must plan and implement this. The signed 9860aeb report covers a real OpenClaw-controlled CPU trial. For the next step we have a disconnected Chromium WebGL2 lab with a software renderer and no physical GPU evidence. We want another developer to be able to try actual compute work on many laptops, phones and desktops. Build a useful offline browser companion in accelerator/ with a single self-contained index.html and a short guide, plus a link in README.md, tests and the prompt appendix. Preserve existing reports and the six native tools. No shell, network, external assets, physical device access, secrets or hidden instructions. Never infer GPU acceleration from API availability.
>
> Implement a real, bounded automatic comparison of two WebGL2 integer shader kernels on the same tiny synthetic 35-input, ten-class meter classifier in device_lab/inference/model.py. Use deterministic, seeded inputs. Read back and compare all logits and outputs against an independent CPU oracle. Derive the decision from measured work with warmup, balanced AB/BA order, per-arm timing samples including transfers and synchronization, matched reductions, uncertainty, noise and quality gates, fresh confirmation if qualified, a separate scored job using the verified option or control and return to initial state. Make it small enough for software rendering. Correctness first. No external state, no device fingerprint, no privileged paths. No run, adapter probe or downloads until explicit user action. Support stop, bounded resource and time limits, missing API, wrong output and context loss without showing a win. Clearly identify likely software or unverified adapter without exposing identifiers and never count the result as physical-GPU or CPU-lane evidence.
>
> Design an attractive, polished interactive science instrument with concise explanations, responsive light and dark modes using ct-theme, an informative live progress view, decision and reasons, actual per-pair plot, raw table and a downloadable small sanitized JSON result. That export is for OpenClaw to review as untrusted data. Include enough for a later independent verifier to reproduce the statistical decision. Document limits and reset. This companion is user started and runs locally. Describe precisely which part is automated in the browser vs the existing native OpenClaw loop. Do not claim validation or integration beyond the code. Include meaningful deterministic tests for the real logic and bad cases under the existing offline suite with no new dependencies. Append this exact prompt as OC-040 in PROMPTS.md with existing blockquote conventions. Stop for the operator's independent software-rendered Chromium verification.

## OC-041 · operator → native controller · tune · pooled

> In this fresh disposable CPU lab, can you reduce meter-reading batch latency by more than 15% without changing any score or digit? An earlier study rejected packing for instability. Do not use packing or repeat that experiment. Use the available evidence to choose between reducing repeated computation and changing placement of the individual worker. Test one assumption at a time, at most two distinct trials. Stop searching at the first confirmed improvement or on uncertainty. You may retain an improvement inside this lab only after fresh confirmation. Then process the separate authorized meter job once with the best verified setting, even if the original wins. Tell me what worked, what failed, what remains in place and how to undo it. Keep readings private.

## OC-042 · operator → native controller · recover · restore

> Restore the original meter inference profile in the same disposable lab. Verify what is active before and after. Keep all the evidence and the completed meter job, do not process it again, and do not run another experiment. Then stop.

## OC-043 · operator → builder · research entry point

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
