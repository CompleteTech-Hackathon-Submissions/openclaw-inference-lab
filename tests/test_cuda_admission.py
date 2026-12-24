"""No real driver lookup, device, procfs or process changes."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from inference_lab import Refused, cuda
from inference_lab.cuda import admission, driver
from inference_lab.cuda.__main__ import main


class Admission(unittest.TestCase):
    def test_inspection_and_unknown_inputs_never_load(self):
        with patch('ctypes.CDLL') as load, patch.object(admission, 'check_process') as gate:
            self.assertEqual(cuda.run()['status'], 'inspection')
            self.assertEqual(cuda.run(private_disconnected=1)['reason'], 'invalid_input')
            for argv, code in [([], 0), (['--inspect'], 0), (['--run'], 2),
                               (['--run-private-disconnected', 'extra'], 2)]:
                with redirect_stdout(StringIO()) as output:
                    self.assertEqual(main(argv), code)
                result = json.loads(output.getvalue())
                self.assertIsNone(result['driver_api'])
                self.assertEqual(result['launches_attempted'], 0)
            gate.assert_not_called()
            load.assert_not_called()

    def test_process_requires_nonroot_clean_environment_and_loopback_only(self):
        with patch.object(admission, 'os') as host, patch.object(admission, 'sys') as py, \
             patch.object(Path, 'read_bytes', return_value=b'h\nh\n lo: 0\n') as net:
            py.version_info, py.platform, py.maxsize = (3, 13), 'linux', 2**63 - 1
            py.flags.ignore_environment = py.flags.no_site = py.flags.no_user_site = 1
            host.uname.return_value.machine = 'x86_64'
            host.getuid.return_value, host.getresuid.return_value = 1000, (1000,) * 3
            host.environ, host.listdir.return_value = {'CUDA_CACHE_DISABLE': '1'}, ['1']
            admission.check_process()
            with patch.dict(host.environ, LD_LIBRARY_PATH='bad'), self.assertRaisesRegex(Refused, 'clean'):
                admission.check_process()
            net.return_value += b' eth0: 0\n'
            with self.assertRaisesRegex(Refused, 'disconnected'):
                admission.check_process()
            host.getuid.return_value = 0
            with self.assertRaisesRegex(Refused, 'nonroot'):
                admission.check_process()

    def test_missing_or_redirected_driver_cannot_fall_back(self):
        with patch('ctypes.CDLL') as load, patch.object(admission, 'check_process'), \
             patch.object(Path, 'resolve', side_effect=FileNotFoundError):
            result = cuda.run(private_disconnected=True)
            self.assertEqual((result['status'], result['reason']), ('rejected', 'driver_missing'))
            self.assertEqual(result['job']['state'], 'not_run')
            with patch.object(Path, 'resolve', return_value=Path('/home/user/libcuda.so.1')):
                with self.assertRaisesRegex(Refused, 'untrusted_driver'):
                    driver.Driver()
            load.assert_not_called()

    def test_system_tree_must_be_trusted_up_to_root(self):
        path = Path('/nix/store/driver/lib/libcuda.so.580')
        def metadata(node):
            mode = stat.S_IFREG if node == path else stat.S_IFDIR
            return SimpleNamespace(st_uid=65534, st_mode=mode | 0o555)
        with patch.object(Path, 'lstat', autospec=True, side_effect=metadata), \
             patch.object(admission.os, 'statvfs') as mount:
            mount.return_value.f_flag = admission.os.ST_RDONLY
            self.assertEqual(admission._trusted(path), str(path))
            mount.side_effect = lambda p: SimpleNamespace(f_flag=0 if p == path.parent else 1)
            with self.assertRaisesRegex(Refused, 'untrusted_driver'):
                admission._trusted(path)
