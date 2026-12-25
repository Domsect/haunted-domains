import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from scripts import rdap_check


class MissingStatusTest(unittest.TestCase):
    def test_fresh_timestamp_requires_a_status_to_skip_lookup(self):
        stamp = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        incomplete = {"domain": "missing.test", "rdap_checked_at": stamp}
        complete = {"domain": "cached.test", "rdap_checked_at": stamp, "rdap_status": "unknown"}

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ghosts.json"
            path.write_text(json.dumps({"ghosts": [incomplete, complete]}), encoding="utf-8")
            with patch.object(rdap_check, "PATH", path), patch("sys.argv", ["rdap_check.py"]), \
                    patch.object(rdap_check, "check", return_value="registered") as check, \
                    patch.object(rdap_check.time, "sleep"):
                rdap_check.main()
            result = json.loads(path.read_text(encoding="utf-8"))

        check.assert_called_once_with("missing.test")
        refreshed, cached = result["ghosts"]
        self.assertEqual(refreshed["rdap_status"], "registered")
        self.assertNotEqual(refreshed["rdap_checked_at"], stamp)
        self.assertEqual(refreshed["rdap_checked_at"], result["meta"]["rdap_checked_at"])
        self.assertEqual(cached, complete)
