"""Non-root, loopback-only SSH server. The operator harness owns stdin and the cwd."""

import asyncio
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab_boundary import SOURCE, SSH_LIB
sys.path.insert(0, str(SSH_LIB))
import asyncssh

from inference_lab import encode, grants, require
from inference_lab.boundary import COMMAND, LOOPBACK
from inference_lab.native import validate


def audit(event):
    with open('target.log', 'a', encoding='ascii') as stream:
        print(event, file=stream)


async def forced(process):
    if process.command != COMMAND or process.subsystem:
        audit('refused-command')
        process.exit(126)
        return
    child = None
    try:
        async with asyncio.timeout(42):
            raw = bytearray()
            while block := await process.stdin.read(2049 - len(raw)):
                raw.extend(block)
                require(len(raw) <= 2048, 'oversized RPC')
            request = grants.strict_json(bytes(raw))
            action, lane = validate(request)
            audit('execute ' + lane + ' ' + action)
            # No remote command, environment, path or shell is passed to exec.
            child = await asyncio.create_subprocess_exec(
                sys.executable, '-I', '-B', '-S', str(SOURCE / 'native_bridge.py'),
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                env={'INFERENCE_LAB_GRANTS': str(Path.cwd() / 'grants'),
                     'INFERENCE_LAB_WORK': str(Path.cwd() / 'work')})
            output, _ = await child.communicate(bytes(raw))
            require(child.returncode in (0, 2) and len(output) <= 116000, 'target failed')
            process.stdout.write(output)
            process.exit(child.returncode)
    except Exception:
        process.exit(125)
    finally:
        if child is not None and child.returncode is None:
            child.kill()
            await child.wait()


async def serve():
    require(os.getuid() != 0 and os.getuid() == os.geteuid(), 'non-root target required')
    os.umask(0o077)
    authorized = asyncssh.import_public_key(sys.stdin.buffer.readline(1024))
    host = asyncssh.generate_private_key('ssh-ed25519')

    class OnlyBroker(asyncssh.SSHServer):
        def connection_made(self, conn):
            audit('connection')

        def begin_auth(self, username):
            return True

        def public_key_auth_supported(self):
            return True

        def validate_public_key(self, username, key):
            return username == 'lab' and key == authorized

        def connection_requested(self, *args):
            return False

        def server_requested(self, *args):
            return False

    server = await asyncssh.create_server(OnlyBroker, LOOPBACK, 0, server_host_keys=[host],
                                          process_factory=forced, encoding=None, allow_pty=False,
                                          agent_forwarding=False, x11_forwarding=False, config=None)
    # Pin delivered over the operator-owned startup pipe, never learned over SSH.
    print(encode({'port': server.get_port(), 'key': host.export_public_key().decode().strip()}),
          flush=True)
    try:
        await asyncio.to_thread(sys.stdin.buffer.read, 1)  # operator closes the pipe to stop
    finally:
        server.close()
        await server.wait_closed()


if __name__ == '__main__':
    asyncio.run(serve())
