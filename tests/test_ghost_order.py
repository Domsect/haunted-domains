import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import export_to_ghosts


class GhostOrderTests(unittest.TestCase):
    def test_breaking_rank_ties_does_not_reorder_ghosts(self):
        row = {
            "tld": "test", "first_seen": "2026-10-01", "last_seen": "2026-10-02",
            "days_on_board": 2, "days_missing": 1, "last_score": 60,
            "risk": "Low", "last_price": "", "last_ends": "", "age_years": 1,
            "backlinks": "", "history": "", "window_start": "2026-10-01",
            "window_end": "2026-10-03", "total_ghosts": 3,
        }
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.json"
            output = Path(tmp) / "ghosts.json"
            for zulu, alpha, beta in [(5, 5, 5), (8, 5, 2), (2, 5, 8)]:
                with self.subTest(ranks=(zulu, alpha, beta)):
                    page.write_text(json.dumps([
                        dict(row, domain="beta.test", last_rank=beta),
                        dict(row, domain="zulu.test", last_rank=zulu,
                             last_seen="2026-10-01", days_on_board=1, days_missing=2),
                        dict(row, domain="alpha.test", last_rank=alpha),
                    ]), encoding="utf-8")
                    with patch.object(export_to_ghosts, "OUT", output):
                        export_to_ghosts.main([str(page)])
                    ghosts = json.loads(output.read_text(encoding="utf-8"))["ghosts"]
                    self.assertEqual(
                        [(g["domain"], g["last_rank"]) for g in ghosts],
                        [("zulu.test", zulu), ("alpha.test", alpha), ("beta.test", beta)],
                    )
