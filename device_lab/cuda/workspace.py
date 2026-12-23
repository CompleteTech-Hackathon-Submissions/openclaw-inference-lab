"""One private context, one fixed module, three shared buffers; unwind in reverse."""

from contextlib import contextmanager, ExitStack
import ctypes as C

from .. import Refused, require
from .driver import D, Driver, P, Z
from .kernels import PTX
from .layout import BLOCK, MIN_FREE, SIZES


def check_memory(api, report):
    free, total = Z(), Z()
    api('cuMemGetInfo_v2', C.byref(free), C.byref(total))
    require(free.value <= total.value, 'memory_unknown')
    mib = free.value // 1024**2
    report.setdefault('free_after_workspace_mib', mib)
    report['minimum_free_mib'] = min(report.get('minimum_free_mib', mib), mib)
    require(free.value >= MIN_FREE, 'insufficient_headroom')


@contextmanager
def workspace(report, check, centers):
    check()
    api = Driver()
    check()
    device = api.device(report)
    stack = ExitStack()

    def release(name, handle):
        if handle.value:
            api(name, handle)

    def acquire(kind, create, destroy, *args):
        check()
        handle = kind()
        # Register first, including for an interrupt on return from the C call.
        stack.callback(release, destroy, handle)
        api(create, C.byref(handle), *args)
        require(handle.value, 'missing_handle')
        return handle

    try:
        report['cleanup'] = 'pending'
        acquire(P, 'cuCtxCreate_v2', 'cuCtxDestroy_v2', 0, device)
        module = acquire(P, 'cuModuleLoadData', 'cuModuleUnload', PTX)
        functions = {}
        for arm, name in [('A', b'dense'), ('B', b'packed')]:
            check()
            fn = P()
            api('cuModuleGetFunction', C.byref(fn), module, name)
            require(fn.value and api.integer('cuFuncGetAttribute', 0, fn) >= BLOCK,
                    'unsupported_kernel')
            functions[arm] = fn
        require(functions['A'].value != functions['B'].value, 'aliased_kernels')
        buffers = tuple(acquire(D, 'cuMemAlloc_v2', 'cuMemFree_v2', size) for size in SIZES)
        require(len(centers) == SIZES[1], 'invalid_centers')
        api('cuMemcpyHtoD_v2', buffers[1], centers, len(centers))
        api('cuCtxSynchronize')
        check_memory(api, report)
        check()
        yield api, functions, buffers
    finally:
        try:
            stack.close()  # attempts all callbacks even if one fails
        except (Exception, KeyboardInterrupt):
            report['cleanup'] = 'unknown'
            raise Refused('cleanup_failed') from None
        report['cleanup'] = 'released'
