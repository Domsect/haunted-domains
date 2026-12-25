import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import export_to_ghosts, rdap_check


class DatasetWriteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "ghosts.json"
        self.original = b'{"ghosts": []}\n'
        self.output.write_bytes(self.original)
        self.page = self.root / "page.json"
        row = dict.fromkeys(export_to_ghosts.REQUIRED, "1")
        row["domain"] = "café.test"
        self.page.write_text(json.dumps([row]), encoding="utf-8")

    def export(self):
        with patch.object(export_to_ghosts, "OUT", self.output):
            export_to_ghosts.main([str(self.page)])

    def snapshot(self):
        with patch.object(rdap_check, "PATH", self.output), patch("sys.argv", ["rdap_check.py"]):
            rdap_check.main()

    def test_interruption_preserves_previous_dataset(self):
        def interrupt(data, stream, **kwargs):
            stream.write('{"partial":')
            raise KeyboardInterrupt

        for writer in (self.export, self.snapshot):
            with self.subTest(writer=writer.__name__):
                self.output.write_bytes(self.original)
                with patch("json.dump", interrupt), self.assertRaises(KeyboardInterrupt):
                    writer()
                self.assertEqual(self.output.read_bytes(), self.original)
                self.assertCountEqual(self.root.iterdir(), [self.page, self.output])

    def test_failed_replace_preserves_previous_dataset(self):
        with patch.object(Path, "replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.export()
        self.assertEqual(self.output.read_bytes(), self.original)
        self.assertCountEqual(self.root.iterdir(), [self.page, self.output])

    def test_export_replaces_complete_dataset(self):
        self.export()
        contents = self.output.read_text(encoding="utf-8")
        self.assertIn("café.test", contents)
        self.assertEqual(json.loads(contents)["meta"]["ghost_count"], 1)
        self.assertCountEqual(self.root.iterdir(), [self.page, self.output])
