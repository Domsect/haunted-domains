import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from scripts import rdap_check


class SnapshotCacheTests(unittest.TestCase):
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
