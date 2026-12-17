"""Tests for ./start (puts saved work back, then saves it once a minute) and ./check's save before handing in.

Run from the project: python3 -m unittest discover -s tests_course
Each test copies the project's scripts into a new folder with a small task, under git, and talks to a stand-in for
TheSkillSite on this machine. Nothing reaches the real site."""

import http.server
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
KEY = "seat1234.mac"


class Site(http.server.ThreadingHTTPServer):
    """TheSkillSite's /api/course/work: what it holds, each PUT it got, and what it answers."""

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.saved = {}
        self.puts = []
        self.get_status = 200
        self.put_status = 204
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_address[1]}"


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=None):
        data = json.dumps(body).encode() if body is not None else b""
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        site = self.server
        if self.headers.get("Authorization") != f"Bearer {KEY}":
            return self.reply(401, {"message": "wrong key"})
        if site.get_status != 200:
            return self.reply(site.get_status, {"message": "not now"})
        self.reply(200, {"files": site.saved, "saved_at": None})

    def do_PUT(self):
        site = self.server
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        site.puts.append(body)
        if site.put_status != 204:
            return self.reply(site.put_status, {"message": "refused"})
        site.saved = {one["name"]: one["content"] for one in body["files"]}
        self.reply(204)


class StartTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.dir = self.tmp / "project"
        task = self.dir / "tasks" / "01-a"
        (task / "hire").mkdir(parents=True)
        (task / "hire" / "pricing.py").write_text("DAY = 1\n")
        (task / "TASK.md").write_text("Do it.\n")
        (task / "data.csv").write_text("not sent\n")
        for script in ("start", "check"):
            shutil.copy2(PROJECT / script, self.dir / script)
        git = ["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "init", "-q"], check=True)
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "commit", "-qm", "project"], check=True)
        self.site = Site()
        self.addCleanup(self.site.shutdown)
        self.addCleanup(self.stop_saver)

    def env(self, **extra):
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.home),
            "COURSE_URL": self.site.url,
            "COURSE_KEY": KEY,
            "SAVE_EVERY": "0.2",
            "FETCH_EVERY": "0.2",
        }
        env.update(extra)
        return {k: v for k, v in env.items() if v is not None}

    def start(self, *args, **extra):
        return subprocess.run(
            [sys.executable, str(self.dir / "start"), *args],
            cwd=self.dir,
            env=self.env(**extra),
            capture_output=True,
            text=True,
            timeout=30,
        )

    def saver_pid(self):
        pid_file = self.home / ".runcode" / "saver.pid"
        text = pid_file.read_text().strip() if pid_file.exists() else ""
        return int(text) if text else None

    def alive(self, pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        # A finished child of ours that nobody waited for is gone too.
        with open(f"/proc/{pid}/stat") as stat:
            return stat.read().split()[2] != "Z"

    def stop_saver(self):
        pid = self.saver_pid()
        if pid and self.alive(pid):
            os.kill(pid, signal.SIGTERM)

    def wait_for(self, done, seconds=5.0):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            if done():
                return True
            time.sleep(0.05)
        return False

    def test_without_a_key_it_says_so_and_exits_0(self):
        ran = self.start(COURSE_KEY=None)
        self.assertEqual(ran.returncode, 0)
        self.assertIn("Not connected to a course", ran.stdout)
        self.assertIsNone(self.saver_pid())
        self.assertEqual(self.site.puts, [])

    def test_it_puts_the_saved_work_back(self):
        self.site.saved = {
            "tasks/01-a/hire/pricing.py": "DAY = 2\n",
            "tasks/01-a/hire/late.py": "FEE = 5\n",
            "tasks/01-a/new/deep/notes.md": "mine\n",
        }
        ran = self.start()
        self.assertEqual(ran.returncode, 0, ran.stderr)
        self.assertEqual((self.dir / "tasks/01-a/hire/pricing.py").read_text(), "DAY = 2\n")
        self.assertEqual((self.dir / "tasks/01-a/hire/late.py").read_text(), "FEE = 5\n")
        self.assertEqual((self.dir / "tasks/01-a/new/deep/notes.md").read_text(), "mine\n")
        self.assertIn("3 files", ran.stdout)

    def test_it_never_writes_outside_the_tasks_or_through_a_link(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (self.dir / "tasks" / "linked").symlink_to(outside)
        (self.dir / "tasks/01-a/file-link.py").symlink_to(outside / "target.py")
        self.site.saved = {
            "../x": "no",
            "tasks/../x": "no",
            "/etc/passwd": "no",
            "README.md": "no",
            "check": "no",
            "tasks/linked/evil.py": "no",
            "tasks/01-a/file-link.py": "no",
            "tasks/01-a/.git/config": "no",
            "tasks/01-a/hire/ok.py": "yes\n",
        }
        ran = self.start()
        self.assertEqual(ran.returncode, 0, ran.stderr)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.tmp / "x").exists())
        self.assertFalse((self.dir / "README.md").exists())
        self.assertNotEqual((self.dir / "check").read_text(), "no")
        self.assertFalse((self.dir / "tasks/01-a/.git").exists())
        self.assertEqual((self.dir / "tasks/01-a/hire/ok.py").read_text(), "yes\n")
        self.assertIn("1 file", ran.stdout)

    def test_the_saver_sends_only_changes_and_only_when_something_changed(self):
        self.assertEqual(self.start().returncode, 0)
        pid = self.saver_pid()
        self.assertTrue(pid and self.alive(pid))
        time.sleep(0.8)
        self.assertEqual(self.site.puts, [], "nothing changed, so nothing is sent")
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("DAY = 3\n")
        (self.dir / "tasks/01-a/hire/new.py").write_text("NEW = 1\n")
        (self.dir / "tasks/01-a/data.csv").write_text("changed, but not a file that is sent\n")
        self.assertTrue(self.wait_for(lambda: self.site.puts))
        time.sleep(0.8)
        self.assertEqual(len(self.site.puts), 1, "sent once, not again without a change")
        self.assertEqual(
            self.site.puts[0]["files"],
            [
                {"name": "tasks/01-a/hire/new.py", "content": "NEW = 1\n"},
                {"name": "tasks/01-a/hire/pricing.py", "content": "DAY = 3\n"},
            ],
        )
        # Put back as it was: the saved work is emptied, so the next machine starts from the project's copy.
        subprocess.run(["git", "-C", str(self.dir), "checkout", "-q", "tasks"], check=True)
        (self.dir / "tasks/01-a/hire/new.py").unlink()
        self.assertTrue(self.wait_for(lambda: len(self.site.puts) == 2))
        self.assertEqual(self.site.puts[1]["files"], [])

    def test_a_second_start_neither_restores_nor_starts_a_second_saver(self):
        self.assertEqual(self.start().returncode, 0)
        first = self.saver_pid()
        self.site.saved = {"tasks/01-a/hire/pricing.py": "OLD = 1\n"}
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("NEWER = 1\n")
        again = self.start()
        self.assertEqual(again.returncode, 0)
        self.assertIn("already", again.stdout)
        self.assertEqual(self.saver_pid(), first)
        self.assertEqual((self.dir / "tasks/01-a/hire/pricing.py").read_text(), "NEWER = 1\n")

    def test_a_fetch_that_failed_is_tried_again_and_nothing_is_saved_before_the_work_is_back(self):
        self.site.get_status = 503
        self.site.saved = {
            "tasks/01-a/hire/pricing.py": "DAY = 2\n",
            "tasks/01-a/hire/late.py": "FEE = 5\n",
        }
        ran = self.start()
        # The setup shows as not finished, so a new terminal says so; the log says why.
        self.assertEqual(ran.returncode, 1)
        self.assertIn("isn't back yet", ran.stdout)
        # Meanwhile the learner changes a file. Nothing is saved: it would replace the work saved before.
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("DAY = 9\n")
        time.sleep(0.8)
        self.assertEqual(self.site.puts, [])
        check = [sys.executable, str(self.dir / "start"), "--save-once"]
        once = subprocess.run(check, cwd=self.dir, env=self.env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(once.returncode, 1)
        self.assertIn("isn't back", once.stderr)
        self.assertEqual(self.site.puts, [])
        # TheSkillSite answers again: the saved work comes back, the learner's own change stays, and both are saved.
        self.site.get_status = 200
        self.assertTrue(self.wait_for(lambda: self.site.puts))
        self.assertEqual((self.dir / "tasks/01-a/hire/late.py").read_text(), "FEE = 5\n")
        self.assertEqual((self.dir / "tasks/01-a/hire/pricing.py").read_text(), "DAY = 9\n")
        self.assertEqual(
            self.site.puts[0]["files"],
            [
                {"name": "tasks/01-a/hire/late.py", "content": "FEE = 5\n"},
                {"name": "tasks/01-a/hire/pricing.py", "content": "DAY = 9\n"},
            ],
        )

    def test_committing_keeps_the_work_saved(self):
        self.assertEqual(self.start().returncode, 0)
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("DAY = 3\n")
        self.assertTrue(self.wait_for(lambda: self.site.puts))
        git = ["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "commit", "-qam", "my work"], check=True)
        (self.dir / "tasks/01-a/hire/new.py").write_text("NEW = 1\n")
        self.assertTrue(self.wait_for(lambda: len(self.site.puts) == 2))
        self.assertEqual(
            self.site.puts[1]["files"],
            [
                {"name": "tasks/01-a/hire/new.py", "content": "NEW = 1\n"},
                {"name": "tasks/01-a/hire/pricing.py", "content": "DAY = 3\n"},
            ],
        )

    def test_the_saver_stops_once_the_place_has_ended(self):
        self.assertEqual(self.start().returncode, 0)
        pid = self.saver_pid()
        self.site.put_status = 409
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("DAY = 4\n")
        self.assertTrue(self.wait_for(lambda: not self.alive(pid)))
        self.assertIn("refused", (self.home / ".runcode" / "saver.log").read_text())

    def test_check_saves_first_and_hands_in_even_when_saving_fails(self):
        self.assertEqual(self.start().returncode, 0)
        (self.dir / "tasks/01-a/hire/pricing.py").write_text("DAY = 5\n")
        check = [sys.executable, str(self.dir / "check"), "1"]
        ran = subprocess.run(check, cwd=self.dir, env=self.env(), capture_output=True, text=True, timeout=60)
        self.assertEqual(self.site.saved, {"tasks/01-a/hire/pricing.py": "DAY = 5\n"})
        self.assertIn("Running the task's own tests", ran.stdout)
        self.site.put_status = 503
        ran = subprocess.run(check, cwd=self.dir, env=self.env(), capture_output=True, text=True, timeout=60)
        self.assertIn("couldn't be saved", ran.stdout + ran.stderr)
        self.assertIn("Running the task's own tests", ran.stdout)


if __name__ == "__main__":
    unittest.main()
