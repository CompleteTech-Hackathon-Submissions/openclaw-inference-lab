"""Exercise the real wrapper and protocol against Python replies, never a GPU."""

from functools import partial
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from inference_lab import cuda, encode
from inference_lab.cuda import admission, dispatch, driver, layout


class Replies:
    def __init__(self, ready, *, fault='', devices=1, major=8, free=layout.MIN_FREE, fast=()):
        self.batches = {b.inputs: b for b in ready.values()}
        self.fault, self.free, self.fast = fault, free, fast
        self.calls, self.launches, self.released = [], [], []
        self.now = 0
        self.outputs = dict(cuDriverGetVersion=13020, cuDeviceGetCount=devices, cuDeviceGet=0,
                            cuCtxCreate_v2=1, cuModuleLoadData=2, cuFuncGetAttribute=128)
        self.attrs = {75: major, 76: 9, 16: 24, 1: 1024, 2: 1024, 5: 65535, 20: 0}
        self.lib = SimpleNamespace(**{op: partial(self.reply, op) for op in driver.ABI})

    def reply(self, op, *args):
        self.calls.append(op)
        if op in ('cuMemFree_v2', 'cuModuleUnload', 'cuCtxDestroy_v2'):
            self.released.append(args[0].value)
        if op == self.fault:
            return 700
        if op in self.outputs:
            args[0]._obj.value = self.outputs[op]
        elif op == 'cuDeviceGetAttribute':
            args[0]._obj.value = self.attrs[args[1]]
        elif op == 'cuModuleGetFunction':
            args[0]._obj.value = {b'dense': 3, b'packed': 4}[args[2]]
        elif op == 'cuMemAlloc_v2':
            args[0]._obj.value = args[1]  # three distinct sizes as opaque handles
        elif op == 'cuMemGetInfo_v2':
            args[0]._obj.value, args[1]._obj.value = self.free, 2 * layout.MIN_FREE
        elif op == 'cuMemcpyHtoD_v2' and args[0].value == layout.SIZES[0]:
            self.batch = self.batches[args[1]]
        elif op == 'cuLaunchKernel':
            arm = {3: 'A', 4: 'B'}[args[0].value]
            seed, n = self.batch.seed, self.batch.count
            self.launches.append((seed, arm))
            kinds = (driver.D,) * 3 + (driver.U,) * 2
            params = tuple(t.from_address(p).value for t, p in zip(kinds, args[9], strict=True))
            if params != (*layout.SIZES, n, len(self.launches) << 16):
                return 1
            if args[1:9] != (n // 128, 1, 1, 128, 1, 1, 0, None) or args[10] is not None:
                return 1
            self.now += 800_000 if arm == 'B' and seed in self.fast else 1_000_000
            if self.fault == 'interrupt_job' and seed == 3202:
                raise KeyboardInterrupt
        elif op == 'cuMemcpyDtoH_v2':
            data = bytearray(self.batch.template)
            data[46::48] = bytes([len(self.launches)]) * self.batch.count
            if self.fault in ('score', 'label', 'stale'):
                data[{'score': -12, 'label': -8, 'stale': -2}[self.fault]] ^= 1
            args[0].raw = bytes(data)
        return 0


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = layout.prepare({})

    def study(self, **options):
        self.api = Replies(self.payload[1], **options)
        with patch.object(admission, 'check_process'), patch.object(driver, 'driver_path'), \
             patch('ctypes.CDLL', return_value=self.api.lib), patch.object(dispatch, 'time') as clock, \
             patch.object(layout, 'prepare', return_value=self.payload):
            clock.perf_counter_ns.side_effect = lambda: self.api.now
            result = cuda.run(private_disconnected=True)
        self.assertLessEqual(len(encode(result)) + 1, cuda.MAX_JSON)
        if 'cuMemGetInfo_v2' in self.api.calls:
            self.assertEqual(self.api.released, [*reversed(layout.SIZES), 2, 1])
        return result

    def test_exact_dispatch_order_job_once_and_dense_recheck(self):
        for fast, job in [((), 'A'), ((3201,), 'A'), ((3201, 3203), 'B')]:
            r = self.study(fast=fast)
            self.assertEqual((r['status'], r['cleanup']), ('complete', 'released'))
            expected = [(3201, a) for a in 'A' * 17 + 'AB' + 'ABBA' * 8]
            if fast:
                expected.extend((3203, a) for a in 'BA' + 'BAAB' * 8)
            expected.extend([(3202, job), (3201, 'A')])
            self.assertEqual(self.api.launches, expected)
            self.assertEqual(r['candidate'], 'qualified' if job == 'B' else 'rejected')
            self.assertEqual(r['job']['correct'], 128)
            self.assertEqual(r['restore']['state'], 'verified')
            self.assertEqual(r['logits_checked'], 10 * (20480 * (len(expected) - 1) + 128))
            for i, op in enumerate(self.api.calls):
                if op == 'cuLaunchKernel':
                    self.assertEqual(self.api.calls[i-2:i+3], ['cuMemcpyHtoD_v2', 'cuMemsetD8_v2',
                                     'cuLaunchKernel', 'cuCtxSynchronize', 'cuMemcpyDtoH_v2'])

    def test_device_refusals_before_launch(self):
        for opts, reason in [({'devices': 0}, 'exactly_one_device_required'),
                             ({'devices': 2}, 'exactly_one_device_required'),
                             ({'major': 7}, 'unsupported_architecture'),
                             ({'free': layout.MIN_FREE - 1}, 'insufficient_headroom')]:
            r = self.study(**opts)
            self.assertEqual((r['reason'], r['launches_attempted']), (reason, 0))
            self.assertNotIn('cuLaunchKernel', self.api.calls)

    def test_bad_warmup_or_driver_error_stops_without_cpu_fallback(self):
        for fault in ('score', 'label', 'stale', 'cuLaunchKernel', 'cuMemcpyDtoH_v2'):
            r = self.study(fault=fault)
            reason = fault + '_failed_700' if fault.startswith('cu') else 'readback_mismatch'
            self.assertEqual((r['reason'], r['cleanup']), (reason, 'released'))
            self.assertEqual((r['launches_attempted'], r['verified_readbacks']), (1, 0))
            self.assertEqual((r['candidate'], r['job']['state']), ('unknown', 'not_run'))

    def test_interrupt_during_job_unwinds_without_retry(self):
        r = self.study(fault='interrupt_job')
        self.assertEqual((r['status'], r['reason'], r['cleanup']), ('unknown', 'interrupted', 'released'))
        self.assertEqual((r['job']['state'], r['restore']['state']), ('unknown', 'not_run'))
        self.assertEqual(self.api.launches[51:], [(3202, 'A')])

    def test_free_error_still_unloads_and_destroys_and_vetoes_qualification(self):
        r = self.study(fault='cuMemFree_v2', fast=(3201, 3203))
        self.assertEqual(r['confirmation']['state'], 'passed')
        self.assertEqual((r['reason'], r['cleanup'], r['candidate']), ('cleanup_failed', 'unknown', 'unknown'))
