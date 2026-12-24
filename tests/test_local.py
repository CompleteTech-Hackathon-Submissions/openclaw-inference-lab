"""Local transactions and CLI. Only test-owned private temporary copies are touched."""

import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from inference_lab import Refused, measure, store, workload
from inference_lab.__main__ import run

ROOT = Path(__file__).resolve().parents[1]
GOAL = ["--min-pct", "20", "--reads", "1000", "--budget-kib", "4096"]


def setUpModule():
    if sys.platform != "linux" or os.getuid() == 0:
        raise RuntimeError("run the integration suite as a non-root Linux user")


def ticket_csv():
    yield "site,source,state,ref\n"
    for i in range(4096):
        source = "web" if (i // 16) % 2 == 0 else "phone"
        state = "closed" if (i // 32) % 4 == 0 else "open"
        yield f"S{i % 16:02d},{source},{state},{i}\n"


class LocalLab(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.lab = self.base / "private"
        self.lab.mkdir(mode=0o700)
        self.args = ["--lab", str(self.lab)]

    def call(self, *args, data=b""):
        return run([*self.args, *args], io.BytesIO(data))

    def init(self, *, where=("source=web", "site=S00"), budget=4096):
        filters = [arg for item in where for arg in ("--where", item)]
        return self.call("init", "--csv", *filters, "--group", "state", *GOAL[:-1], str(budget),
                         data="".join(ticket_csv()).encode())

    def baseline(self):
        # Transaction tests isolate baseline eligibility from scheduler noise.
        # The subprocess test below has no mocks or timing overrides.
        with patch.object(measure, "stable", return_value=True):
            state = self.call("baseline")
        self.run_id = state["run"]
        return state["baseline"]

    def act(self, action, name="cover"):
        return self.call(action, "--run", self.run_id, "--choice", name)

    def verdict(self, action, passed):
        # Exercise both transaction branches deterministically. SQL and all correctness
        # checks still run; the synthetic verdict is never used for the live CLI test.
        with patch.object(measure, "evaluate", return_value={"passed": passed}):
            return self.act(action)

    def assert_restored(self, reason):
        state = self.call("status")
        self.assertIsNone(state["pending"])
        self.assertIsNone(state["installed"])
        self.assertEqual(state["original"], state["verified"])
        self.assertEqual(state["event"]["outcome"], "rolled_back")
        self.assertEqual(state["event"]["reason"], reason)
        self.assertEqual(state["event"]["before"], state["event"]["after"])
        self.assertEqual(state["current_plan"], state["baseline"]["plan"])
        return state

    def test_real_csv_oracle_and_data_driven_key_order(self):
        state = self.init()
        self.assertEqual(state["hardware"], "unknown")
        self.assertEqual(state["matched"], 128)
        self.assertEqual(self.call("report")["counts"], [("closed", 32), ("open", 96)])
        observed = self.baseline()
        self.assertEqual(len(observed["samples_ns"]), measure.SAMPLES)
        self.assertEqual(observed["hits"], {"site": 256, "source": 2048})
        self.assertEqual(observed["offers"]["narrow"]["columns"], ["site"])
        self.assertEqual(observed["offers"]["cover"]["columns"], ["site", "source", "state"])
        self.assertNotIn("S00", json.dumps(self.call("history")))

    def test_nonselective_and_unoffered_choices_are_rejected(self):
        self.init(where=("source=web",))
        baseline = self.baseline()
        self.assertEqual(baseline["stop"], "no_eligible_index")
        self.assertEqual(baseline["offers"], {})
        with self.assertRaisesRegex(Refused, "not offered"):
            self.act("trial")

    def test_quoted_value_is_data_not_sql(self):
        self.init(where=("site=S00' OR 1=1 --",))
        self.assertEqual(self.call("report")["counts"], [])
        self.assertEqual(self.baseline()["stop"], "empty_result")

    def test_bad_import_and_invalid_budget_leave_no_database(self):
        with self.assertRaises(Refused):
            self.call("init", "--csv", "--group", "b", "--where", "a=x", *GOAL,
                      data=b"a,b\nx,y,z\n")
        with self.assertRaises(Refused):
            self.init(budget=0)
        self.assertEqual(list(self.lab.iterdir()), [])

    def test_real_index_pages_over_payload_budget_are_rolled_back(self):
        self.init(budget=12)  # 4096 three-byte sites exactly fill the payload budget.
        baseline = self.baseline()
        self.assertEqual(baseline["excluded"]["cover"], "payload_over_budget")
        result = self.act("trial", "narrow")["trials"]["narrow"]
        self.assertGreater(result["index_bytes"], 12 * 1024)
        self.assertFalse(result["passed"])
        self.assert_restored("page_budget")
        with self.assertRaisesRegex(Refused, "passing trial"):
            self.act("keep", "narrow")

    def test_stale_run_no_trial_and_replayed_trial(self):
        self.init()
        self.baseline()
        old = self.run_id
        self.baseline()
        with self.assertRaisesRegex(Refused, "stale"):
            self.call("trial", "--run", old, "--choice", "cover")
        with self.assertRaisesRegex(Refused, "passing trial"):
            self.act("keep")
        self.verdict("trial", False)
        with self.assertRaisesRegex(Refused, "consumed"):
            self.act("trial")

    def test_passing_trial_always_rolls_back_failed_confirmation_does_too(self):
        self.init()
        self.baseline()
        self.verdict("trial", True)
        self.assert_restored("trial_only")
        self.verdict("keep", False)
        state = self.assert_restored("inconclusive_or_goal_missed")
        self.assertFalse(state["confirmation"]["passed"])
        with self.assertRaisesRegex(Refused, "concluded"):
            self.act("keep")

    def test_confirmed_commit_reopens_and_undo_reproduces_original(self):
        initial = self.init()
        self.baseline()
        self.verdict("trial", True)
        self.verdict("keep", True)
        kept = self.call("status")
        self.assertEqual(kept["installed"], "cover")
        self.assertNotEqual(kept["verified"], initial["original"])
        self.assertIn("lab_cover", " ".join(kept["current_plan"]))
        self.assertEqual(self.call("report")["answer_sha256"], initial["answer_sha256"])
        with self.assertRaises(Refused):
            self.call("baseline")
        self.call("restore", "--run", self.run_id)
        after = self.call("status")
        self.assertEqual(after["verified"], initial["original"])
        self.assertIsNone(after["installed"])
        self.assertEqual(after["current_plan"], kept["baseline"]["plan"])

    def test_incorrect_results_mid_trial_abort_and_prove_restoration(self):
        self.init()
        self.baseline()

        def corrupt(_reader, writer, spec):
            # Deliberately corrupt only the uncommitted test copy after index creation.
            writer.execute("UPDATE facts SET c2='not-the-oracle' WHERE rowid=1")
            workload.report(writer, spec)
            self.fail("the correctness check did not reject a changed answer")

        with patch.object(measure, "paired", side_effect=corrupt):
            with self.assertRaisesRegex(Refused, "incorrect report"):
                self.act("trial")
        self.assert_restored("failure")

    def test_keyboard_interrupt_during_confirmation(self):
        self.init()
        self.baseline()
        self.verdict("trial", True)
        with patch.object(measure, "paired", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.act("keep")
        self.assert_restored("interrupted")

    def test_killed_child_requires_durable_reconciliation(self):
        self.init()
        self.baseline()

        def kill_test_child(_reader, writer, spec):
            if writer.in_transaction and "lab_cover" in " ".join(workload.plan(writer, spec)):
                os.kill(os.getpid(), signal.SIGKILL)
            os._exit(41)

        child = os.fork()
        if child == 0:
            try:
                with patch.object(measure, "paired", side_effect=kill_test_child):
                    self.act("trial")
            finally:
                os._exit(42)
        _, status = os.waitpid(child, 0)
        self.assertTrue(os.WIFSIGNALED(status))
        self.assertEqual(os.WTERMSIG(status), signal.SIGKILL)
        with self.assertRaisesRegex(Refused, "run status"):
            self.call("baseline")
        self.assert_restored("recovered_on_open")
        events = self.call("history")
        self.assertEqual(events[-2]["state"]["event"]["outcome"], "pending")
        self.assertEqual(events[-1]["state"]["event"]["outcome"], "rolled_back")

    def test_unrelated_row_change_blocks_fingerprint_verification(self):
        self.init()
        with store.connect(self.lab / store.FILE) as db:
            db.execute("UPDATE facts SET c3='changed' WHERE rowid=2")
        with self.assertRaisesRegex(Refused, "rows changed"):
            self.call("status")

    def test_root_permissions_links_and_concurrent_writer_rejected(self):
        with patch.object(os, "getuid", return_value=0):
            with self.assertRaisesRegex(Refused, "non-root"):
                self.init()
        self.lab.chmod(0o750)
        with self.assertRaisesRegex(Refused, "0700"):
            self.init()
        self.lab.chmod(0o700)
        self.init()
        with store.private_lab(self.lab):
            with self.assertRaisesRegex(Refused, "busy"):
                self.call("status")
        link = self.base / "alias"
        link.symlink_to(self.lab, target_is_directory=True)
        with self.assertRaisesRegex(Refused, "symlinks"):
            run(["--lab", str(link), "status"], io.BytesIO())
        os.link(self.lab / store.FILE, self.base / "copy")
        with self.assertRaisesRegex(Refused, "linked"):
            self.call("status")

    def test_live_unmodified_cli_honors_the_observed_outcome(self):
        def cli(*argv):
            p = subprocess.run([sys.executable, "-B", "-m", "inference_lab", *self.args, *argv],
                               cwd=ROOT, capture_output=True, text=True, timeout=90, check=False,
                               stdin=subprocess.DEVNULL)
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)

        initial = cli("init", "--example", "--where", "site=S07", "--where", "channel=web",
                      "--group", "status", *GOAL)
        answer = cli("report")["counts"]
        self.assertEqual(sum(n for _, n in answer), initial["matched"])
        state = cli("baseline")
        if not state["baseline"]["offers"]:
            self.assertEqual(state["baseline"]["stop"], "unstable_baseline")
            self.assertEqual(cli("status")["verified"], initial["original"])
            return
        args = ["--run", state["run"], "--choice", "cover"]
        trial = cli("trial", *args)["trials"]["cover"]
        self.assertEqual(cli("status")["verified"], initial["original"])
        self.assertEqual(len(trial["control_ns"]), measure.SAMPLES)
        self.assertEqual(len(trial["candidate_ns"]), measure.SAMPLES)
        self.assertEqual(trial["passed"], all(trial["checks"].values()))
        if trial["passed"]:
            confirmation = cli("keep", *args)["confirmation"]
            kept = cli("status")
            self.assertEqual(cli("report")["counts"], answer)
            if confirmation["passed"]:
                self.assertEqual(kept["installed"], "cover")
                self.assertNotEqual(kept["verified"], initial["original"])
                cli("restore", "--run", state["run"])
            else:
                self.assertIsNone(kept["installed"])
        self.assertEqual(cli("status")["verified"], initial["original"])
        self.assertEqual(cli("report")["counts"], answer)
