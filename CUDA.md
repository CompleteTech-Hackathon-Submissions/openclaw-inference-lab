# Meter inference · optional native CUDA lane

The standalone CLI below is operator-only. For a separate signed, guarded trial use [systems setup](SYSTEMS.md) and `cuda_compare` through the existing status and trial tools, not both routes. No toolkit, extra packages, downloads or persistent selection. From a trusted checkout, these checks need no GPU. Inspection describes the plan, **not** hardware availability. The tests use synthetic timings and Python driver replies, not PTX execution.

```sh
python3 -B -m inference_lab.cuda --inspect
python3 -B -m unittest discover -s tests -p 'test_cuda*.py' -v
```

## One separately authorized run

Use a fresh non-root x86-64 Linux sandbox with private process and disconnected network namespaces, loopback only, procfs, read-only release and trusted read-only system libraries. Check GPU access, other users, temperature and disk space **outside** the child. Keep telemetry and a hard watchdog outside it too. The command below assumes that isolation already exists. From the release root, substitute the trusted absolute Python 3.11+ path if different.

```sh
timeout -k 2s 30s env -i CUDA_CACHE_DISABLE=1 /usr/bin/python3 -EsSB -m inference_lab.cuda --run-private-disconnected
```

No arguments or `inference_lab.cuda.run()` means inspection without loading CUDA. Only `run(private_disconnected=True)` in the same isolated conditions opts in from Python. The fixed loader checks `/run/opengl-driver/lib/libcuda.so.1` and [standard system locations](inference_lab/cuda/admission.py). Require driver API ≥11080, exactly one visible device, CC 8.0, 8.6 or 8.9, passing launch limits and ≥768 MiB free after the 1,146,960-byte workspace. No CPU fallback. The internal 20 s checks cannot interrupt a blocked driver call.

## Read the single JSON result

- Require exit 0, `status=complete`, `cleanup=released`, verified `job` and `restore`, and `retained=false`. A rejected **candidate** is a valid complete study. On refusal, unknown state, timeout or missing evidence, stop and preserve the private result. Never retry an uncertain job.
- A counts 35 agreements per class; B uses XOR/popcount. Both consume identical packed inputs. Each batch wraps 320 rows 64 times, **not** 20,480 independent samples. Wall ns per dispatch include input upload, output poison, launch, sync, readback and byte copy. Setup/JIT, weight upload, verification and shared `prepack_ns` are outside. Every readback, including warmups, must match all ten signed oracle scores, label and fresh row marker.
- Seed 3201: one dense warmup and 16 reference samples, then a warmup per arm and 16 alternating AB/BA pairs. Check `pairs`, `decision.checks` and `failed`. Each series needs ≥50 µs minimum and ≥14 within ±20% of its median. A median must stay within 20% of reference. B must beat A by **more than 15%** on medians, paired rank 3 and ≥7/8 pairs in each order. Paired median and ranks 3/14 use `10000 × (A−B)/A` basis points.
- Only a passing trial opens a fresh comparison on 3203, starting BA. Both must pass for B. Otherwise A handles the one 128-digit job (3202). Recheck A on 3201. Expect 53 verified launches without confirmation or 87 with it, and `10 × (20480 × (launches − 1) + 128)` logits. No end-to-end claim.

**Independent operator report ([OC-037](PROMPTS.md#oc-037--operator--builder--cuda-offline-coverage-and-guide)).** The pre-final source, before the fixture-count field rename, ran 53 CUDA launches on one physical CC 8.9 GPU. It checked 10,650,880 scores including repetitions. Packed was rejected at −0.40% paired wall-time reduction. Dense verified 128/128 job digits and the original was rechecked. No GPU gain demonstrated. Not rerun here.
