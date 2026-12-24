# OC-020 · Local CPU inference study

**Historical verification · `7e73bbf`.** The operator reported 54 Python and 3 Node checks, exact scores on 2,176 additional inputs, one recovery after killing a trial after intent, duplicate refusal, a new trial and confirmation, a 128-digit job and clean restoration. A one-CPU allocation offered no pinning. No GPU device was available. These are not results for the [OC-021 native integration](NATIVE.md#native-inference-review).

Use a trusted checkout, non-root Linux, Python 3.11+ with SQLite 3.33+, private local storage supporting directory locks and fsync, and no network. Use a fresh directory for standalone tuning. A granted study only permits offline CLI inspection after native recovery, not CLI changes. No install. From the checkout:

```sh
python3 -B -m unittest discover -s tests -p 'test_inference*.py' -v
python3 -B -m unittest discover -s tests -v
node --test tests/plugin.test.mjs
python3 -B -m inference_lab.inference probe
```

The last test suite needs Node 24 for the existing plugin. The Python tests include synthetic timing vectors, a SIGKILL of their own child and an unmodified CLI run that accepts either measured branch. Test fixtures are not evidence of a gain.

## One study, one action at a time

Run in a disposable private sandbox. Stop on any error. The helper prints a summary and keeps the full cumulative report **outside** the database directory. It does not choose an action.

```sh
ROOT=$(mktemp -d) || ROOT=
mkdir -m 700 "${ROOT:?stop}/study"
infer() {
  python3 -B -m inference_lab.inference --lab "${ROOT:?}/study" "$@" >"${ROOT:?}/latest.json" &&
  python3 -B -c 'import json,sys; r=json.load(sys.stdin); print(r["spec"]["run"], r["live"], r["state"], r["decisions"][-1])' <"$ROOT/latest.json"
}
infer baseline --seed 32 --min-pct 10
```

Baseline fixes a 32-bit unsigned order seed and a 5–80% reduction goal. Require `live.same_envelope` and `live.verified == state.active`. No `offers` means no trial. Select **one** offered hypothesis: `pooled` shares repeated weights, `packed` uses a byte-lane layout and integer population counts. `dense_pin` and `packed_pin` additionally test placement against the available allocation. Pinning is conditional on actual permission. Example only:

```sh
RUN='replace-with-the-printed-run'
CHOICE='packed'
infer trial --run "$RUN" --choice "$CHOICE"
infer inspect
```

Trial always returns to the incumbent. Only if the choice appears in `state.eligible` and retention is authorized, run `infer keep --run "$RUN" --choice "$CHOICE"`. This **remeasures**. Only `outcome=kept` changes the recipe used on reopen. A failed confirmation ends tuning. A successful one invalidates earlier approvals and makes its B series the next reference. Each challenger is consumed once, not retried until it wins. Never add reductions from different comparisons.

```sh
infer inspect
infer job --run "$RUN"
infer restore --run "$RUN"
infer inspect
python3 -B -m inference_lab.inference replay <"${ROOT:?}/latest.json"
```

`job` decodes 32 synthetic four-digit meter readings using the incumbent, once per epoch. Inspect its terminal `event.raw.readings` and timing. `restore` closes tuning even with no winner. Require `original == active == verified == live.verified` and `incumbent == control`. Save the final report and reviewed source revision privately. Preserve failures and no-wins. No automatic cleanup.

After an uncertain exit **inspect first**. An unfinished intent becomes `recovered`, never a win. A completed insert stands. Missing proof or envelope drift means stop tuning. Restore remains available without the old allocation. A killed initialization may require a new empty directory. Preserve a corrupt lab for review. Exclusive trusted storage is required: this is not confinement or protection from same-user rewriting.

## `device-lab.inference.v1` report contract

- `spec`: run nonce, seed, minimum percent, frozen policy, model and fixture digests, and allowlisted envelope. CPU upper bound is the smaller known bound from affinity and visible cgroup v2 quota (rounded up to millicores). Memory fields are visible `memory.max` and soft address-space limits, not free RAM. Conventional v2 hierarchy only. `partial`, `unknown` and null do not mean unlimited. CPU IDs stay local. PCI display functions, driver links and DRM render nodes are hints, not compute capability. No GPU backend, driver or kernel control. Energy and temperature are not sampled.
- `records`: baseline, then intent/terminal pairs. `head` is SHA-256 of compact sorted ASCII JSON `[previous,seq,event]`, starting from the spec digest. `replay` accepts one report up to 1 MiB on stdin, validates exact fields, checks outputs and order, and recomputes `decisions` and `state`. It cannot authenticate a run, detect an omitted suffix without a saved head, or reproduce `live` checks on the source machine.
- `state`: immutable dense control and baseline, current incumbent, reference, proofs, offers and eligible choices. `live` describes the current call. Before accepting a change the lab rechecks exact logits and digits on both fixtures. The 35×10 bipolar layer fits five noisy calibration frames per digit. A separate segment-count oracle and known labels check every batch. Tuning uses 320 digits with three faulty cells each. The job uses 128 with fourteen faults each. No real meter data or accuracy claim on other inputs.
- `records[].event.samples` or terminal `event.raw.A/B`: wall and process CPU ns per batch, process peak RSS KiB and fault/switch counts when available, placement result and output digest. Wall time includes input conversion, inference, argmax, and any pin/readback/restore on a disposable Linux thread. It excludes thread startup, fixture/weight preparation, oracle checks and persistence. One warm-up per side, 16 alternating AB/BA pairs with a seeded start reversed for confirmation. A is the incumbent. The phase budget is checked between batches, not a watchdog.
- `decisions`: each series needs all samples ≥50 µs and ≥14 within 20% of its median. A median must stay within 20% of its reference. B median must strictly beat the goal, with ≤10% median CPU overhead. Require ≥7 strict goal wins in **each** order and a lower bound above goal. Per-pair reduction is `10000 × (A−B)/A` basis points. Report ranks 3 and 14 rounded outward, plus the one-sided binomial sign tail as numerator/denominator. The nominal median interval covers at least 65262/65536 under independent continuous pairs. Serial dependence, selection and machine noise limit interpretation. These are conservative local screens, not whole-machine or publication evidence.
