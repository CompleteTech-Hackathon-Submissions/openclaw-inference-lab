"""Contract checks only. Real enforcement requires tools/boundary_lab.py --test."""

import asyncio
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

from inference_lab import Refused
from inference_lab.boundary import HOST, METHODS, check_route, policy
from inference_lab.native import FIELDS
from lab_boundary.origin import Broker
from lab_boundary.supervisor import Supervisor


class BoundaryContracts(unittest.TestCase):
    def test_exact_allow_sets(self):
        self.assertEqual(set(METHODS), set(FIELDS))
        for mode, names in [('recover', {'status', 'restore'}), ('tune', set(FIELDS))]:
            endpoint, = policy(mode)['network_policies']['lab']['endpoints']
            self.assertEqual((endpoint['host'], endpoint['port'], endpoint['protocol'], endpoint['enforcement']),
                             ('device-lab.test', 443, 'rest', 'enforce'))
            self.assertEqual({(r['allow']['method'], r['allow']['path']) for r in endpoint['rules']},
                             {(METHODS[k], '/v1/' + k) for k in names})
        with self.assertRaises(Refused):
            policy('permissive')

    def test_status_cannot_tunnel_a_change(self):
        change = {'action': 'baseline', 'lane': 'report', 'min_pct': 20}
        check_route('PUT', '/v1/baseline', change)
        for method, path in [('POST', '/v1/status'), ('POST', '/v1/baseline'),
                             ('PUT', '/v1/status'), ('PUT', '/v1/baseline?x=1')]:
            with self.assertRaises(Refused):
                check_route(method, path, change)
        with self.assertRaises(Refused):
            check_route('PUT', '/v1/baseline', {**change, 'host': 'other.test'})

    def test_inference_actions_share_exact_policy_paths_and_lane_validation(self):
        for action, method in METHODS.items():
            request = dict(lane='inference', action=action)
            if action == 'baseline':
                request['min_pct'] = 10
            elif action != 'status':
                request['run'] = 'a' * 16
            if action in ('trial', 'keep'):
                request['choice'] = 'pooled'
            check_route(method, '/v1/' + action, request)
            with self.assertRaises(Refused):
                check_route('PUT' if method == 'POST' else 'POST', '/v1/' + action, request)
            if method == 'PUT':
                with self.assertRaises(Refused):
                    check_route('POST', '/v1/status', request)
        for lane, choice in [('cpu', 'packed'), ('report', 'pooled'), ('inference', 'cover')]:
            with self.assertRaises(Refused):
                check_route('PUT', '/v1/trial', dict(lane=lane, action='trial', choice=choice, run='a' * 16))


class ConnectChecks(unittest.IsolatedAsyncioTestCase):
    async def test_numeric_authority_never_reaches_peer_or_tls(self):
        broker = Broker.__new__(Broker)
        broker.proxy = SimpleNamespace(pid=10, returncode=None)
        broker.peer_refusals = 0
        with patch('lab_boundary.origin.supervisor_peer', return_value=False) as peer:
            for addr in ('192.0.2.24:443', HOST + ':444', HOST + ':443'):
                reader = asyncio.StreamReader()
                reader.feed_data(f'CONNECT {addr} HTTP/1.1\r\n\r\n'.encode())
                reader.feed_eof()
                writer = Mock(start_tls=AsyncMock(), drain=AsyncMock())
                await broker.handle(reader, writer)
                writer.start_tls.assert_not_called()
                writer.close.assert_called_once()
            peer.assert_called_once()
            self.assertEqual(broker.peer_refusals, 1)

    async def test_launch_requests_hostname_and_failure_leaves_no_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            origin = SimpleNamespace(mode=None, session=None, proxy=None)
            guard = Supervisor(Path(tmp), origin, 12345)
            guard.descriptor.write_text('obsolete')
            sock = Mock()
            sock.getsockname.return_value = ('127.0.0.1', 23456)
            with patch('lab_boundary.supervisor.verify_pins'), \
                 patch('lab_boundary.supervisor.socket.socket') as socket, \
                 patch('lab_boundary.supervisor.asyncio.create_subprocess_exec',
                       new_callable=AsyncMock, side_effect=OSError('fixture')) as start:
                socket.return_value.__enter__.return_value = sock
                with self.assertRaises(OSError):
                    await guard.switch('recover')
            args = start.await_args.args
            self.assertIn('--upstream-proxy-connect-by-hostname', args)
            self.assertEqual(args[args.index('--upstream-proxy') + 1], 'http://127.0.0.1:12345')
            self.assertFalse(guard.descriptor.exists())
            self.assertIsNone(origin.mode)
