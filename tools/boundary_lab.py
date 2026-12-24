"""Operator entry: disposable, never contacts a configured host or serving gateway."""

import argparse
import asyncio
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab_boundary import SOURCE, SSH_LIB
from inference_lab import Refused, require
from lab_boundary.supervisor import BIN, REGO, Supervisor, verify_pins


def prerequisite(ok, label):
    if not ok:
        print('MISSING OR UNSUITABLE PREREQUISITE:', label, file=sys.stderr)
        raise SystemExit(77)


def preflight():
    prerequisite(sys.platform == 'linux' and sys.version_info[:2] == (3, 11), 'Linux Python 3.11')
    prerequisite(os.getuid() != 0 and os.getuid() == os.geteuid(), 'non-root identity')
    prerequisite({name for _, name in socket.if_nameindex()} == {'lo'}, 'isolated loopback-only namespace')
    hosts = Path('/etc/hosts')
    prerequisite(hosts.is_file(), 'private sandbox hosts fixture')
    entries = [line.partition('#')[0].split() for line in hosts.read_text().splitlines()]
    prerequisite([row[0] for row in entries if 'device-lab.test' in row[1:]] == ['192.0.2.24'],
                 'sandbox-only hosts mapping: 192.0.2.24 device-lab.test')
    prerequisite(Path('/proc/self/net/tcp').exists(), 'Linux procfs for broker peer verification')
    prerequisite(BIN.is_file() and os.access(BIN, os.X_OK) and REGO.is_file(), 'staged OpenShell pair')
    verify_pins()
    prerequisite(SSH_LIB.is_dir(), 'staged AsyncSSH')
    sys.path.insert(0, str(SSH_LIB))
    try:
        import asyncssh
    except ImportError:
        prerequisite(False, 'AsyncSSH and dependencies')
    prerequisite(asyncssh.__version__ == '2.25.0' and Path(asyncssh.__file__).resolve().is_relative_to(SSH_LIB),
                 'staged AsyncSSH 2.25.0')
    prerequisite(shutil.which('openssl') and shutil.which('node') and Path('/usr/bin/python3').exists(),
                 'OpenSSL, Node and /usr/bin/python3')
    version = subprocess.check_output([shutil.which('node'), '--version'], env={}, text=True).strip()
    prerequisite(version.startswith('v24.'), 'Node 24')
    print('Verified supervisor and Rego pins; AsyncSSH 2.25.0;', version, flush=True)


def certificates(home):
    def openssl(*args):
        subprocess.run([shutil.which('openssl'), *args], cwd=home, env={'HOME': str(home)},
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.PIPE, timeout=15, check=True)
    openssl('req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-sha256', '-days', '1',
            '-subj', '/CN=Disposable Lab CA', '-addext', 'basicConstraints=critical,CA:TRUE',
            '-addext', 'keyUsage=critical,keyCertSign,cRLSign', '-keyout', 'ca.key', '-out', 'ca.pem')
    openssl('req', '-new', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=device-lab.test',
            '-keyout', 'origin.key', '-out', 'origin.csr')
    (home / 'ext').write_text('subjectAltName=DNS:device-lab.test\nbasicConstraints=CA:FALSE\n'
                              'extendedKeyUsage=serverAuth\n')
    openssl('x509', '-req', '-in', 'origin.csr', '-CA', 'ca.pem', '-CAkey', 'ca.key',
            '-CAcreateserial', '-days', '1', '-sha256', '-extfile', 'ext', '-out', 'origin.pem')
    (home / 'ca.key').unlink()


def fixtures(home):
    home.mkdir(mode=0o700)
    for sub in ('work', 'grants'):
        (home / sub).mkdir(mode=0o700)
    env = {'INFERENCE_LAB_WORK': str(home / 'work'), 'INFERENCE_LAB_GRANTS': str(home / 'grants')}
    subprocess.run([sys.executable, '-I', '-B', '-S', str(SOURCE / 'tools/prepare_offline.py')],
                   env=env, check=True, timeout=15)
    return env


async def launch(home, test):
    from lab_boundary.origin import Broker
    from lab_boundary.ssh import Target
    certificates(home)
    fixtures(home / 'target')
    target = Target(home / 'target')
    origin = Broker(home, target)
    upstream = await origin.start()
    supervisor = Supervisor(home, origin, upstream)
    try:
        await target.start()
        await supervisor.switch('recover')
        if test:
            from lab_boundary.exercise import exercise
            return await exercise(supervisor, fixtures(home / 'decoy'))
        print('READY in recover mode. Operator-only descriptor:', supervisor.descriptor, flush=True)
        print('Commands on this stdin only: tune | recover | counts | stop', flush=True)
        while True:
            cmd = await asyncio.to_thread(sys.stdin.readline)
            if not cmd or cmd.strip() == 'stop':
                return 0
            if cmd.strip() in ('tune', 'recover'):
                await supervisor.switch(cmd.strip())
                print('READY:', origin.mode, flush=True)
            elif cmd.strip() == 'counts':
                print('HTTP including preflight:', len(origin.http), 'forwarded:', origin.forwards,
                      'target executions:', sum(s.startswith('execute ') for s in target.audit()), flush=True)
    finally:
        await supervisor.stop()
        await origin.close()
        await target.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--test', action='store_true')
    modes.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    os.umask(0o077)
    try:
        preflight()
        with tempfile.TemporaryDirectory(prefix='inference-lab-') as temporary:
            sys.exit(asyncio.run(launch(Path(temporary).resolve(), args.test)))
    except Refused as exc:
        print('FAIL:', exc, file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print('FAIL:', type(exc).__name__, 'at', exc.__traceback__.tb_frame.f_code.co_name,
              '(no fallback)', file=sys.stderr)
        raise SystemExit(1)
