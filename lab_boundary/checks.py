"""Verifier assertions for the disposable route, not a tool or a policy emulator."""

import asyncio
import hashlib
from pathlib import Path
import shutil

import asyncssh

from inference_lab import encode, grants, require
from inference_lab.boundary import HOST, LOOPBACK, route
from . import SOURCE


def snapshot(root):
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
            for p in root.rglob('*') if p.is_file()}


async def negative_controls(supervisor):
    origin = supervisor.origin
    target = origin.target
    wrong = asyncssh.generate_private_key('ssh-ed25519').export_public_key().decode().strip()
    try:
        async with target.connect(wrong):
            require(False, 'wrong host key accepted')
    except asyncssh.HostKeyNotVerifiable:
        pass
    async with target.connect(target.pin) as connection:
        result = await connection.run('not-inference-lab', encoding=None, request_pty=False, timeout=5)
        require(result.exit_status == 126, 'unexpected command not refused')
    require('refused-command' in target.audit() and not any(
        line.startswith('execute ') for line in target.audit()), 'unexpected target execution')
    # An exact CONNECT from this test process still lacks the supervisor socket identity.
    reader, writer = await asyncio.open_connection(LOOPBACK, supervisor.upstream)
    try:
        writer.write(f'CONNECT {HOST}:443 HTTP/1.1\r\nHost: {HOST}:443\r\n\r\n'.encode())
        await writer.drain()
        first = await asyncio.wait_for(reader.readline(), 5)
        require(first.startswith(b'HTTP/1.1 407 ') and origin.peer_refusals, 'direct CONNECT accepted')
    finally:
        writer.close()
        await writer.wait_closed()
    print('Negative controls: wrong SSH pin, non-lab command and direct CONNECT refused', flush=True)


class Tools:
    def __init__(self, supervisor, decoy):
        self.supervisor = supervisor
        self.origin = supervisor.origin
        self.target = self.origin.target
        self.decoy = decoy
        self.local = Path(decoy['INFERENCE_LAB_WORK'])
        self.original = snapshot(self.local)

    async def invoke(self, request, descriptor=None):
        env = {**self.decoy, 'INFERENCE_LAB_BOUNDARY': str(descriptor or self.supervisor.descriptor)}
        child = await asyncio.create_subprocess_exec(
            shutil.which('node'), str(SOURCE / 'tools/boundary_call.mjs'), env=env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        try:
            raw, _ = await asyncio.wait_for(child.communicate(encode(request).encode()), 65)
        finally:
            if child.returncode is None:
                child.kill()
                await child.wait()
        require(child.returncode == 0, 'registered tool harness failed')
        require(snapshot(self.local) == self.original, 'local fallback mutated decoy')
        return grants.strict_json(raw)

    async def allowed(self, request):
        before = len(self.target.audit())
        forwarded = self.origin.forwards
        result = await self.invoke(request)
        receipt = result.get('boundary', {})
        if request['lane'] == 'inference':
            require(receipt == {'mode': self.origin.mode, 'bound': True}
                    and len(encode(result)) < 8192, 'invalid inference receipt or size')
        else:
            require(receipt.get('target') == self.target.identity, 'wrong target receipt')
        require('error' not in result and receipt.get('mode') == self.origin.mode,
                'missing target proof: ' + request['action'])
        require(self.origin.http[-1] == route(request) and self.origin.forwards == forwarded + 1,
                'unexpected HTTP dispatch count')
        require(self.target.audit()[before:] == ['connection', 'execute ' + request['lane'] + ' ' + request['action']],
                'unexpected SSH command count')
        print('ALLOW', self.origin.mode, request['lane'], request['action'], 'one forced execution', flush=True)
        return result

    def counters(self):
        return (len(self.origin.http), self.origin.forwards, self.target.audit(),
                snapshot(self.target.directory / 'work'))

    async def denied(self, request):
        before = self.counters()
        result = await self.invoke(request)
        require(result.get('http_status') == 403 and 'error' in result, 'expected a real proxy 403')
        require(self.counters() == before, 'denial reached broker HTTP or target')
        print('DENY', request['action'], 'HTTP 403; HTTP/SSH deltas 0; target files unchanged', flush=True)

    async def inference_refused(self, request):
        http, forwarded, audit, files = self.counters()
        result = await self.invoke(request)
        require('error' in result and result.get('boundary') == {'bound': True, 'mode': 'tune'}
                and 'http_status' not in result, 'expected a bound target refusal, not proxy denial')
        require(self.origin.http[http:] == [route(request)] and self.origin.forwards == forwarded + 1
                and self.target.audit()[len(audit):] == ['connection', 'execute inference ' + request['action']]
                and snapshot(self.target.directory / 'work') == files, 'target refusal changed study')
        print('REFUSE at target: inference', request['action'], 'files unchanged', flush=True)

    async def outage(self):
        old = self.supervisor.descriptor.with_name('stale.json')
        old.write_bytes(self.supervisor.descriptor.read_bytes())
        bad = old.with_name('bad.json')
        bad.write_bytes(b'{}')
        await self.supervisor.stop()
        before = self.counters()
        for name in (old, bad, self.supervisor.descriptor):
            for lane in ('cpu', 'inference'):
                reply = await self.invoke({'lane': lane, 'action': 'baseline', 'min_pct': 10}, name)
                require('error' in reply and 'boundary' not in reply, 'unavailable route did not fail closed')
        require(before == self.counters(), 'outage reached target')
        print('Stopped proxy, invalid and missing descriptors: no fallback', flush=True)
