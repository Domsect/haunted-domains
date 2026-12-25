"""Run from the repository root: python3 -m unittest discover -s tests"""

import re
import unittest
from pathlib import Path

from scripts.validate_data import validate


DATA = Path(__file__).resolve().parents[1] / "data"


class PublishedTotalsTest(unittest.TestCase):
    def test_coverage_matches_validated_ghost_count(self):
        errors, _, count = validate(DATA / "ghosts.json")
        self.assertFalse(errors, "\n".join(errors))

        readme = (DATA / "DATA-README.md").read_text(encoding="utf-8")
        sections = re.split(r"^## ", readme, flags=re.MULTILINE)
        coverage = [s for s in sections if s.startswith("Coverage\n")]
        self.assertEqual(len(coverage), 1, "Expected one Coverage section")

        # Only current dataset totals, not dated batches or example counts.
        claims = {
            "Ghosts found": r"^- Ghosts found: ([\d,]+)\s",
            "unique domains": r"confirmed ([\d,]+) unique\s+domains",
            "total_ghosts": r"`total_ghosts` = ([\d,]+)\.",
            "All ghosts": r"^- All ([\d,]+) ghosts\b",
        }
        for label, pattern in claims.items():
            with self.subTest(claim=label):
                published = re.findall(pattern, coverage[0], re.MULTILINE)
                self.assertEqual(published, [f"{count:,}"])
