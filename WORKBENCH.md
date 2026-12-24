# Inference workbench · offline report generator

Turns one private [`device-lab.inference.v1` inspection report](INFERENCE.md#device-labinferencev1-report-contract) into shareable files. Python 3.11+ standard library, Linux, no network. It reads stdin and writes to one folder. It never opens or changes a study.

**Status:** the operator verified the first version (OC-025) with 71 Python and 4 Node tests, link and CSV checks, independent recalculation and offline browser checks. The later renderer changes (OC-026) are covered by the offline test suite, which passes.

## Check, then generate

The checkout already has a populated [`reports/`](reports/field-report.md), generated from the replayed OC-024 snapshot. It may predate the current renderer. The generator never overwrites, so render into a new folder.

```sh
python3 -B -m unittest discover -s tests -p 'test_workbench.py' -v
mkdir -m 700 reports-new
python3 -B -m inference_lab.workbench --out reports-new <"${PRIVATE_REPORT:?set the inspection JSON}"
```

`PRIVATE_REPORT` is the saved output of `python3 -B -m inference_lab.inference --lab <study> inspect`. The output folder must exist, be yours, be mode 0700 and be empty. Existing files are never overwritten. To regenerate, use a new folder.

| File | Contents |
|---|---|
| `index.html` | Self-contained workbench. Open it locally. Phase, order and wall/CPU controls, themes, print layout, raw tables, CSV download |
| `field-report.md` | Short linked summary |
| `matched-pairs.csv` | Numeric wall, CPU, fault and switch values for each completed pair. Header only if there was no comparison |
| `results.svg` | Dark chart for the README |

## What is and is not included

Fields are copied by name from an [allowlist](inference_lab/workbench/study.py). Timing vectors, decisions, profile names and the machine envelope are included. Readings, run handles, masks, proofs, digests and grant or transport IDs are not. The envelope's CPU counts, memory limits, kernel series and Python version still describe a machine, so review them before sharing.

The report is replayed before any file is created. Replay checks internal consistency only. It cannot authenticate the source or notice a removed suffix.

## Reading it

- **Observed speed** is the latest completed comparison. It may have been rejected.
- **Retained gain** appears only for a profile that passed a fresh confirmation, is still in use and was verified at inspection.
- **Stability strips** show every sample of each arm in order against that arm’s own median. Circles are inside the band. Numbered triangles are outside it.
- **p50 and p95** interpolate linearly between ordered samples. With 16 samples, p95 is descriptive only.
- The timeline is ordered by journal record. The journal has no clock times.
- [Stopwatch scope and uncertainty](INFERENCE.md#device-labinferencev1-report-contract) are repeated in the outputs. CPU charts are hidden until selected, and need JavaScript. CPU values are also in the raw tables.
