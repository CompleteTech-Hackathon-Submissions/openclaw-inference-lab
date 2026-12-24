"""OC-033. Synthetic bytes and subprocess doubles only; never invoke QEMU, gcc or init."""
from contextlib import ExitStack, nullcontext
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

from inference_lab import guest as vm


def bz(release):
    data = bytearray(1024)
    data[0x1fe:0x200] = b'\x55\xaa'
    data[0x202:0x206] = b'HdrS'
    data[0x20e:0x210] = b'\0\x01'
    data[0x211] = data[0x236] = 1
    data[768:768+len(release)] = release.encode('ascii')
    return bytes(data)


def elf():
    data = bytearray(120)
    data[:6] = b'\x7fELF\x02\x01'
    data[16:20] = b'\x02\x00>\x00'
    struct.pack_into('<Q', data, 32, 64)
    struct.pack_into('<HH', data, 54, 56, 1)
    struct.pack_into('<I', data, 64, 1)
    return bytes(data)


def unpack(archive):
    pos, entries = 0, {}
    while True:
        if archive[pos:pos+6] != b'070701':
            raise AssertionError('bad newc offset')
        h = [int(archive[i:i+8], 16) for i in range(pos+6, pos+110, 8)]
        pos += 110
        name = archive[pos:pos+h[11]-1].decode('ascii')
        pos = (pos + h[11] + 3) & ~3
        if name == 'TRAILER!!!':
            return entries
        entries[name] = (h[1], h[9:11], bytes(archive[pos:pos+h[6]]))
        pos = (pos + h[6] + 3) & ~3


def line(token, release, crc):
    return f'OCG1 OK {token} {release} 60 10 60 {crc} 11 12 13 14 15 16 17\r\n'.encode()


class Protocol(unittest.TestCase):
    def test_oracle_and_rejections(self):
        # Construct the full byte stream separately from the controller's periodic oracle.
        payload = bytes((17*j + 31*(j//4096) + (j >> 20)) & 255 for j in range(4194304))
        crc = f'{zlib.crc32(payload):08x}'
        token, release = 'd'*32, '6.1+test'
        good = line(token, release, crc)
        check = lambda data, kind='clean': vm._assess(kind, data, token, release, False)['result']
        self.assertEqual(check(good), 'verified')
        for data, reason in [
            (line('a'*32, release, crc), 'wrong_witness'), (line(token, '6.1', crc), 'wrong_witness'),
            (good + good, 'missing_or_ambiguous_witness'), (good[:-2], 'missing_or_ambiguous_witness'),
            (good + b'OCG1', 'missing_or_ambiguous_witness'), (b'', 'missing_or_ambiguous_witness'),
            (good.replace(b'10 60', b'10 10'), 'bad_readback'), (line(token, release, 'notcrc'), 'bad_digest'),
            (good.replace(b' 12 ', b' 0 '), 'bad_samples'), (good.replace(b' 12 ', b' 99999999999 '), 'bad_samples'),
            (b'x' * (vm.OUTPUT + 1), 'output_limit')]:
            with self.subTest(reason):
                self.assertEqual(check(data), reason)
        self.assertEqual(check(good, 'vm_exit'), 'vm_exit')
        self.assertEqual(check(good, 'timeout'), 'timeout')
        self.assertNotIn('stall_verified', vm._assess('timeout', good, token, release, True))

    def test_unsupported_host_and_root_before_effects(self):
        with patch.object(vm.sys, 'platform', 'other'), self.assertRaisesRegex(vm.Refused, 'unsupported_host'):
            vm.GuestLab(Path('.')).act('status')
        with (patch.object(vm.os, 'uname', return_value=Mock(machine='x86_64')),
              patch.object(vm.os, 'getuid', return_value=0), self.assertRaisesRegex(vm.Refused, 'nonroot')):
            vm._platform()

    def test_fixed_one_shot_argv(self):
        with (patch.object(vm, '_sealed', side_effect=[nullcontext(15), nullcontext(16)]),
              patch.object(vm, '_watch') as run):
            vm._launch(14, b'kernel', b'archive')
        args, fds, limit = run.call_args.args
        self.assertEqual((fds, limit), ((14, 15, 16), 30))
        self.assertEqual(args[0], '/usr/bin/qemu-system-x86_64')
        for flag, value in [('-nic', 'none'), ('-display', 'none'), ('-monitor', 'none'), ('-smp', '1'),
                            ('-m', '384M'), ('-initrd', '/proc/self/fd/16'), ('-kernel', '/proc/self/fd/15')]:
            self.assertEqual(args[args.index(flag)+1], value)
        self.assertTrue({'-no-user-config', '-no-reboot', '-nodefaults', 'pc-i440fx-7.2,accel=kvm'} <= set(args))
        self.assertFalse({'-drive', '-netdev', '-virtfs', '-qmp', '-fsdev', '-device', '-readconfig'} & set(args))

    def test_external_watchdog_kills_and_reaps_on_deadline_and_stderr_flood(self):
        for seconds, expected in [(0, 'timeout'), (3, 'output_limit')]:
            proc = Mock()
            proc.poll.return_value = None
            for stream in ('stdout', 'stderr'):
                read, write = os.pipe()
                os.write(write, b'x' if stream == 'stdout' else b'12345')
                os.close(write)
                setattr(proc, stream, os.fdopen(read, 'rb', buffering=0))
            with patch.object(vm.subprocess, 'Popen', return_value=proc) as popen, patch.object(vm, 'OUTPUT', 4):
                self.assertEqual(vm._watch([vm.QEMU], (), seconds)[0], expected)
                self.assertEqual(popen.call_args.kwargs['env'], {'LC_ALL': 'C'})
                self.assertTrue(callable(popen.call_args.kwargs['preexec_fn']))
            proc.kill.assert_called_once()
            proc.wait.assert_called_once_with(timeout=2)


class Admission(unittest.TestCase):
    def admit(self, *, uid=65534, mode=0o100555, executable=True, mount=os.ST_RDONLY,
              symlink=False, swapped=False, data=b'approved', version='11.1.2'):
        info = Mock(st_uid=uid, st_mode=mode, st_dev=1, st_ino=2)
        opened = Mock(st_uid=uid, st_mode=mode, st_dev=1, st_ino=3) if swapped else info
        kvm = Mock(st_mode=0o20660, st_rdev=os.makedev(10, 232))

        def open_fixed(path, flags):
            if path == '/dev/kvm':
                return 42
            self.assertEqual(path, '/usr/bin/qemu-system-x86_64')
            self.assertTrue(flags & os.O_NOFOLLOW)
            if symlink:
                raise OSError('symlink')
            return 41

        banner = f'QEMU emulator version {version}\nCopyright\n'.encode()
        self.probe = Mock(return_value=('clean', banner))
        with (patch.object(vm, 'QEMU_11_SHA256', hashlib.sha256(b'approved').hexdigest()),
              patch.object(vm.os, 'stat', return_value=info), patch.object(vm.os, 'access', return_value=executable),
              patch.object(vm.os, 'open', side_effect=open_fixed), patch.object(vm.os, 'close'),
              patch.object(vm.os, 'fdopen', return_value=BytesIO(data)),
              patch.object(vm.os, 'fstat', side_effect=lambda fd: opened if fd == 41 else kvm),
              patch.object(vm.os, 'fstatvfs', return_value=Mock(f_flag=mount), side_effect=OSError if mount is None else None),
              patch.object(vm.fcntl, 'ioctl', return_value=12), patch.object(vm.os.path, 'isfile', return_value=True),
              patch.object(vm, '_sealed', return_value=nullcontext(43)), patch.object(vm, '_watch', self.probe),
              ExitStack() as lifetime):
            fd = vm._capabilities(40, lifetime)
            self.probe.assert_called_once_with([vm.QEMU, '-no-user-config', '-version'], (40,), 3, pinned=fd)
            return fd

    def test_exact_pin_and_legacy_are_separate(self):
        self.assertEqual(vm.QEMU_11_SHA256, '86b23d46eb6af7a8e0bd959b1ba76d34646c89ab69749747e58a3df3fa62083c')
        for uid in (0, 65534):
            self.assertEqual(self.admit(uid=uid), 41)
        self.assertIsNone(self.admit(uid=0, mode=0o100755, mount=0, version='7.2.9 (distribution)'))
        self.assertIsNone(self.admit(uid=0, data=b'legacy', version='7.2'))
        for case in [dict(version='11.1.20'), dict(version='11.1.2-rc1'), dict(version='7.2.0'),
                     dict(uid=0, version='7.2.0'), dict(uid=0, data=b'other'), dict(uid=0, mount=0),
                     dict(uid=0, mode=0o100755), dict(uid=0, symlink=True)]:
            with self.subTest(case), self.assertRaisesRegex(vm.Refused, 'unsupported_qemu'):
                self.admit(**case)

    def test_untrusted_files_never_reach_version_probe(self):
        for case in [dict(data=b'substitute'), dict(mount=0), dict(mount=None), dict(symlink=True),
                     dict(swapped=True), dict(uid=1000), dict(mode=0o100755), dict(mode=0o40555),
                     dict(executable=False), dict(uid=0, mode=0o100777, version='7.2'),
                     dict(data=b'legacy', version='7.2')]:
            with self.subTest(case), self.assertRaisesRegex(vm.Refused, 'untrusted_qemu'):
                self.admit(**case)
            self.probe.assert_not_called()

    def test_pinned_boot_executes_verified_descriptor(self):
        with (patch.object(vm, '_sealed', side_effect=[nullcontext(15), nullcontext(16)]),
              patch.object(vm.selectors, 'DefaultSelector') as selector, patch.object(vm.subprocess, 'Popen') as start):
            selector.return_value.__enter__.return_value.get_map.return_value = {}
            start.return_value.wait.return_value = 0
            vm._launch(14, b'kernel', b'archive', 41)
            self.assertEqual(start.call_args.args[0][0], vm.QEMU)
            self.assertEqual(start.call_args.kwargs['executable'], '/proc/self/fd/41')
            self.assertEqual(start.call_args.kwargs['pass_fds'], (14, 15, 16, 41))


class Controller(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.grant = self.home / 'grant'
        self.grant.mkdir(mode=0o700)
        self.addCleanup(self.grant.chmod, 0o700)
        self.state = self.home / 'state'
        self.state.mkdir(mode=0o700)
        self.log = self.state / 'boots.json'
        self.pins = {'init_sha256': vm._sha(elf())}
        self.stage('init', elf())
        for role, release in [('control', '6.2+original'), ('candidate', '6.1+other')]:
            self.stage(role, bz(release))
            self.pins[role] = dict(release=release, sha256=vm._sha(bz(release)))
        self.stage('pins.json', vm._encode(self.pins))
        self.grant.chmod(0o500)
        self.lab = vm.GuestLab(self.home)
        self.enterContext(patch.object(vm, '_platform'))
        self.caps = self.enterContext(patch.object(vm, '_capabilities', return_value=None))
        self.launch = self.enterContext(patch.object(vm, '_launch', side_effect=self.fake))
        self.enterContext(patch.object(vm.secrets, 'token_hex', side_effect=lambda n: f'{len(self.history())+1:032x}'))
        self.effects = []
        self.assertEqual(self.lab._run('prepare')['outcome'], 'prepared')

    def stage(self, name, data):
        path = self.grant / name
        if path.exists():
            path.chmod(0o600)
        path.write_bytes(data)
        path.chmod(0o400)

    def history(self):
        return json.loads(self.log.read_bytes())['boots']

    def fake(self, lock, image, ramdisk, pinned):
        last = self.history()[-1]
        self.assertEqual(last['result'], 'pending')
        release = self.pins[last['kernel']]['release']
        self.assertEqual(image, bz(release))
        entries = unpack(ramdisk)
        self.assertEqual(set(entries), {'proc', 'dev', 'dev/console', 'dev/ttyS0', 'challenge', 'init'})
        self.assertEqual(entries['dev/ttyS0'][:2], (0o20600, [4, 64]))
        self.assertEqual(entries['init'], (0o100755, [0, 0], elf()))
        data = entries['challenge'][2]
        self.assertEqual(data[-1:], b'D' if last['step'] == 'drill' else b'B')
        token = data[:-1].decode()
        self.assertEqual(hashlib.sha256(data[:-1]).hexdigest(), last['challenge_sha256'])
        effect = self.effects.pop(0) if self.effects else 'good'
        if effect == 'die':
            os._exit(77)  # isolated forked test controller only
        if effect == 'stall':
            return 'timeout', f'OCG1 STALL {token} {release}\n'.encode()
        if effect == 'timeout':
            return 'timeout', b''
        if effect == 'wrong':
            release = '6.3+wrong'
        return 'clean', b'private diagnostic\n' + line(token, release, vm._expected_crc())

    def test_strict_actions_pins_and_lock(self):
        before = self.log.read_bytes()
        for action in ('prepare', 'TRIAL', 'trial ', 'trial --flag', 1, None, {'action': 'trial'}):
            with self.assertRaises(vm.Refused):
                self.lab.act(action)
        with self.assertRaisesRegex(vm.Refused, 'not_empty'):
            self.lab._run('prepare')
        with vm._directory(self.state, 0o700) as fd:
            vm.fcntl.flock(fd, vm.fcntl.LOCK_EX)
            with self.assertRaisesRegex(vm.Refused, 'busy'):
                self.lab.act('baseline')
        self.stage('candidate', b'changed')
        with self.assertRaisesRegex(vm.Refused, 'candidate_pin'):
            self.lab.act('baseline')
        self.stage('pins.json', b'{"control":{"release":"a","release":"b"}}')
        with self.assertRaisesRegex(vm.Refused, 'duplicate_key'):
            self.lab.act('status')
        self.pins['control']['release'] = '6.3'
        self.stage('pins.json', vm._encode(self.pins))
        with self.assertRaisesRegex(vm.Refused, 'journal_mismatch'):
            self.lab.act('status')
        self.assertEqual(before, self.log.read_bytes())
        self.launch.assert_not_called()

    def test_no_boot_when_kvm_unavailable_or_journal_corrupt(self):
        self.caps.side_effect = vm.Refused('unsupported_kvm')
        with self.assertRaisesRegex(vm.Refused, 'unsupported_kvm'):
            self.lab.act('baseline')
        self.assertEqual(self.history(), [])
        self.log.write_bytes(self.log.read_bytes().replace(b'"format":1', b'"format":2'))
        with self.assertRaisesRegex(vm.Refused, 'journal_mismatch'):
            self.lab.act('trial')
        self.launch.assert_not_called()

    def test_trial_round_trip_and_evidence(self):
        self.assertEqual(self.lab.act('trial')['outcome'], 'baseline_required')
        self.assertTrue(self.lab.act('baseline')['ok'])
        result = self.lab.act('trial')
        self.assertEqual(result['outcome'], 'trial_verified')
        boots = self.history()
        self.assertEqual([b['kernel'] for b in boots], ['control', 'candidate', 'control'])
        self.assertEqual(len({b['challenge_sha256'] for b in boots}), 3)
        self.assertEqual(boots[1]['vm.swappiness'], dict(before=60, after=10, restored=60))
        self.assertEqual(boots[1]['pipe']['samples'], list(range(11, 18)))
        self.assertNotIn(b'private diagnostic', self.log.read_bytes())
        self.assertEqual(vm.GuestLab(self.home).act('status')['boots'], boots)
        self.assertEqual(self.launch.call_count, 3)

    def test_timeout_and_drill_both_force_control(self):
        self.lab.act('baseline')
        self.effects = ['timeout', 'good', 'stall', 'good']
        r = self.lab.act('trial')
        self.assertEqual((r['ok'], r['outcome']), (False, 'rejected_recovered'))
        r = self.lab.act('drill')
        self.assertEqual(r['outcome'], 'watchdog_recovered')
        self.assertEqual([b['result'] for b in r['boots']], ['verified', 'timeout', 'verified', 'timeout', 'verified'])
        self.assertEqual(self.lab.act('drill')['outcome'], 'budget_exhausted')

    def test_wrong_witness_and_failed_inverse_lock_until_verified_recovery(self):
        self.lab.act('baseline')
        self.effects = ['wrong', 'timeout', 'wrong', 'good']
        r = self.lab.act('trial')
        self.assertTrue(r['recovery_required'])
        self.assertEqual(r['boots'][-2]['result'], 'wrong_witness')
        for action in ('status', 'baseline', 'trial', 'drill'):
            self.assertEqual(vm.GuestLab(self.home).act(action)['outcome'], 'recovery_required')
        self.assertEqual(self.launch.call_count, 3)
        self.assertFalse(self.lab.act('recover')['ok'])
        self.assertFalse(self.lab.act('trial')['ok'])
        self.assertEqual(self.lab.act('recover')['outcome'], 'recovered')
        self.assertTrue(self.lab.act('trial')['ok'])
        self.assertEqual(self.lab.act('trial')['outcome'], 'budget_exhausted')

    def test_process_death_consumes_intent_and_next_action_only_reconciles(self):
        self.lab.act('baseline')
        pid = os.fork()
        if pid == 0:
            try:
                self.effects = ['die']
                self.lab.act('trial')
            finally:
                os._exit(78)
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 77)
        self.assertEqual(self.history()[-1]['result'], 'pending')
        r = vm.GuestLab(self.home).act('trial')
        self.assertEqual((r['ok'], r['outcome']), (False, 'reconciled'))
        self.assertEqual([b['step'] for b in r['boots']], ['baseline', 'trial', 'reconcile'])
        self.assertEqual(r['boots'][1]['result'], 'interrupted')
        self.assertEqual(r['remaining_boots'], vm.LIMIT - 3)

    def test_uncertain_reap_stops_before_inverse_and_keeps_intent(self):
        self.lab.act('baseline')
        proc = Mock()
        proc.poll.return_value = None
        proc.kill.side_effect = PermissionError
        for stream in ('stdout', 'stderr'):
            read, write = os.pipe()
            os.close(write)
            setattr(proc, stream, os.fdopen(read, 'rb', buffering=0))
        self.launch.side_effect = lambda *_: vm._watch([vm.QEMU], (), 0)
        with (patch.object(vm.subprocess, 'Popen', return_value=proc),
              self.assertRaisesRegex(vm.Refused, 'reap_uncertain')):
            self.lab.act('trial')
        self.assertEqual([b['result'] for b in self.history()], ['verified', 'pending'])
        self.assertEqual(self.launch.call_count, 2)

    def test_crash_between_result_and_inverse_then_failed_reconcile(self):
        self.lab.act('baseline')
        attempt = vm._attempt
        def stop(*args):
            if args[-1] == 'inverse':
                raise KeyboardInterrupt
            return attempt(*args)
        with patch.object(vm, '_attempt', side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.lab.act('trial')
        self.assertEqual(self.history()[-1]['result'], 'verified')
        self.effects = ['timeout']
        self.assertEqual(self.lab.act('status')['outcome'], 'recovery_failed')
        self.assertEqual(self.lab.act('trial')['outcome'], 'recovery_required')

    def test_global_budget_reserves_inverse_and_spare(self):
        self.lab.act('baseline')
        for _ in range(vm.LIMIT - 3):
            self.assertTrue(self.lab.act('recover')['ok'])
        self.assertEqual(self.lab.act('trial')['outcome'], 'budget_exhausted')
        for _ in range(2):
            self.lab.act('recover')
        self.assertEqual(self.lab.act('recover')['outcome'], 'budget_exhausted')
        self.assertEqual(self.launch.call_count, vm.LIMIT)
