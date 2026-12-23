"""Narrow 64-bit CUDA Driver API ABI. No library search, runtime API or toolkit."""

import ctypes as C
import os

from .. import Refused, require
from .admission import driver_path
from .layout import BLOCK, MAX_ROWS

I, U, Z = C.c_int, C.c_uint, C.c_size_t
P, D = C.c_void_p, C.c_uint64  # opaque handle vs CUdeviceptr
IP, PP = C.POINTER(I), C.POINTER(P)
ABI = {
    'cuInit': [U], 'cuDriverGetVersion': [IP], 'cuDeviceGetCount': [IP],
    'cuDeviceGet': [IP, I], 'cuDeviceGetAttribute': [IP, I, I],
    'cuCtxCreate_v2': [PP, U, I], 'cuCtxDestroy_v2': [P], 'cuCtxSynchronize': [],
    'cuModuleLoadData': [PP, P], 'cuModuleUnload': [P],
    'cuModuleGetFunction': [PP, P, C.c_char_p], 'cuFuncGetAttribute': [IP, I, P],
    'cuMemAlloc_v2': [C.POINTER(D), Z], 'cuMemFree_v2': [D],
    'cuMemGetInfo_v2': [C.POINTER(Z), C.POINTER(Z)],
    'cuMemcpyHtoD_v2': [D, P, Z], 'cuMemcpyDtoH_v2': [P, D, Z],
    'cuMemsetD8_v2': [D, C.c_ubyte, Z],
    'cuLaunchKernel': [P, U, U, U, U, U, U, U, P, PP, PP],
}


class Driver:
    def __init__(self):
        try:
            lib = C.CDLL(driver_path(), mode=os.RTLD_LOCAL | os.RTLD_NOW)
            self.calls = {}
            for name, types in ABI.items():
                fn = getattr(lib, name)
                fn.argtypes, fn.restype = types, I
                self.calls[name] = fn
        except (OSError, AttributeError):
            raise Refused('driver_or_api_unavailable') from None

    def __call__(self, name, *args):
        result = self.calls[name](*args)
        if result != 0:
            raise Refused(f'{name}_failed_{result}')

    def integer(self, name, *args):
        out = I()
        self(name, C.byref(out), *args)
        return out.value

    def device(self, report):
        self('cuInit', 0)
        version = self.integer('cuDriverGetVersion')
        report['driver_api'] = version
        require(version >= 11080, 'unsupported_driver')
        count = self.integer('cuDeviceGetCount')
        report['device_count'] = count
        require(count == 1, 'exactly_one_device_required')
        device = self.integer('cuDeviceGet', 0)

        def attr(code):
            return self.integer('cuDeviceGetAttribute', code, device)

        cc = (attr(75), attr(76))
        sms = attr(16)
        report.update(compute_capability=list(cc), multiprocessors=sms)
        require(cc in ((8, 0), (8, 6), (8, 9)), 'unsupported_architecture')
        # Threads/block, X block and grid bounds, default compute mode.
        require(sms > 0 and attr(1) >= BLOCK and attr(2) >= BLOCK and
                attr(5) >= MAX_ROWS // BLOCK and attr(20) == 0, 'unsupported_device')
        return device
