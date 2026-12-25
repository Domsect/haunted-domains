import unittest

from scripts.tld_report import tld_counts


class TldReportTests(unittest.TestCase):
    def test_frequency_then_alphabetical_regardless_of_input_order(self):
        ghosts = [{"tld": tld} for tld in (".net", ".com", ".org", ".ORG")]
        expected = [(".org", 2), (".com", 1), (".net", 1)]
        self.assertEqual(tld_counts(ghosts), expected)
        self.assertEqual(tld_counts(reversed(ghosts)), expected)

    def test_empty_list(self):
        self.assertEqual(tld_counts([]), [])
