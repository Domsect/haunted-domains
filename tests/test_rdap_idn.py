import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import rdap_check


@patch("scripts.rdap_check.urllib.request.urlopen")
class RdapDomainTests(unittest.TestCase):
    def test_request_uses_ascii_domain(self, urlopen):
        urlopen.return_value.__enter__.return_value.status = 200
        for domain, expected in (
            ("bücher.de", "xn--bcher-kva.de"),
            ("straße.de", "xn--strae-oqa.de"),
            ("ς.gr", "xn--3xa.gr"),
            ("例子。测试", "xn--fsqu00a.xn--0zwm56d"),
            ("xn--bcher-kva.de", "xn--bcher-kva.de"),
            ("example.org", "example.org"),
        ):
            with self.subTest(domain=domain):
                self.assertEqual(rdap_check.check(domain), "registered")
                request = urlopen.call_args.args[0]
                self.assertEqual(request.full_url, "https://rdap.org/domain/" + expected)

    def test_nfc_and_nfd_spellings_use_the_same_request_url(self, urlopen):
        urlopen.return_value.__enter__.return_value.status = 200
        spellings = {
            "NFC": "l\u00fanacove.example",
            "NFD": "lu\u0301nacove.example",
        }
        for form, domain in spellings.items():
            with self.subTest(form=form):
                self.assertEqual(rdap_check.check(domain), "registered")

        urls = [call.args[0].full_url for call in urlopen.call_args_list]
        self.assertEqual(urls, ["https://rdap.org/domain/xn--lnacove-61a.example"] * 2)

    def test_unicode_domain_not_found(self, urlopen):
        urlopen.side_effect = HTTPError("", 404, "Not Found", {}, None)
        self.assertEqual(rdap_check.check("bücher.de"), "available")
        urlopen.assert_called_once()

    def test_invalid_label_skips_lookup(self, urlopen):
        for domain in ("bücher..de", "é" * 64 + ".de", "a／b.de"):
            with self.subTest(domain=domain):
                self.assertEqual(rdap_check.check(domain), "unknown")
                urlopen.assert_not_called()
