"""Optional diskless KVM lane. Operator binds GuestLab; expose only act(action)."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import selectors
import signal
import stat
import struct
import subprocess
import sys
import time
from typing import Literal, TypedDict, get_args
import zlib

if sys.platform == 'linux':
    import fcntl
    import resource

Action = Literal['status', 'baseline', 'trial', 'drill', 'recover']
QEMU = '/usr/bin/qemu-system-x86_64'
QEMU_11_SHA256 = '86b23d46eb6af7a8e0bd959b1ba76d34646c89ab69749747e58a3df3fa62083c'
SECONDS, OUTPUT, LIMIT = 30, 65536, 10
CAPS = {'baseline': 2, 'trial': 2, 'drill': 1}
ALTERNATE = ('trial', 'drill')


class Report(TypedDict):
    ok: bool
    outcome: str
    recovery_required: bool
    baseline_verified: bool
    remaining_boots: int
    pins: dict
    boots: list[dict]


class Refused(Exception):
    """Fixed public reason only, never pass through system or guest text."""


def _need(condition, reason):
    if not condition:
        raise Refused(reason)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def _decode(data):
    def unique(pairs):
        obj = dict(pairs)
        _need(len(obj) == len(pairs), 'duplicate_key')
        return obj
    try:
        obj = json.loads(data.decode('ascii'), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Refused('invalid_json') from None
    _need(type(obj) is dict, 'invalid_json')
    return obj


@contextmanager
def _directory(path, mode, parent=None):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        info = os.fstat(fd)
        _need(info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == mode, 'private_directory_required')
        yield fd
    finally:
        os.close(fd)  # last reference releases flock, including after controller death


def _read(directory, name, limit, mode=0o400):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, 'rb') as f:
        s = os.fstat(fd)
        _need(stat.S_ISREG(s.st_mode) and s.st_uid == os.geteuid() and s.st_nlink == 1
              and stat.S_IMODE(s.st_mode) == mode and 0 < s.st_size <= limit, 'invalid_file')
        data = f.read(limit + 1)
        _need(len(data) == s.st_size, 'file_changed')
        return data


def _pins(grant):
    pins = _decode(_read(grant, 'pins.json', 2048))
    _need(set(pins) == {'control', 'candidate', 'init_sha256'}, 'invalid_pins')
    hashes = [pins['init_sha256']]
    for role in ('control', 'candidate'):
        p = pins[role]
        _need(type(p) is dict and set(p) == {'sha256', 'release'} and type(p['release']) is str
              and re.fullmatch(r'[0-9][A-Za-z0-9._+~-]{0,63}', p['release']), 'invalid_release')
        hashes.append(p['sha256'])
    _need(all(type(h) is str and re.fullmatch('[0-9a-f]{64}', h) for h in hashes)
          and len(set(hashes)) == 3 and pins['control']['release'] != pins['candidate']['release'], 'invalid_pins')
    return pins


def _images(grant, pins, control_only):
    init = _read(grant, 'init', 4 << 20)
    _need(_sha(init) == pins['init_sha256'], 'init_pin')
    _need(len(init) >= 64 and init[:6] == b'\x7fELF\x02\x01' and init[16:20] == b'\x02\x00>\x00', 'invalid_init')
    ph, = struct.unpack_from('<Q', init, 32)
    size, count = struct.unpack_from('<HH', init, 54)
    _need(size == 56 and 0 < count <= 64 and ph + size * count <= len(init), 'invalid_init')
    kinds = {struct.unpack_from('<I', init, ph + size * i)[0] for i in range(count)}
    _need(1 in kinds and not kinds.intersection({2, 3}), 'static_init_required')
    images = {'init': init}
    for role in (('control',) if control_only else ('control', 'candidate')):
        image = _read(grant, role, 64 << 20)
        _need(_sha(image) == pins[role]['sha256'], role + '_pin')
        _need(len(image) >= 0x240 and image[0x1fe:0x200] == b'\x55\xaa' and image[0x202:0x206] == b'HdrS'
              and image[0x211] & 1 and image[0x236] & 1, 'invalid_bzimage')
        start = 0x200 + int.from_bytes(image[0x20e:0x210], 'little')
        release = pins[role]['release'].encode('ascii')
        end = start + len(release)
        _need(start > 0x200 and image[start:end] == release and image[end:end+1] in (b' ', b'\0'), 'release_pin')
        images[role] = image
    return images


def _initramfs(init, challenge, drill):
    """Uncompressed newc, root-owned, fixed metadata, no host cpio or device nodes."""
    archive = bytearray()
    entries = [
        ('proc', 0o40755, b'', 0, 0), ('dev', 0o40755, b'', 0, 0),
        ('dev/console', 0o20600, b'', 5, 1), ('dev/ttyS0', 0o20600, b'', 4, 64),
        ('challenge', 0o100400, challenge.encode('ascii') + (b'D' if drill else b'B'), 0, 0),
        ('init', 0o100755, init, 0, 0), ('TRAILER!!!', 0, b'', 0, 0),
    ]
    for ino, (name, mode, data, major, minor) in enumerate(entries, 1):
        fields = (ino, mode, 0, 0, 2 if stat.S_ISDIR(mode) else 1, 0, len(data),
                  0, 0, major, minor, len(name) + 1, 0)
        archive.extend(('070701' + ''.join(f'{n:08x}' for n in fields) + name + '\0').encode('ascii'))
        archive.extend(bytes(-len(archive) % 4))
        archive.extend(data)
        archive.extend(bytes(-len(archive) % 4))
    archive.extend(bytes(-len(archive) % 512))
    return archive


@contextmanager
def _sealed(data):
    fd = os.memfd_create('ocg', os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        view = memoryview(data)
        while view:
            n = os.write(fd, view)
            _need(n > 0, 'short_write')
            view = view[n:]
        os.lseek(fd, 0, os.SEEK_SET)
        fcntl.fcntl(fd, fcntl.F_ADD_SEALS, fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW |
                    fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL)
        yield fd
    finally:
        os.close(fd)


def _watch(argv, fds, seconds, *, pinned=None):
    """Single-threaded controller only. Bound both pipes, discard stderr, always reap."""
    parent = os.getpid()
    prctl = ctypes.CDLL(None).prctl

    def arm():
        # Child only: no new privileges; kill on parent death, including the fork/arm race.
        if (prctl(38, 1, 0, 0, 0) or prctl(1, signal.SIGKILL, 0, 0, 0) or os.getppid() != parent):
            os._exit(126)
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    deadline = time.monotonic() + seconds
    serial = bytearray()
    total = 0
    with selectors.DefaultSelector() as sel:
        # Execute the same open inode for the version probe and every pinned boot.
        executable = None if pinned is None else f'/proc/self/fd/{pinned}'
        if pinned is not None:
            fds = (*fds, pinned)
        p = subprocess.Popen(argv, executable=executable, cwd='/', env={'LC_ALL': 'C'}, pass_fds=fds, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             preexec_fn=arm, bufsize=0)
        try:
            sel.register(p.stdout, selectors.EVENT_READ)
            sel.register(p.stderr, selectors.EVENT_READ)
            while sel.get_map():
                left = deadline - time.monotonic()
                if left <= 0:
                    return 'timeout', bytes(serial)
                for key, _ in sel.select(left):
                    part = os.read(key.fd, min(8192, OUTPUT + 1 - total))
                    if not part:
                        sel.unregister(key.fd)
                        continue
                    total += len(part)
                    if total > OUTPUT:
                        return 'output_limit', b''
                    if key.fileobj is p.stdout:
                        serial.extend(part)
            left = deadline - time.monotonic()
            if left <= 0:
                return 'timeout', bytes(serial)
            try:
                code = p.wait(timeout=left)
            except subprocess.TimeoutExpired:
                return 'timeout', bytes(serial)
            return ('clean' if code == 0 else 'vm_exit'), bytes(serial)
        finally:
            try:
                if p.poll() is None:
                    p.kill()
                    p.wait(timeout=2)
            except (OSError, subprocess.SubprocessError):
                # A live child may still hold the lock. Do not start an inverse alongside it.
                raise Refused('reap_uncertain') from None
            finally:
                p.stdout.close()
                p.stderr.close()


def _platform():
    _need(sys.platform == 'linux' and os.uname().machine == 'x86_64' and sys.version_info >= (3, 11), 'unsupported_host')
    _need(os.getuid() != 0 and os.getresuid() == (os.getuid(),) * 3, 'nonroot_required')
    _need(len(os.listdir('/proc/self/task')) == 1, 'single_thread_required')


def _pinned_qemu(info, lifetime):
    if info.st_uid not in (0, 65534) or stat.S_IMODE(info.st_mode) != 0o555:
        return None
    try:
        fd = os.open(QEMU, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        f = lifetime.enter_context(os.fdopen(fd, 'rb'))
        opened = os.fstat(fd)
        if (os.path.samestat(info, opened) and opened.st_mode == info.st_mode and opened.st_uid == info.st_uid
                and os.fstatvfs(fd).f_flag & os.ST_RDONLY
                and hashlib.file_digest(f, 'sha256').hexdigest() == QEMU_11_SHA256):
            return fd
    except OSError:
        pass  # no proof; only the original trusted 7.2 route can still qualify
    return None


def _capabilities(lock, lifetime):
    try:
        info = os.stat(QEMU)
    except OSError:
        raise Refused('qemu_unavailable') from None
    _need(stat.S_ISREG(info.st_mode) and os.access(QEMU, os.X_OK), 'untrusted_qemu')
    pinned = _pinned_qemu(info, lifetime)
    legacy = info.st_uid == 0 and not info.st_mode & 0o6022
    _need(pinned is not None or legacy, 'untrusted_qemu')
    try:
        kvm = os.open('/dev/kvm', os.O_RDWR | os.O_NOFOLLOW)
    except OSError:
        raise Refused('kvm_unavailable') from None
    try:
        s = os.fstat(kvm)
        _need(stat.S_ISCHR(s.st_mode) and s.st_rdev == os.makedev(10, 232)
              and fcntl.ioctl(kvm, 0xae00) == 12, 'unsupported_kvm')
    finally:
        os.close(kvm)
    with _sealed(b'probe') as fd:
        _need(os.path.isfile(f'/proc/self/fd/{fd}'), 'memfd_required')
    exit_kind, version = _watch([QEMU, '-no-user-config', '-version'], (lock,), 3, pinned=pinned)
    matches = (version.partition(b'\n')[0] == b'QEMU emulator version 11.1.2' if pinned is not None
               else re.match(rb'QEMU emulator version 7\.2(?:\.|\s)', version))
    _need(exit_kind == 'clean' and matches, 'unsupported_qemu')
    return pinned


def _launch(lock, kernel, ramdisk, pinned=None):
    with _sealed(kernel) as k, _sealed(ramdisk) as r:
        args = [QEMU, '-no-user-config', '-nodefaults', '-machine', 'pc-i440fx-7.2,accel=kvm',
                '-cpu', 'qemu64', '-smp', '1', '-m', '384M', '-display', 'none', '-nic', 'none',
                '-monitor', 'none', '-parallel', 'none', '-serial', 'stdio', '-no-reboot',
                '-kernel', f'/proc/self/fd/{k}', '-initrd', f'/proc/self/fd/{r}',
                '-append', 'console=ttyS0,115200n8 quiet loglevel=0 rdinit=/init panic=-1']
        return _watch(args, (lock, k, r), SECONDS, pinned=pinned)


def _expected_crc():
    # Independent oracle: build each block from its 256-byte period.
    crc = 0
    for block in range(1024):
        offset = 31 * block + block // 256
        row = bytes((17 * i + offset) & 255 for i in range(256))
        crc = zlib.crc32(row * 16, crc)
    return f'{crc:08x}'


def _assess(exit_kind, serial, challenge, release, drill):
    if len(serial) > OUTPUT:
        return {'result': 'output_limit'}
    identity = challenge.encode('ascii') + b' ' + release.encode('ascii')
    frames = re.findall(rb'^OCG1 ([^\r\n]*)\r?\n', serial, re.M)
    unique = serial.count(b'OCG1') == 1 and len(frames) == 1
    if exit_kind != 'clean':
        if exit_kind == 'timeout' and drill and unique and frames[0] == b'STALL ' + identity:
            return {'result': 'timeout', 'stall_verified': True}
        return {'result': exit_kind}
    if not unique or drill:
        return {'result': 'missing_or_ambiguous_witness'}
    prefix = b'OK ' + identity + b' '
    if not frames[0].startswith(prefix):
        return {'result': 'wrong_witness'}
    fields = frames[0][len(prefix):].split(b' ')
    if len(fields) != 11 or fields[:3] != [b'60', b'10', b'60']:
        return {'result': 'bad_readback'}
    crc = _expected_crc()
    if fields[3] != crc.encode('ascii'):
        return {'result': 'bad_digest'}
    if not all(re.fullmatch(rb'[1-9][0-9]{0,10}', n) for n in fields[4:]):
        return {'result': 'bad_samples'}
    samples = list(map(int, fields[4:]))
    if sum(samples) >= SECONDS * 10**9:
        return {'result': 'bad_samples'}
    return {'result': 'verified', 'observed_release': release,
            'vm.swappiness': dict(zip(('before', 'after', 'restored'), map(int, fields[:3]))),
            'pipe': {'bytes_per_sample': 4194304, 'unit': 'ns', 'samples': samples, 'crc32': crc}}


def _commit(state, pins, boots):
    # Bounded snapshot. Either the previous complete prefix or this one is visible.
    body = {'format': 1, 'pins': pins, 'boots': boots}
    body['checksum'] = _sha(_encode(body))
    try:
        os.unlink('boots.next', dir_fd=state)  # stale scratch after interrupted replacement
    except FileNotFoundError:
        pass
    fd = os.open('boots.next', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=state)
    with os.fdopen(fd, 'wb') as f:
        f.write(_encode(body) + b'\n')
        f.flush()
        os.fsync(fd)
    os.replace('boots.next', 'boots.json', src_dir_fd=state, dst_dir_fd=state)
    os.fsync(state)


def _history(state, pins):
    data = _decode(_read(state, 'boots.json', OUTPUT, 0o600))
    check = data.pop('checksum', None)
    _need(check == _sha(_encode(data)) and data.get('format') == 1 and data.get('pins') == pins
          and type(data.get('boots')) is list and len(data['boots']) <= LIMIT, 'journal_mismatch')
    return data['boots']


def _attempt(state, pins, boots, images, pinned, step):
    role = 'candidate' if step in ALTERNATE else 'control'
    token = secrets.token_hex(16)
    commitment = _sha(token.encode('ascii'))
    _need(len(boots) < LIMIT and all(b['challenge_sha256'] != commitment for b in boots), 'intent_refused')
    record = {'step': step, 'kernel': role, 'challenge_sha256': commitment, 'result': 'pending'}
    boots.append(record)
    _commit(state, pins, boots)  # includes the debit, before even constructing the VM
    drill = step == 'drill'
    start = time.monotonic_ns()
    try:
        kind, serial = _launch(state, images[role], _initramfs(images['init'], token, drill), pinned)
    except (OSError, subprocess.SubprocessError):
        kind, serial = 'launch_failed', b''
    record['wall_ms'] = (time.monotonic_ns() - start) // 1_000_000
    record.update(_assess(kind, serial, token, pins[role]['release'], drill))
    _commit(state, pins, boots)
    return record


def snapshot(home: Path):
    """Read pinned history only. Unlike act('status'), never probe or reconcile."""
    with (_directory(home, 0o700) as root,
          _directory('state', 0o700, root) as state,
          _directory('grant', 0o500, root) as grant):
        fcntl.flock(state, fcntl.LOCK_SH | fcntl.LOCK_NB)
        _need(os.listdir(state) == ['boots.json'], 'uncertain_journal')
        pins = _pins(grant)
        return {'pins': pins, 'boots': _history(state, pins)}


class GuestLab:
    """Operator constructs this in a dedicated single-threaded process, outside agent input."""

    def __init__(self, home: Path, *, expected_baseline=None):
        self._home = home.absolute()
        self._expected_baseline = expected_baseline

    def act(self, action: Action) -> Report:
        _need(type(action) is str and action in get_args(Action), 'invalid_action')
        return self._run(action)

    def _run(self, action):
        _platform()
        with (_directory(self._home, 0o700) as root,
              _directory('state', 0o700, root) as state,
              _directory('grant', 0o500, root) as grant, ExitStack() as lifetime):
            try:
                fcntl.flock(state, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Refused('busy') from None
            pins = _pins(grant)
            preparing = action == 'prepare'
            if preparing:
                _need(not os.listdir(state), 'not_empty')
            boots = [] if preparing else _history(state, pins)
            if self._expected_baseline is not None:
                # A guarded trial cannot turn into automatic recovery, even on a race.
                _need(action == 'trial' and os.listdir(state) == ['boots.json']
                      and len(boots) == 1 and boots[0]['step'] == 'baseline'
                      and boots[0]['kernel'] == 'control' and boots[0]['result'] == 'verified'
                      and _encode({'pins': pins, 'boots': boots}) == _encode(self._expected_baseline),
                      'baseline_changed')
            last = boots[-1] if boots else None
            unfinished = last and (last['result'] == 'pending' or last['step'] in ALTERNATE)
            images = _images(grant, pins, unfinished or action == 'recover')
            pinned = _capabilities(state, lifetime)

            def blocked():
                return bool(boots and (boots[-1]['kernel'] != 'control' or boots[-1]['result'] != 'verified'))

            def baseline():
                return any(b['step'] == 'baseline' and b['result'] == 'verified' for b in boots)

            def report(outcome, ok=False):
                return Report(ok=ok, outcome=outcome, recovery_required=blocked(), baseline_verified=baseline(),
                              remaining_boots=LIMIT - len(boots), pins=pins, boots=boots)

            def boot(step):
                return _attempt(state, pins, boots, images, pinned, step)

            if preparing:
                _commit(state, pins, boots)
                return report('prepared', True)
            if unfinished:
                # Never resume the requested operation, even if it was another trial.
                if last['result'] == 'pending':
                    last['result'] = 'interrupted'
                if len(boots) == LIMIT:
                    _commit(state, pins, boots)
                    return report('budget_exhausted')
                boot('reconcile')
                if blocked():
                    return report('recovery_failed')
                return report('reconciled', action in ('status', 'recover'))
            if blocked() and action != 'recover':
                return report('recovery_required')
            if action == 'status':
                return report('ready', True)
            if action in ALTERNATE and not baseline():
                return report('baseline_required')
            # Reserve an inverse AND one spare control slot on candidate admission.
            if (LIMIT - len(boots) < (3 if action in ALTERNATE else 1) or
                    (action in CAPS and sum(b['step'] == action for b in boots) >= CAPS[action])):
                return report('budget_exhausted')
            record = boot(action)
            if action in ALTERNATE:
                boot('inverse')  # independent fresh original, even on timeout or invalid output
                if blocked():
                    return report('recovery_failed')
                if record.get('stall_verified'):
                    return report('watchdog_recovered', True)
                return report('trial_verified' if record['result'] == 'verified' else 'rejected_recovered',
                              record['result'] == 'verified')
            if blocked():
                return report('recovery_failed' if action == 'recover' else 'baseline_failed')
            return report('recovered' if action == 'recover' else 'baseline_verified', True)


def main(argv: list[str]) -> int:
    try:
        _need(len(argv) == 1, 'invalid_action')
        lab = GuestLab(Path.cwd())
        result = lab._run('prepare') if argv[0] == 'prepare' else lab.act(argv[0])
    except Refused as error:
        result = {'ok': False, 'outcome': str(error)}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        result = {'ok': False, 'outcome': 'unavailable_or_invalid_state'}
    print(_encode(result).decode('ascii'))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
