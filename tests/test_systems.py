"""One-shot target and guarded contract. No connection, driver or VM."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import boundary_bridge
from inference_lab import Refused, cuda, digest, encode, grants, guest, native, systems_cuda
from inference_lab.boundary import check_route


def cuda_result(miss=None):
    report = cuda._report()
    _, batches = cuda.layout.prepare(report)

    class Synthetic:
        def take(self, arm, batch):
            report['launches_attempted'] += 1
            report['verified_readbacks'] += 1
            report['labels_checked'] += batch.count
            report['logits_checked'] += batch.count * 10
            return 1_000_000 if arm == 'A' or batch.seed == miss else 700_000

    verdict = cuda.protocol.collect(report, Synthetic(), batches)
    report.update(candidate=verdict, status='complete', cleanup='released', elapsed_ns=10**9,
                  driver_api=12000, compute_capability=[8, 6], device_count=1, multiprocessors=20,
                  free_after_workspace_mib=1000, minimum_free_mib=900)
    return report


class Systems(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.inputs, self.work = root / 'inputs', root / 'work'
        self.lab = self.work / 'systems'
        for path in (self.inputs, self.work, self.lab):
            path.mkdir(mode=0o700)
        self.enterContext(patch.dict(os.environ, INFERENCE_LAB_GRANTS=str(self.inputs),
                                     INFERENCE_LAB_WORK=str(self.work)))
        self.start = self.enterContext(patch.object(subprocess, 'Popen'))
        self.start.return_value.__enter__.return_value.poll.return_value = 0
        self.file = self.inputs / 'systems.json'
        self.grant = dict(choice='cuda_compare', run='ab' * 8, until=int(time.time()) + 600)
        self.put()

    def put(self, **changes):
        self.file.write_text(encode({**self.grant, **changes}))
        self.file.chmod(0o600)

    def status(self):
        return native.dispatch(dict(lane='systems', action='status'))

    def trial(self, **changes):
        request = dict(lane='systems', action='trial', run=self.grant['run'], choice=self.grant['choice'])
        return native.dispatch({**request, **changes})

    def test_denials_never_debit(self):
        for action in ('keep', 'restore', 'job', 'baseline', 'status'):
            with self.assertRaises(Refused):
                self.trial(action=action)
        for fields in [dict(run=True), dict(run='1'*16), dict(choice='guest_compare'),
                       dict(choice='packed'), dict(command='x'), dict(path='x'), dict(policy='tune')]:
            with self.assertRaises(Refused):
                self.trial(**fields)
        for fields in [dict(until=True), dict(until=1), dict(until=int(time.time())+90000),
                       dict(run='A'*16), dict(choice=['cuda_compare']), dict(device=0)]:
            self.put(**fields)
            self.assertEqual(self.status()['state'], 'hold')
            with self.assertRaises(Refused):
                self.trial()
        self.file.write_text('{"run":"duplicate",' + encode(self.grant)[1:])
        self.assertEqual(self.status()['state'], 'hold')
        self.put()
        self.file.chmod(0o644)
        self.assertEqual(self.status()['state'], 'hold')
        self.assertFalse(list(self.lab.iterdir()))
        self.start.assert_not_called()

    def test_guarded_binding_and_paths(self):
        route = self.inputs / 'route.json'
        config = dict(session='a'*32, target='b'*64, port=12345, ca='unused', mode='tune')
        route.write_text(encode(config))
        route.chmod(0o600)
        status = dict(lane='systems', action='status')
        trial = dict(lane='systems', action='trial', choice='cuda_compare', run=self.grant['run'])
        check_route('PUT', '/v1/trial', trial)
        with self.assertRaises(Refused):
            check_route('POST', '/v1/status', trial)
        with (patch.dict(os.environ, INFERENCE_LAB_BOUNDARY=str(route)),
              patch.object(boundary_bridge, 'tunnel') as tunnel,
              patch.object(boundary_bridge.secrets, 'token_hex', return_value='c'*32)):
            conn = tunnel.return_value
            response = conn.getresponse.return_value
            response.status = 200
            result = self.status()
            response.read.return_value = encode(dict(nonce='c'*32, session=config['session'],
                                                target=config['target'], result=result)).encode()
            self.assertEqual(boundary_bridge.invoke(status),
                             {**result, 'boundary': {'mode': 'tune', 'bound': True}})
            self.assertEqual(conn.request.call_args.args[:2], ('POST', '/v1/status'))
        self.start.assert_not_called()

    def test_cuda_receipt_survives_missing_reply_and_expiry_not_rebinding(self):
        self.assertEqual(self.status()['offers'], ['cuda_compare'])
        self.assertFalse(list(self.lab.iterdir()))
        self.start.assert_not_called()
        with patch.object(systems_cuda, '_output', return_value=cuda_result()):
            self.trial()  # discard the reply
        args, kw = self.start.call_args
        self.assertEqual(args[0], [sys.executable, '-EsSB', '-m', 'inference_lab.cuda', '--run-private-disconnected'])
        self.assertEqual(kw['env'], {'CUDA_CACHE_DISABLE': '1'})
        self.assertEqual(kw['cwd'], Path(__file__).resolve().parents[1])
        with self.assertRaises(Refused):
            self.trial()
        with patch('time.time', return_value=self.grant['until']+1):
            result = self.status()
        self.assertEqual((result['decision'], result['job']['profile']), ('qualified', 'packed'))
        self.assertTrue(result['verified'] and result['restored'] and not result['retained'])
        self.assertNotRegex(encode(result), 'sha256|driver|launches_attempted|run|device_count|until|seed')
        self.start.assert_called_once()
        self.put(until=self.grant['until']+1)
        self.assertEqual(self.status()['state'], 'hold')
        self.put()
        path = self.lab / 'receipt.json'
        record = grants.strict_json(path.read_bytes())
        record['body']['evidence']['restore']['state'] = 'unknown'
        path.write_text(encode(record))
        self.assertEqual(self.status()['state'], 'hold')
        record['checksum'] = digest(record['body'])
        path.write_text(encode(record))
        self.assertEqual(self.status()['state'], 'hold')
        path.unlink()
        self.assertEqual(self.status()['state'], 'hold')
        with self.assertRaises(Refused):
            self.trial()

    def test_interrupted_at_launch_is_spent_and_busy_status_never_waits(self):
        def interrupt(*args, **kwargs):
            self.assertTrue((self.lab / 'debit.json').is_file())
            self.assertEqual(self.status()['reason'], 'busy')
            raise KeyboardInterrupt
        self.start.side_effect = interrupt
        with self.assertRaises(KeyboardInterrupt):
            self.trial()
        self.assertEqual(self.status()['reason'], 'incomplete')
        with self.assertRaises(Refused):
            self.trial()
        self.start.assert_called_once()

    def test_fresh_miss_and_incomplete_proof_never_qualify(self):
        with patch.object(systems_cuda, '_output', return_value=cuda_result(miss=3203)):
            result = self.trial()
        self.assertEqual((result['decision'], result['job']['profile']), ('rejected', 'dense'))
        rejected = cuda_result(miss=3201)
        self.assertIsNone(systems_cuda.verify(rejected)['confirmation'])
        for change in [dict(verified_readbacks=52), dict(cleanup='unknown'), dict(retained=0),
                       dict(candidate='qualified'), dict(job={'state': 'verified'})]:
            with self.assertRaises((Refused, KeyError)):
                systems_cuda.verify({**rejected, **change})

    def prepare_guest(self):
        self.grant['choice'] = 'guest_compare'
        self.put()
        home = self.lab / 'guest'
        for path in (home, home / 'state', home / 'grant'):
            path.mkdir(mode=0o700)
        pins = dict(control=dict(release='6.1', sha256='1'*64),
                    candidate=dict(release='6.2', sha256='2'*64), init_sha256='3'*64)
        pin = home / 'grant' / 'pins.json'
        pin.write_text(encode(pins))
        pin.chmod(0o400)
        pin.parent.chmod(0o500)
        self.addCleanup(pin.parent.chmod, 0o700)
        self.enterContext(patch.object(guest, '_platform'))
        self.caps = self.enterContext(patch.object(guest, '_capabilities', return_value=None))
        self.enterContext(patch.object(guest, '_images', return_value=dict(control='6.1', candidate='6.2', init=b'')))
        self.enterContext(patch.object(guest, '_initramfs', side_effect=lambda _, token, drill: token))

        def boot(lock, release, token, pinned):
            return 'clean', f'OCG1 OK {token} {release} 60 10 60 {guest._expected_crc()} 1 2 3 4 5 6 7\n'.encode()
        self.boot = self.enterContext(patch.object(guest, '_launch', side_effect=boot))
        lab = guest.GuestLab(home)
        lab._run('prepare')
        self.assertEqual(self.status()['state'], 'hold')
        self.assertTrue(lab.act('baseline')['ok'])
        self.caps.reset_mock()
        self.boot.reset_mock()
        return lab

    def test_guest_fresh_inverse_and_read_only_status(self):
        self.prepare_guest()
        self.assertEqual(self.status()['offers'], ['guest_compare'])
        self.caps.assert_not_called()
        result = self.trial()
        self.assertEqual(result['decision'], 'trial_verified')
        self.assertTrue(result['restored'])
        self.assertNotRegex(encode(result), 'challenge|pins|release|sha256|run')
        self.assertEqual(self.status(), result)
        self.assertEqual([call.args[1] for call in self.boot.call_args_list], ['6.2', '6.1'])
        self.caps.assert_called_once()

    def test_stale_guest_write_blocks_offer_and_trial(self):
        self.prepare_guest()
        (self.lab / 'guest' / 'state' / 'boots.next').write_bytes(b'partial')
        self.assertEqual(self.status()['state'], 'hold')
        with self.assertRaises(Refused):
            self.trial()
        self.caps.assert_not_called()
        self.boot.assert_not_called()

    def test_failed_inverse_is_spent_without_a_win(self):
        self.prepare_guest()
        boot = self.boot.side_effect
        self.boot.side_effect = lambda *args: boot(*args) if args[1] == '6.2' else ('timeout', b'')
        self.assertEqual(self.trial()['state'], 'hold')
        self.assertFalse(self.status()['verified'])
        with self.assertRaises(Refused):
            self.trial()
        self.assertEqual(self.boot.call_count, 2)

    def test_pending_guest_never_reconciles_through_native_tools(self):
        lab = self.prepare_guest()
        self.boot.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            lab.act('trial')
        self.assertEqual(self.status()['state'], 'hold')
        with self.assertRaises(Refused):
            self.trial()
        self.boot.assert_called_once()
