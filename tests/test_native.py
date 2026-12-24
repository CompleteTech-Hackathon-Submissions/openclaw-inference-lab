"""Operator-created disposable grants. Synthetic decisions here are not speed evidence."""

import gzip
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from inference_lab import Refused, compression, measure
from inference_lab.native import dispatch
from tools.prepare_offline import prepare


class GrantedLab(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.inputs, self.work = root / "inputs", root / "work"
        for folder in (self.inputs, self.work):
            folder.mkdir(mode=0o700)
        env = patch.dict(os.environ, INFERENCE_LAB_GRANTS=str(self.inputs), INFERENCE_LAB_WORK=str(self.work))
        env.start()
        self.addCleanup(env.stop)
        prepare()

    def call(self, action, lane="cpu", **fields):
        return dispatch({"action": action, "lane": lane, **fields})

    def update_grant(self, **fields):
        path = self.inputs / "cpu.json"
        data = json.loads(path.read_bytes())
        data.update(fields)
        path.chmod(0o600)
        path.write_text(json.dumps(data))
        path.chmod(0o400)

    def start(self, **fields):
        # Isolate transition tests from scheduling, not from compression or decoding.
        with patch.object(measure, "stable", return_value=True), \
             patch.object(os, "sched_getaffinity", return_value=set(range(4))):
            return self.call("baseline", min_pct=15, **fields)

    def verdict(self, action, run, choice, passed=True):
        with patch.object(compression, "compare", return_value={"passed": passed}):
            return self.call(action, run=run, choice=choice)

    def test_successive_controls_and_real_followup_job_then_expired_undo(self):
        self.assertFalse(self.call("status")["initialized"])
        first = self.start()
        self.assertEqual(first["baseline"]["control_workers"], 1)
        run = first["run"]
        trial = self.verdict("trial", run, "2")
        self.assertEqual(trial["active"], first["original"])
        self.verdict("keep", run, "2")
        second = self.start(run=run)
        self.assertEqual(second["baseline"]["control_workers"], 2)
        self.assertEqual(second["baseline"]["offers"], ["3", "4"])
        with self.assertRaisesRegex(Refused, "stale"):
            self.call("trial", run=run, choice="3")
        run = second["run"]
        self.verdict("trial", run, "3")
        self.verdict("keep", run, "3")
        kept = self.call("status")
        self.assertEqual(kept["verified"], kept["active"])
        self.assertNotEqual(kept["active"], first["original"])
        receipt = self.call("job", run=run)
        self.assertEqual(receipt["workers"], 3)
        self.assertNotEqual(receipt["input_sha256"], first["sample_sha256"])
        output = (self.work / "out" / "job.gz").read_bytes()
        self.assertEqual(gzip.decompress(output), (self.inputs / "job.bin").read_bytes())
        with patch("time.time", return_value=kept["grant"]["until"] + 1):
            with self.assertRaisesRegex(Refused, "expired"):
                self.call("job", run=run)
            self.call("restore", run=run)
            after = self.call("status")
            self.assertEqual(after["workers"], 1)
            self.assertEqual(after["verified"], first["original"])
            self.assertTrue(after["closed"])

    def test_failed_confirmation_preserves_previous_retained_profile(self):
        run = self.start()["run"]
        self.verdict("trial", run, "2")
        old = self.verdict("keep", run, "2")["active"]
        run = self.start(run=run)["run"]
        self.verdict("trial", run, "4")
        self.verdict("keep", run, "4", False)
        status = self.call("status")
        self.assertEqual(status["workers"], 2)
        self.assertEqual(status["verified"], old)
        self.assertEqual(status["event"]["outcome"], "rolled_back")
        with self.assertRaises(Refused):
            self.start(run=run)

    def test_replay_cross_lane_and_missing_authority(self):
        self.update_grant(allow_keep=False, allow_job=False, max_workers=2, min_pct=15)
        with self.assertRaisesRegex(Refused, "minimum"):
            self.call("baseline", min_pct=10)
        run = self.start()["run"]
        with self.assertRaises(Refused):
            self.call("trial", run=run, choice="3")
        with self.assertRaises(Refused):
            self.call("trial", run=run, choice="cover")
        self.verdict("trial", run, "2")
        for action in ("keep", "trial"):
            with self.assertRaises(Refused):
                self.call(action, run=run, choice="2")
        with self.assertRaises(Refused):
            self.call("job", run=run)
        with self.assertRaises(Refused):
            self.start()
        self.assertEqual(self.call("status")["workers"], 1)

    def test_bad_fields_rebinding_and_input_substitution(self):
        for fields in ({"path": "x"}, {"args": []}, {"command": "ignored"}):
            with self.assertRaises(Refused):
                self.call("status", **fields)
        with self.assertRaises(Refused):
            self.call("baseline", min_pct=True)
        self.start()
        self.update_grant(max_workers=3)
        with self.assertRaisesRegex(Refused, "grant changed"):
            self.call("status")
        (self.inputs / "sample.bin").unlink()
        (self.inputs / "sample.bin").symlink_to(self.inputs / "job.bin")
        with self.assertRaises((OSError, Refused)):
            self.call("status")

    def test_cpu_hard_kill_during_challenger_preserves_control(self):
        run = self.start()["run"]
        real = compression.compress

        def kill_after_work(data, workers):
            result = real(data, workers)
            if workers == 2:
                os.kill(os.getpid(), signal.SIGKILL)
            return result

        child = os.fork()
        if child == 0:
            try:
                with patch.object(os, "sched_getaffinity", return_value=set(range(4))), \
                     patch.object(compression, "compress", side_effect=kill_after_work):
                    self.call("trial", run=run, choice="2")
            finally:
                os._exit(43)
        _, code = os.waitpid(child, 0)
        self.assertTrue(os.WIFSIGNALED(code))
        self.assertEqual(os.WTERMSIG(code), signal.SIGKILL)
        with self.assertRaisesRegex(Refused, "status"):
            self.call("trial", run=run, choice="3")
        recovered = self.call("status")
        self.assertEqual(recovered["event"]["reason"], "recovered_on_open")
        self.assertEqual(recovered["verified"], recovered["original"])
        self.assertFalse(recovered["trials"]["2"]["passed"])

    def test_expiry_before_retention_rolls_back(self):
        initial = self.start()
        run = initial["run"]
        self.verdict("trial", run, "2")
        clock = {"now": initial["grant"]["until"] - 2}

        def expire(*_args):
            clock["now"] += 3
            return {"passed": True}

        with patch("time.time", side_effect=lambda: clock["now"]), \
             patch.object(compression, "compare", side_effect=expire):
            with self.assertRaisesRegex(Refused, "expired before retention"):
                self.call("keep", run=run, choice="2")
        self.assertEqual(self.call("status")["verified"], initial["original"])

    def test_report_wrapper_has_single_baseline_and_private_job_output(self):
        state = self.call("baseline", lane="report", min_pct=20)
        with self.assertRaisesRegex(Refused, "already consumed"):
            self.call("baseline", lane="report", min_pct=20)
        receipt = self.call("job", lane="report", run=state["run"])
        self.assertNotIn("counts", receipt)
        output = json.loads((self.work / "out" / "report.json").read_bytes())
        self.assertEqual(sum(row[1] for row in output["counts"]), state["matched"])
        self.assertEqual(receipt["answer_sha256"], state["answer_sha256"])

    def reject_raw(self, raw):
        bridge = Path(__file__).resolve().parents[1] / "native_bridge.py"
        before = {p: p.read_bytes() for p in self.work.rglob("*") if p.is_file()}
        result = subprocess.run([sys.executable, "-I", "-B", "-S", str(bridge)], input=raw,
                                capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("error", json.loads(result.stdout))
        self.assertEqual(before, {p: p.read_bytes() for p in self.work.rglob("*") if p.is_file()})

    def test_raw_duplicate_and_malformed_requests_have_no_effect(self):
        for raw in (
            b'{"lane":"cpu","action":"status","action":"baseline","min_pct":20}',
            br'{"lane":"cpu","action":"baseline","min_pct":30,"min_\u0070ct":20}',
            b'{"lane":"cpu","action":"baseline","min_pct":NaN}',
            b'{"lane":"cpu","action":"baseline","min_pct":20}{}', b'\xff',
        ):
            self.reject_raw(raw)
        run = self.start()["run"]
        self.reject_raw(b'{"lane":"cpu","action":"status","action":"job","run":"' + run.encode() + b'"}')

    def test_invalid_grants_and_invalid_import_do_not_reserve_a_database(self):
        path = self.inputs / "cpu.json"
        original = path.read_bytes()
        path.chmod(0o600)
        path.write_bytes(b'{"allow_keep":false,' + original[1:])
        self.reject_raw(b'{"lane":"cpu","action":"baseline","min_pct":20}')
        sample = self.inputs / "sample.bin"
        sample.chmod(0o600)
        sample.write_bytes(b"small")
        path.write_text(json.dumps({**json.loads(original), "sample_sha256": hashlib.sha256(b"small").hexdigest()}))
        self.reject_raw(b'{"lane":"cpu","action":"baseline","min_pct":20}')
        path = self.inputs / "report.json"
        path.chmod(0o600)
        path.write_text(json.dumps({**json.loads(path.read_bytes()), "group": "unknown"}))
        self.reject_raw(b'{"lane":"report","action":"baseline","min_pct":20}')

    def kill_at_replace(self, run, after):
        replace = os.replace

        def stop(src, dest):
            if after:
                replace(src, dest)
            os.kill(os.getpid(), signal.SIGKILL)

        child = os.fork()
        if child == 0:
            try:
                with patch.object(os, "replace", side_effect=stop):
                    self.call("job", run=run)
            finally:
                os._exit(44)
        _, code = os.waitpid(child, 0)
        self.assertTrue(os.WIFSIGNALED(code))
        self.assertEqual(os.WTERMSIG(code), signal.SIGKILL)

    def test_death_before_replace_does_not_credit_identical_old_output(self):
        run = self.start()["run"]
        dest = self.work / "out" / "job.gz"
        dest.write_bytes(compression.compress((self.inputs / "job.bin").read_bytes(), 1)[1])
        dest.chmod(0o600)
        old = dest.stat().st_ino
        self.kill_at_replace(run, after=False)
        last = self.call("status")["last_job"]
        self.assertEqual(last["outcome"], "incomplete")
        self.assertFalse(last["output_verified"])
        self.assertNotIn("output_sha256", last)
        self.assertEqual(dest.stat().st_ino, old)
        self.assertEqual(list(dest.parent.iterdir()), [dest])
        retry = self.call("job", run=run)
        self.assertEqual(retry["outcome"], "published")
        self.assertNotEqual(dest.stat().st_ino, old)

    def test_death_after_replace_recovers_and_retries_without_republishing(self):
        run = self.start()["run"]
        self.kill_at_replace(run, after=True)
        dest = self.work / "out" / "job.gz"
        inode = dest.stat().st_ino
        with patch.object(compression, "compress", side_effect=AssertionError("unexpected recompression")):
            replay = self.call("job", run=run)
        self.assertTrue(replay["replayed"] and replay["recovered"])
        self.assertEqual(dest.stat().st_ino, inode)
        last = self.call("status")["last_job"]
        self.assertEqual(last["outcome"], "published")
        self.assertEqual(last["job_id"], replay["job_id"])
        self.assertEqual(last["output_sha256"], hashlib.sha256(dest.read_bytes()).hexdigest())
        self.assertTrue(last["output_verified"])
        dest.write_bytes(b"x" * last["output_bytes"])
        self.assertFalse(self.call("status")["last_job"]["output_verified"])
        with self.assertRaisesRegex(Refused, "prior job output changed"):
            self.call("job", run=run)

    def test_report_status_includes_private_receipt_not_output(self):
        state = self.call("baseline", lane="report", min_pct=20)
        receipt = self.call("job", lane="report", run=state["run"])
        last = self.call("status", lane="report")["last_job"]
        self.assertEqual(last["job_id"], receipt["job_id"])
        self.assertEqual(last["input_sha256"], state["grant"]["sample_sha256"])
        self.assertEqual(last["active"], state["active"])
        self.assertTrue(last["output_verified"])
        self.assertNotIn("counts", last)
        self.assertNotIn("path", last)
