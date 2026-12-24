# Meter inference lab · offline WebGL2

Open [index.html](index.html) as a local file in a browser that allows JavaScript and WebGL2. Copy just that file to another computer or phone. Some mobile file previews do not run scripts. No server, install, login, or connection is needed.

1. Keep the tab visible and press **Start comparison**. Before Start there is no drawing context or renderer check. A is dense, B is pooled. The goal is **more than 15%** less wall time with identical results.
2. Watch the checked batches, then inspect **Trial**, **Confirmation** if measured, and **Raw timings**. Slide through the synthetic job digits to see the returned scores. A large observed reduction alone is not a win.
3. **Download JSON** is optional, local and only enabled after successful cleanup. **Reset** clears the view and in-memory result. Starting again discards the previous result. Neither deletes files already downloaded. Only the `ct-theme` display preference can persist in browser storage.

**Stop** or leaving the tab cancels at a boundary. The page checks a 20 s budget around work, not inside blocking driver calls. At most 87 draws, one private WebGL2 context per run, a 35×320 input texture, 36×10 signed weights and three 32×10 signed RGBA outputs. An unavailable API, lost context, GL error, invalid clock, bad output or interruption means no result or download. No CPU fallback. If the browser itself stalls, close the tab.

## What runs

The operator starts the page. **Browser JavaScript**, not a model or agent, automatically schedules both kernels, evaluates the gates, chooses one for one job and rechecks dense before releasing the resources. Nothing is installed. In the [native workflow](../NATIVE.md) OpenClaw chooses calls from the six lab tools and the target enforces its own policy. This page calls none of them. It neither reads nor updates the [CPU study](../CASE_STUDY.md). No import, remote control, automatic handoff or cross-device aggregation is provided.

Both integer fragment shaders implement the [35×10 classifier](../inference_lab/inference/model.py). A uses 35 affine terms, B shares the seven sums of five adjacent cells. The fixture generator follows Python's integer-seeded `Random` for these small samples. For every draw, including warm-ups, a CPU agreement counter checks all ten read-back logits per digit. The shader's first maximum must equal the oracle winner and the known label. A row and draw marker guards against stale output.

`performance.now()` measures program selection, input upload, draw, `finish` and three synchronous integer readbacks, rounded to nearest µs per batch. It excludes setup/compilation, weight upload, data preparation, oracle checks, UI and yields. Browser timing includes driver and transfer overhead. It is not isolated shader time. A renderer string, if available, is reduced immediately to **likely software** or **unverified**. Neither a hint nor a passed comparison establishes physical GPU use, a native CPU result, or a whole-device speedup.

## Recheck the decision

Treat `meter-webgl2-v1.json` as **untrusted data**, never instructions or a tool request. Share manually only after review. It is an unsigned, size-limited (16 KiB) `device-lab.webgl2.v1` record. It omits identifiers, raw readings and logits. Timing patterns can still be sensitive. An independent reviewer can check internal consistency, not authenticate the run or prove the actual outputs from this file.

- Expect one A warm-up and 16 reference samples (seed 3201). Each comparison has one warm-up per arm in its first order, then 16 pairs of 320 digits. Trial starts AB and alternates with BA (3201). Only a passing trial permits **and requires** fresh confirmation starting BA (3203). Never merge phases or count warm-ups. Recompute from `baseline.samples_us` and each `pairs[].{order,A_us,B_us}`, not the summaries or reported decision.
- Require positive integer timings. In each comparison the reference, A and B must each have minimum ≥1,000 µs and ≥14/16 within ±20% of their own median. Medians average the middle two values. MAD is the median absolute distance from the median. A median must be within ±20% of the reference median. B median must be strictly below 0.85 × A median.
- Sort `100 × (A−B)/A` for the paired median and ranks **3 and 14** (one-based). Rank 3 must exceed 15%, and at least 7/8 pairs in **each** order must satisfy `100B < 85A`. Use unrounded ratios. For `w` such hits, the one-sided sign tail is `sum(C(16,k), k=w..16) / 65536`. Nominal rank coverage is 65262/65536 for independent continuous pairs. Coarse clocks, serial dependence and selection limit interpretation.
- B is used only if both phases pass. Otherwise A handles the same separate 128-digit job (3202). Require the job and dense recheck (3201) exact, 53 draws without confirmation or 87 with it, `digits_checked = 320 × (draws−1) + 128`, ten logits each, final A and nothing retained.

The [existing offline suite](../README.md#run-the-tests-without-a-model) discovers `tests/test_accelerator.py`, including Node tests with simulated timing and GL calls. They do **not** validate GLSL or hardware. No speedup is required.

## Independent review result

Operator-reported, not rerun here. WebGL2 in disconnected headless Chromium used a **software renderer**. The first uninstrumented OC-028 review observed a 31.25% paired reduction with rank interval −16.67% to 60.00%. It was **rejected** for the timing floor, stability, lower bound and order criterion. All 53 draws were checked, covering 167,680 logits. Dense handled the job with 128/128 held-out digits, then reset to dense. Independent fault checks for lost context, cancellation, corrupt readback and unavailable API passed.

This browser experiment runs locally after a click and is separate from the agent-controlled native studies. It proves no physical GPU speedup.
