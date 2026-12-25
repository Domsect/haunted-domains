import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "lookup_ghost.py"


class LookupTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dataset = Path(directory.name) / "ghosts.json"
        self.record = {"domain": "moon.test", "last_rank": 7}
        ghosts = [{"domain": "newmoon.test"}, self.record]
        self.dataset.write_text(json.dumps({"ghosts": ghosts}), encoding="utf-8")

    def lookup(self, domain):
        return subprocess.run(
            [sys.executable, SCRIPT, domain, self.dataset],
            capture_output=True, text=True,
        )

    def test_only_exact_record(self):
        for domain in ("moon.test", "Moon.TEST"):
            with self.subTest(domain=domain):
                result = self.lookup(domain)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), self.record)

    def test_partial_and_missing_names(self):
        for domain in ("moon", "oon.test", "absent.test"):
            with self.subTest(domain=domain):
                result = self.lookup(domain)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("No record", result.stderr)

    def test_invalid_dataset_is_not_a_miss(self):
        self.dataset.write_text("{}", encoding="utf-8")
        result = self.lookup("moon.test")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
