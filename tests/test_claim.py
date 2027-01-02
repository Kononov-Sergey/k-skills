"""Exercise the claim checker against real Git history and status."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CHECK = Path(__file__).resolve().parents[1] / "skills/full-send/scripts/check-claim.py"


class ClaimTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "commit.gpgSign", "false")
        (self.root / "api").mkdir()
        for path in ("api/types.py", "api/view.py", "entry.py"):
            (self.root / path).write_text(path)
        self.git("add", ".")
        self.git("commit", "-qm", "foundation")
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def check(self, code, *args):
        result = subprocess.run([sys.executable, "-B", CHECK, self.base, *args],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stderr

    def test_literal_directories_and_exact_files(self):
        (self.root / "api/sub").mkdir()
        (self.root / "api/sub/a b\nc").touch()
        (self.root / "entry.py").unlink()
        self.check(0, "--allow", "api/", "--allow", "entry.py")
        self.git("add", "-A")
        self.git("commit", "-qm", "slice")
        self.check(0, "--allow", "api/", "--allow", "entry.py")
        self.assertIn("entry.py", self.check(1, "--allow", "api/"))
        self.assertIn("a b\\nc", self.check(1, "--allow", "api", "--allow", "entry.py"))
        (self.root / "api2").mkdir()
        (self.root / "api2/new").touch()
        self.assertIn("api2/new", self.check(1, "--allow", "api/", "--allow", "entry.py"))

    def test_frozen_override_and_unstaged_work(self):
        (self.root / "api/types.py").write_text("different")
        (self.root / "entry.py").write_text("unowned")
        errors = self.check(1, "--allow", "api/", "--freeze", "api/types.py")
        self.assertIn("api/types.py", errors)
        self.assertIn("entry.py", errors)

    def test_both_ends_of_staged_and_committed_move(self):
        self.git("mv", "entry.py", "api/renamed.py")
        for state in ("staged", "committed"):
            with self.subTest(state=state):
                if state == "committed":
                    self.git("commit", "-qm", "move")
                self.assertIn("entry.py", self.check(1, "--allow", "api/"))
                self.assertIn("api/renamed.py", self.check(1, "--allow", "entry.py"))

    def test_reverted_edit_still_ships_in_history(self):
        (self.root / "entry.py").write_text("temporary")
        self.git("commit", "-qam", "out of scope")
        self.git("revert", "--no-edit", "HEAD")
        self.assertIn("entry.py", self.check(1, "--allow", "api/"))
        self.base = self.git("rev-parse", "HEAD")
        self.check(0, "--allow", "api/")

    def test_requester_uses_the_integrated_owner_as_new_base(self):
        self.git("checkout", "-qb", "requester")
        (self.root / "api/view.py").write_text("requester")
        self.git("commit", "-qam", "independent work")
        self.git("checkout", "-qb", "integration", self.base)
        (self.root / "entry.py").write_text("owner")
        (self.root / "api/types.py").write_text("owner contract")
        self.git("commit", "-qam", "integrate owner")
        integrated = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "requester")
        self.git("rebase", "-q", integrated)
        (self.root / "entry.py").write_text("owner and requester")
        grant = ("--allow", "api/view.py", "--allow", "entry.py", "--freeze", "api/types.py")
        self.assertIn("api/types.py", self.check(1, *grant))
        self.base = integrated
        self.check(0, *grant)

    def test_bad_paths_or_foreign_base_cannot_pass(self):
        for path in (".", "../", "/", "api/../", "/api", "api//"):
            with self.subTest(path=path):
                self.check(2, "--allow", path)
        self.git("commit", "--allow-empty", "-qm", "other worker")
        self.base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "HEAD^")
        self.check(2, "--allow", "api/")


if __name__ == "__main__":
    unittest.main()
