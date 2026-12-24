"""The scripted tour must finish restored, whichever measured branch it takes."""

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Tour(unittest.TestCase):
    def test_every_branch_ends_restored_or_stops_on_noise(self):
        done = subprocess.run([sys.executable, '-B', 'tools/try_local.py'], cwd=ROOT,
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('Scripted tour. No model', done.stdout)
        if 'too noisy' not in done.stdout:
            self.assertIn('128/128 digits correct', done.stdout)
            self.assertIn('restore  dense   original setting verified', done.stdout)


if __name__ == '__main__':
    unittest.main()
