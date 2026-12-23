# Guarded CPU inference · field report

**Packed ran faster but failed stability.** Nothing was retained. Dense was restored and checked.

[Interactive workbench](index.html) · [Matched pairs CSV](matched-pairs.csv) · [Results chart](results.svg)

## Why packed was rejected

Packed had 13 of 16 samples within ±20% of its median and needed 14. Pairs 8, 15 and 16 fell outside.

Its observed median paired reduction was 82.15%. A rejected result is not a retained gain.

## Stability by arm

| Comparison | Arm | In band | Needed | Outside the band | p50 | p95 | n |
|---|---|---|---|---|---|---|---|
| 1 | A · dense | 16/16 | 14 | none | 1.809 ms | 1.902 ms | 16 |
| 1 | B · packed | 13/16 | 14 | pair 8 above at 391.219 µs, pair 15 above at 486.409 µs, pair 16 above at 424.399 µs | 321.429 µs | 439.901 µs | 16 |

The band is ±20% of each arm’s own median. p50 and p95 interpolate linearly between ordered samples. With so few samples, p95 rests on the slowest two and is a description, not a tail estimate.

## Summary

- **Retained gain:** none. The setting on record is dense.
- **Latest verified job:** 128/128 digits, 32 meters, run with dense, 770.228 µs wall (one batch, not a comparison).
- **Baseline:** n=16, median 1.730 ms, MAD 97.935 µs, stable.
- **Goal:** more than 15% paired wall-time reduction.

## Observed comparisons

| # | Phase | B vs A | n pairs | Median paired reduction | Rank interval | Goal wins AB / BA | Result | Failed gates |
|---|---|---|---|---|---|---|---|---|
| 1 | trial | packed vs dense | 16 | 82.15% | 79.01% to 83.77% | 8/8 / 8/8 | rejected | stable |

## Record sequence

| Record | Action | Outcome | Setting after | Proof |
|---|---|---|---|---|
| 1 | baseline | ready | dense | matched |
| 3 | trial packed | rolled_back | dense | matched |
| 5 | job | completed | dense | matched |
| 7 | restore | restored | dense | matched |

## Uncertainty and limits

- The rank interval is nominal. Its stated coverage assumes independent, continuous pairs.
- Serial dependence, selecting among candidates and machine noise can make it optimistic.
- The one-sided sign tail counts ties against the candidate and is not corrected for multiple comparisons.
- Each comparison has its own control. Reductions are never added or multiplied together.
- These are local workload screens, not whole-machine or publication-grade benchmarks.
- Replay checks internal consistency. It cannot authenticate the source or detect a removed suffix.

The stopwatch includes input conversion, inference, argmax, and any pin, readback and restore on the worker thread.

It excludes the following.

- thread startup
- fixture and weight preparation
- oracle checks
- persistence
- warm-up batches
- process startup, transport and agent or model time
