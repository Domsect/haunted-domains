import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from scripts import rdap_check


class SnapshotIsolationTests(unittest.TestCase):
    @patch("sys.argv", ["rdap_check.py", "--force"])
    @patch("time.sleep", new=lambda seconds: None)
    def test_failed_lookup_does_not_mix_results_between_records(self):
        failed = {
            "domain": "timeout.example",
            "rdap_status": "registered",
            "rdap_checked_at": "2026-01-01T00:00:00Z",
        }
        successful = {
            "domain": "success.example",
            "rdap_status": "available",
            "rdap_checked_at": "2026-01-02T00:00:00Z",
        }

        def lookup(request, timeout):
            domain = request.full_url.rsplit("/", 1)[-1]
            requested.add(domain)
            if domain == failed["domain"]:
                raise TimeoutError
            response = MagicMock()
            response.__enter__.return_value.status = 200
            return response

        for ghosts in ([failed, successful], [successful, failed]):
            with self.subTest(first=ghosts[0]["domain"]), TemporaryDirectory() as directory:
                requested = set()
                path = Path(directory) / "ghosts.json"
                path.write_text(json.dumps({"ghosts": ghosts}), encoding="utf-8")
                with patch.object(rdap_check, "PATH", path), \
                        patch("urllib.request.urlopen", side_effect=lookup), patch("builtins.print"):
                    rdap_check.main()

                self.assertEqual(requested, {failed["domain"], successful["domain"]})
                saved = json.loads(path.read_text(encoding="utf-8"))
                stamp = saved["meta"]["rdap_checked_at"]
                self.assertCountEqual(saved["ghosts"], [
                    {**failed, "rdap_status": "unknown", "rdap_checked_at": stamp},
                    {**successful, "rdap_status": "registered", "rdap_checked_at": stamp},
                ])
