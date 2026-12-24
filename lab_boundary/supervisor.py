"""Only the real, digest-pinned NVIDIA supervisor can arm this route."""

import asyncio
import hashlib
import os
from pathlib import Path
import secrets
import socket
import tempfile

from boundary_bridge import tunnel
from inference_lab import encode, require
from inference_lab.boundary import LOOPBACK, policy

DEPS = Path('/opt/deps/openshell')
BIN = DEPS / 'openshell-supervisor'
REGO = DEPS / 'sandbox-policy.rego'
PINS = {BIN: '833944b7c15cb54944f75fd3c5cc3cbbd8e50470cbd5ae4102ec635fb5c3f6d7',
        REGO: '5b56c2c5108e6bf7d96f9e91ef2973a17e35c440643f074946e560647d4124ef'}


def verify_pins():
    for path, expected in PINS.items():
        with path.open('rb') as stream:
            require(hashlib.file_digest(stream, 'sha256').hexdigest() == expected,
                    'artifact hash mismatch: ' + path.name)


def probe(config, method, action):
    req = {'lane': 'cpu', 'action': action}
    if action == 'baseline':
        req['min_pct'] = 10
    data = encode({'request': req, 'session': config['session'], 'nonce': secrets.token_hex(16)})
    conn = tunnel(config, 6)
    try:
        conn.request(method, '/v1/' + action, data.encode(),
                     {'Content-Type': 'application/json', 'Connection': 'close'})
        return conn.getresponse().status
    finally:
        conn.close()


class Supervisor:
    def __init__(self, directory, origin, upstream):
        self.directory = directory
        self.origin = origin
        self.upstream = upstream
        self.descriptor = directory / 'route.json'
        self.process = None

    async def stop(self):
        self.descriptor.unlink(missing_ok=True)
        self.origin.mode = self.origin.session = self.origin.proxy = None
        if self.process and self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 5)
            except TimeoutError:
                self.process.kill()
                await self.process.wait()
        self.process = None

    async def switch(self, mode):
        await self.stop()
        verify_pins()
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        data = directory / 'policy.json'
        data.write_text(encode(policy(mode)))
        with socket.socket() as s:
            s.bind((LOOPBACK, 0))
            port = s.getsockname()[1]
        with (directory / 'supervisor.log').open('wb') as log:
            self.process = await asyncio.create_subprocess_exec(
                str(BIN), '--role', 'network-proxy', '--policy-rules', str(REGO),
                '--policy-data', str(data), '--listen', f'{LOOPBACK}:{port}',
                '--additional-ca-bundle', str(self.directory / 'ca.pem'),
                '--upstream-proxy', f'http://{LOOPBACK}:{self.upstream}',
                '--upstream-proxy-connect-by-hostname',
                env={'TMPDIR': str(directory), 'HOME': str(directory), 'RUST_LOG': 'info'},
                cwd=directory, stdin=asyncio.subprocess.DEVNULL, stdout=log, stderr=log)
        self.origin.proxy = self.process
        self.origin.session = secrets.token_hex(16)
        async with asyncio.timeout(15):
            while True:
                require(self.process.returncode is None, 'supervisor exited during startup')
                files = list(directory.glob('openshell-supervisor-*/openshell-ca.pem'))
                if len(files) == 1 and 'END CERTIFICATE' in files[0].read_text():
                    try:
                        _, writer = await asyncio.open_connection(LOOPBACK, port)
                        writer.close()
                        await writer.wait_closed()
                        break
                    except ConnectionRefusedError:
                        pass
                await asyncio.sleep(0.05)
        config = {'session': self.origin.session, 'target': self.origin.target.identity,
                  'port': port, 'mode': mode, 'ca': files[0].read_text()}
        # A positive probe reaches the TLS origin (428 = deliberately unarmed).
        # A denial must be the proxy's 403 AND leave the origin HTTP counter unchanged.
        for method, action, expected in [('POST', 'status', 428), ('DELETE', 'status', 403),
                                         ('PUT', 'baseline', 428 if mode == 'tune' else 403)]:
            before = len(self.origin.http)
            code = await asyncio.to_thread(probe, config, method, action)
            delta = len(self.origin.http) - before
            print(f'probe {mode} {method} /v1/{action}: HTTP {code}, origin requests +{delta}', flush=True)
            require(code == expected and delta == int(expected == 428), 'L7 policy not proven')
        require(self.process.returncode is None, 'supervisor unavailable')
        self.origin.mode = mode
        tmp = self.descriptor.with_suffix('.new')
        tmp.write_text(encode(config))
        os.replace(tmp, self.descriptor)
