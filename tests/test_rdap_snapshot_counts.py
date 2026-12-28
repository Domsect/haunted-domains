import json
import unittest
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import rdap_check


class SnapshotCountsTests(unittest.TestCase):
    @patch("sys.argv", ["rdap_check.py"])
    @patch("time.sleep", return_value=None)
    def test_refresh_counts_new_statuses_including_unchanged_results(self, _sleep):
        before = {
            "a.example": "available",
            "b.example": "unknown",
            "c.example": "available",
            "d.example": "registered",
            "e.example": "available",
            "f.example": "registered",
            "cached.example": "unknown",
        }
        results = {
            "a.example": "registered",
            "b.example": "registered",
            "c.example": "registered",
            "d.example": "available",
            "e.example": "available",
            "f.example": "unknown",
        }
        ghosts = [{"domain": name, "rdap_status": status} for name, status in before.items()]
        ghosts[-1]["rdap_checked_at"] = datetime.now(timezone.utc).isoformat()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "ghosts.json"
            path.write_text(json.dumps({"ghosts": ghosts}), encoding="utf-8")
            output = StringIO()
            with patch.object(rdap_check, "PATH", path), redirect_stdout(output), \
                    patch.object(rdap_check, "check", side_effect=results.__getitem__):
                rdap_check.main()
            saved = json.loads(path.read_text(encoding="utf-8"))

        transitions = Counter(
            (before[g["domain"]], g["rdap_status"]) for g in saved["ghosts"]
        )
        self.assertEqual(transitions, {
            ("available", "registered"): 2,
            ("unknown", "registered"): 1,
            ("registered", "available"): 1,
            ("available", "available"): 1,
            ("registered", "unknown"): 1,
            ("unknown", "unknown"): 1,
        })
        counts = {"registered": 3, "available": 2, "unknown": 1, "skipped": 1}
        self.assertEqual(
            output.getvalue().splitlines()[-1],
            f"done: {counts} (checked_at={saved['meta']['rdap_checked_at']})",
        )
