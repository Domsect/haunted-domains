import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import rdap_check


class SnapshotCacheTests(unittest.TestCase):
    @patch("builtins.print")
    @patch.object(rdap_check.time, "sleep")
    @patch.object(rdap_check, "check", return_value="registered")
    def test_limited_refresh_preserves_latest_snapshot_time(self, check, sleep, output):
        future = "2026-01-03T00:00:00Z"
        ghosts = [
            {"domain": name, "rdap_status": "unknown", "rdap_checked_at": future}
            for name in ("first.test", "second.test")
        ]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "ghosts.json"
            path.write_text(json.dumps({"meta": {"rdap_checked_at": future}, "ghosts": ghosts}))
            with patch.object(rdap_check, "PATH", path), patch("sys.argv", ["rdap_check", "--limit", "1"]), \
                    patch.object(rdap_check, "datetime", wraps=datetime) as clock:
                clock.now.return_value = datetime(2026, 1, 2, tzinfo=timezone.utc)
                rdap_check.main()
            result = json.loads(path.read_text())
        check.assert_called_once_with("first.test")
        self.assertEqual(result["ghosts"][0]["rdap_checked_at"], "2026-01-02T00:00:00Z")
        self.assertEqual(result["ghosts"][1], ghosts[1])
        self.assertEqual(result["meta"]["rdap_checked_at"], future)

    def test_only_reuse_snapshots_from_the_last_24_hours(self):
        now = datetime(2026, 1, 2, tzinfo=timezone.utc)
        cases = [
            ("2026-01-02T00:00:01Z", False),
            ("2026-01-02T00:00:00Z", True),
            ("2026-01-01T00:00:01Z", True),
            ("2026-01-01T00:00:00Z", False),
            ("2026-01-01T01:59:59+02:00", False),
        ]
        with patch.object(rdap_check, "datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            for stamp, expected in cases:
                with self.subTest(stamp=stamp):
                    self.assertEqual(rdap_check.fresh(stamp), expected)
