"""Optional operator-only CUDA meter experiment. Import and inspection never load CUDA."""

from hashlib import sha256
import time

from .. import Refused, encode, require
from . import admission, layout, policy, protocol
from .kernels import PTX

SCHEMA = 'device-lab.cuda.v1'
MAX_JSON = 16 * 1024


def _report():
    return dict(schema=SCHEMA, status='inspection', candidate='unknown', retained=False,
                driver_api=None, compute_capability=None, device_count=None,
                cleanup='not_needed', launches_attempted=0, verified_readbacks=0,
                labels_checked=0, logits_checked=0,
                reference=dict(state='not_run'), trial=dict(state='not_run'),
                confirmation=dict(state='not_run'), job=dict(state='not_run'),
                restore=dict(state='not_run'), rules=policy.rules(),
                dispatch=dict(api='CUDA Driver cuLaunchKernel', A='dense', B='packed',
                              ptx_sha256=sha256(PTX).hexdigest(), target='sm_80',
                              threads_per_block=layout.BLOCK, blocks=layout.MAX_ROWS // layout.BLOCK,
                              job_blocks=1, fixture_rows=320, repeats=layout.REPEATS,
                              job_rows=128, job_repeats=1, input_bytes_per_row=layout.WORD.size,
                              output_bytes_per_row=layout.SLOT.size),
                limits=dict(launches=layout.MAX_LAUNCHES, rows_per_launch=layout.MAX_ROWS,
                            workspace_bytes=sum(layout.SIZES), minimum_free_bytes=layout.MIN_FREE,
                            wall_ns=layout.LIMIT_NS, json_bytes=MAX_JSON),
                timing=dict(unit='ns/dispatch', clock='perf_counter_ns',
                            includes='input HtoD, output poison, launch, context sync, DtoH, bytes copy',
                            excludes='setup/JIT, prepack, weights upload, guards outside timer, oracle',
                            prepack='centroids and three inputs including wraparound, once, shared'))


def run(*, private_disconnected=False):
    """True explicitly attests to the operator prerequisites in CUDA.md. One process per run."""
    report = _report()
    if type(private_disconnected) is not bool:
        report.update(status='rejected', reason='invalid_input')
        return report
    if not private_disconnected:
        return report
    start = time.monotonic_ns()

    def check():
        elapsed = time.monotonic_ns() - start
        require(0 <= elapsed < layout.LIMIT_NS, 'wall_limit')

    try:
        admission.check_process()
        from .dispatch import Dispatch
        from .workspace import workspace
        centers, ready = layout.prepare(report)
        with workspace(report, check, centers) as resources:
            candidate = protocol.collect(report, Dispatch(report, check, resources), ready)
        check()
        require(report['cleanup'] == 'released', 'cleanup_unknown')
        report.update(status='complete', candidate=candidate)
    except Refused as exc:
        report.update(status='rejected', reason=str(exc))
    except KeyboardInterrupt:
        report.update(status='unknown', reason='interrupted')
    except Exception:
        report.update(status='unknown', reason='unexpected_error')
    report['elapsed_ns'] = time.monotonic_ns() - start
    if len(encode(report)) + 1 > MAX_JSON:
        return dict(schema=SCHEMA, status='unknown', candidate='unknown', reason='output_limit',
                    job=dict(state='unknown'), restore=dict(state='unknown'))
    return report
