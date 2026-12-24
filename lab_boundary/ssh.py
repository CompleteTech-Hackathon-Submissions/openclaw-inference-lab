"""The broker is the sole holder of the disposable SSH client key."""

import asyncio
import hashlib
import sys
import asyncssh

from inference_lab import encode, grants, require
from inference_lab.boundary import COMMAND, LOOPBACK
from . import SOURCE


class Target:
    def __init__(self, directory):
        self.directory = directory
        self.key = asyncssh.generate_private_key('ssh-ed25519')
        self.process = None

    async def start(self):
        self.process = await asyncio.create_subprocess_exec(
            sys.executable, '-I', '-B', str(SOURCE / 'lab_boundary' / 'target.py'),
            cwd=self.directory, env={}, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        self.process.stdin.write(self.key.export_public_key().strip() + b'\n')
        await self.process.stdin.drain()
        line = await asyncio.wait_for(self.process.stdout.readline(), 10)
        require(line, 'SSH server startup failed')
        hello = grants.strict_json(line)
        self.port = hello['port']
        self.pin = hello['key']
        self.identity = hashlib.sha256(self.pin.encode()).hexdigest()

    def connect(self, pin):
        known = asyncssh.import_known_hosts(f'[{LOOPBACK}]:{self.port} {pin}\n')
        return asyncssh.connect(LOOPBACK, self.port, username='lab', client_keys=[self.key],
                                known_hosts=known, agent_path=None, config=None, login_timeout=5,
                                server_host_key_algs=['ssh-ed25519'], encoding=None)

    async def call(self, request):
        async with self.connect(self.pin) as conn:
            reply = await conn.run(COMMAND, input=encode(request).encode(), timeout=44,
                                   request_pty=False, encoding=None)
        require(reply.exit_status in (0, 2), 'forced command refused')
        result = grants.strict_json(reply.stdout)
        require(type(result) is dict and ('error' in result) == (reply.exit_status == 2),
                'invalid target reply')
        return result

    def audit(self):
        path = self.directory / 'target.log'
        return path.read_text().splitlines() if path.exists() else []

    async def close(self):
        if self.process is not None and self.process.returncode is None:
            self.process.stdin.close()
            try:
                await asyncio.wait_for(self.process.wait(), 5)
            except TimeoutError:
                self.process.kill()
                await self.process.wait()
