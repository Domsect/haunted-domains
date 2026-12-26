import subprocess
import sys
import unittest
from pathlib import Path

from scripts.snapshot_counts import snapshot_counts


class SnapshotCountsTests(unittest.TestCase):
    def test_demo_prints_only_counts(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "snapshot_counts.py"
        output = subprocess.check_output([sys.executable, str(script)], text=True)
        self.assertEqual(output, "added: 2\nretained: 1\nremoved: 1\n")

    def test_order_and_duplicates_do_not_change_membership(self):
        a, b = "a.example", "b.example"
        self.assertEqual(
            snapshot_counts([a, b, a], [b, b, a]),
            {"added": 0, "retained": 2, "removed": 0},
        )

    def test_empty_and_disjoint_snapshots(self):
        a, b = {"a.example"}, {"b.example"}
        for before, after in [(set(), set()), (a, set()), (set(), b), (a, b)]:
            with self.subTest(before=before, after=after):
                self.assertEqual(
                    snapshot_counts(before, after),
                    {"added": len(after), "retained": 0, "removed": len(before)},
                )
