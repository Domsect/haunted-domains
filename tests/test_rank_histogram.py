import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.rank_histogram import histogram


class RankHistogramTests(unittest.TestCase):
    def test_inclusive_edges(self):
        for start in range(1, 61, 10):
            for rank in (start, start + 9):
                with self.subTest(rank=rank):
                    counts = histogram([{"last_rank": rank}])
                    self.assertEqual(counts[f"{start}-{start + 9}"], 1)
                    self.assertEqual(sum(counts.values()), 1)
        self.assertEqual(histogram([{"last_rank": 61}, {"last_rank": 999}])["61+"], 2)

    def run_report(self, ranks):
        script = Path(__file__).resolve().parents[1] / "scripts" / "rank_histogram.py"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            ghosts = [{"domain": "private.example", "last_rank": r} for r in ranks]
            path.write_text(json.dumps({"ghosts": ghosts}), encoding="utf-8")
            return subprocess.run([sys.executable, script, path], capture_output=True, text=True)

    def test_only_counts_including_empty_bins(self):
        result = self.run_report([10, 11, 11])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), {
            "1-10": 1, "11-20": 2, "21-30": 0, "31-40": 0,
            "41-50": 0, "51-60": 0, "61+": 0,
        })

    def test_invalid_rank_never_prints_records_or_partial_counts(self):
        for rank in (0, True, 1.5, "private.example", None):
            with self.subTest(rank=rank):
                result = self.run_report([1, rank])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("private.example", result.stderr)
