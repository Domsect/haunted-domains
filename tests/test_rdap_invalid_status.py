import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from scripts import rdap_check


class CachedStatusTest(unittest.TestCase):
    def run_with_status(self, status):
        stamp = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        ghost = {"domain": "cache.example", "rdap_status": status, "rdap_checked_at": stamp}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ghosts.json"
            path.write_text(json.dumps({"ghosts": [ghost]}), encoding="utf-8")
            with patch.object(rdap_check, "PATH", path), patch("sys.argv", ["rdap_check.py"]), \
                    patch.object(rdap_check, "check", return_value="registered") as lookup, \
                    patch.object(rdap_check.time, "sleep"):
                rdap_check.main()
            saved = json.loads(path.read_text(encoding="utf-8"))
        return lookup, ghost, saved["ghosts"][0]

    def test_refreshes_malformed_nonempty_status(self):
        for status in ("skipped", " ", "AVAILABLE", True, ["unknown"], {"value": "available"}):
            with self.subTest(status=status):
                lookup, original, saved = self.run_with_status(status)
                lookup.assert_called_once_with(original["domain"])
                self.assertEqual(saved["rdap_status"], "registered")
                self.assertNotEqual(saved["rdap_checked_at"], original["rdap_checked_at"])

    def test_reuses_recognized_status(self):
        for status in ("registered", "available", "unknown"):
            with self.subTest(status=status):
                lookup, original, saved = self.run_with_status(status)
                lookup.assert_not_called()
                self.assertEqual(saved, original)
