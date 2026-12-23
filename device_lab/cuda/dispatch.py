"""Time one transfer/dispatch/synchronize/readback. No host scoring alternative."""

import ctypes as C
import time

from .. import require
from .driver import P, U
from .layout import BLOCK, LIMIT_NS, MAX_LAUNCHES, MAX_ROWS, SLOT, WORD
from .workspace import check_memory


class Dispatch:
    def __init__(self, report, check, resources):
        self.report, self.check = report, check
        self.api, self.functions, self.buffers = resources
        self.job_consumed = False

    def take(self, arm, batch):
        self.check()
        ticket = self.report['launches_attempted'] + 1
        n = batch.count
        require(ticket <= MAX_LAUNCHES, 'launch_limit')
        require(arm in ('A', 'B') and (batch.seed, n) in
                ((3201, MAX_ROWS), (3203, MAX_ROWS), (3202, 128)), 'invalid_dispatch')
        require(len(batch.inputs) == WORD.size * n and len(batch.template) == SLOT.size * n,
                'invalid_buffer_size')
        if batch.seed == 3202:
            require(not self.job_consumed, 'job_consumed')
            self.job_consumed = True
        check_memory(self.api, self.report)
        inputs, _, output = self.buffers
        fn = self.functions[arm]
        args = (*self.buffers, U(n), U(ticket << 16))
        params = (P * len(args))(*(C.addressof(arg) for arg in args))
        expected = batch.expected(ticket)
        host = C.create_string_buffer(len(expected))
        self.check()
        start = time.perf_counter_ns()
        self.api('cuMemcpyHtoD_v2', inputs, batch.inputs, len(batch.inputs))
        # Poison every byte even when sending the very same fixture twice.
        self.api('cuMemsetD8_v2', output, 0x80, len(expected))
        self.check()
        self.report['launches_attempted'] = ticket
        self.api('cuLaunchKernel', fn, n // BLOCK, 1, 1, BLOCK, 1, 1, 0, None, params, None)
        self.api('cuCtxSynchronize')
        self.api('cuMemcpyDtoH_v2', host, output, len(expected))
        actual = host.raw
        elapsed = time.perf_counter_ns() - start
        require(actual == expected, 'readback_mismatch')
        self.report['verified_readbacks'] += 1
        self.report['labels_checked'] += n
        self.report['logits_checked'] += 10 * n
        self.check()
        require(0 < elapsed <= LIMIT_NS, 'invalid_timing')
        return elapsed
