# Real language model on a laptop GPU · recorded 23 December 2026

Qwen2.5 7B made two real code edits on a laptop. N-gram speculation, which guesses upcoming text from text it has already seen, cut the time by a **confirmed 21.56%** with **identical output**.

| | Normal decoding | N-gram speculation |
|---|---:|---:|
| Median time for both edits, confirmation | 7.888 s | 6.187 s |
| Server CPU time, median | 7.85 s | 6.12 s |

| Phase | Median paired reduction | Interval | Pairs won | Verdict |
|---|---:|---|---:|---|
| Trial | 21.61% | [21.50, 21.78] | 16/16 | qualified |
| Confirmation, reverse order | 21.56% | [21.46, 21.65] | 16/16 | qualified |

All six checks passed in both phases. All 80 measured runs, including 16 baseline runs, returned the same tokens. Both edits also match a mechanical rename of the source exactly.

## The 816 tokens/s that wasn't

A short probe came first, to choose one option to test. Normal decoding ran at about 50 tokens/s.

| Option | Code edit | README summary |
|---|---|---|
| 1.5B draft model | 118 tokens/s, same output | 51 tokens/s, **different output** |
| N-gram, first request | 149 tokens/s, same output | 49 tokens/s, same output |
| N-gram, same request again | **816 tokens/s**, same output | 93 tokens/s, **different output** |

The 816 came from asking the same server the same question twice. It had already seen the answer. So the formal trial used different edits and **started a fresh server for every sample**.

## Setup

- **Model:** Qwen2.5-7B-Instruct, Q4_K_M GGUF, every layer on the GPU, 4,096-token context, one slot
- **Machine:** Dell Inspiron 16 Plus 7630, NVIDIA RTX 4060 Laptop GPU (8 GB), Core i7-13700H, driver 595.112.07
- **Runtime:** llama.cpp 1.2.0, build 12359, commit `50283ac`. The only difference is `--spec-type ngram-mod`.
- **Work:** rename a variable in two functions from [`measure.py`](../../inference_lab/inference/measure.py) at commit `4f3b80e`, 385 output tokens in total
- **Timing:** request to full response for both edits, including prompt processing. Server start and a short warm-up request are not counted.
- **Rules:** fixed in [`trial.py`](trial.py) before the formal run. The goal was 15%, with greedy decoding and prompt caching off. The verdict comes from the lab's own `policy.decide()`; only its meter-reader output check was replaced, by an exact token match.

## Reading it fairly

- **A script ran this.** OpenClaw did not choose the change, and OpenShell was not in the path. It is separate from the [live agent session](../live/README.md).
- It covers two short renames, where most of the output repeats the input. The README summary gained nothing on a first request. Other prompts, models and machines may differ.
- An interval describes this run, not every future one.
- Nothing was installed. The temporary server was stopped after each sample, and no service or setting on the laptop was changed.

## Files

- [`samples.jsonl`](samples.jsonl): every timing, output hash and GPU reading
- [`result.json`](result.json): the plan and both verdicts
- [`answers.json`](answers.json): the model's two edits
- [`probe.txt`](probe.txt), [`probe.py`](probe.py): the first look
- [`trial.py`](trial.py), [`srv.py`](srv.py): the scripts as run. They expect that laptop's paths and an export of this repository in `repo/`.

`python -m unittest tests.test_llm_study` recalculates both verdicts from the raw samples.
