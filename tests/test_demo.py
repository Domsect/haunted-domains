import json
import unittest
from pathlib import Path

from scripts.validate_data import validate


DEMO = Path(__file__).parent / "fixtures" / "demo.json"


class DemoTest(unittest.TestCase):
    def test_demo_is_filterable_and_synthetic(self):
        data = json.loads(DEMO.read_text(encoding="utf-8"))
        ghosts = data["ghosts"]
        self.assertIs(data["meta"]["sample"], True)
        self.assertGreater(len({g["risk"] for g in ghosts}), 1)
        for ghost in ghosts:
            self.assertRegex(ghost["domain"], r"^[a-z]+\.example\Z")
            self.assertEqual(ghost["tld"], ".example")

        # Only the production safeguards against sample data should fail.
        errors, warnings, _ = validate(DEMO)
        self.assertEqual(warnings, [])
        self.assertEqual(errors, [
            "meta.sample must be false, got True",
            *(f"ghosts[{i}] {g['domain']}: sample domain (.example) must not ship"
              for i, g in enumerate(ghosts)),
        ])
