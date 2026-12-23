# Guarded CPU inference · field report

**Starting setting restored. No gain retained.** A candidate was confirmed earlier, then dense was restored.

[Interactive workbench](index.html) · [Matched pairs CSV](matched-pairs.csv) · [Results chart](results.svg)

## Stability by arm

| Comparison | Arm | In band | Needed | Outside the band | p50 | p95 | n |
|---|---|---|---|---|---|---|---|
| 1 | A · dense | 16/16 | 14 | none | 1.639 ms | 1.867 ms | 16 |
| 1 | B · pooled | 16/16 | 14 | none | 922.911 µs | 1.017 ms | 16 |
| 2 | A · dense | 16/16 | 14 | none | 1.636 ms | 1.685 ms | 16 |
| 2 | B · pooled | 16/16 | 14 | none | 897.996 µs | 1.054 ms | 16 |

The band is ±20% of each arm’s own median. p50 and p95 interpolate linearly between ordered samples. With so few samples, p95 rests on the slowest two and is a description, not a tail estimate.

## Summary

- **Retained gain:** none. The setting on record is dense.
- **Latest verified job:** 128/128 digits, 32 meters, run with pooled, 346.588 µs wall (one batch, not a comparison).
- **Baseline:** n=16, median 1.703 ms, MAD 85.720 µs, stable.
- **Goal:** more than 15% paired wall-time reduction.

## Observed comparisons

| # | Phase | B vs A | n pairs | Median paired reduction | Rank interval | Goal wins AB / BA | Result | Failed gates |
|---|---|---|---|---|---|---|---|---|
| 1 | trial | pooled vs dense | 16 | 44.42% | 42.40% to 47.53% | 8/8 / 8/8 | qualified, not retained | none |
| 2 | confirmation | pooled vs dense | 16 | 44.69% | 42.43% to 46.22% | 8/8 / 8/8 | retained | none |

## Record sequence

| Record | Action | Outcome | Setting after | Proof |
|---|---|---|---|---|
| 1 | baseline | ready | dense | matched |
| 3 | trial pooled | rolled_back | dense | matched |
| 5 | keep pooled | kept | pooled | matched |
| 7 | job | completed | pooled | matched |
| 9 | restore | restored | dense | matched |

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
