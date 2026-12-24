import unittest
from sitecheck import audit

class Test(unittest.TestCase):
    def test_valid(self):
        self.assertFalse(audit('<html lang="en"><title>A</title><img alt="">','file:///a'))
    def test_sample(self):
        from pathlib import Path
        self.assertEqual(len(audit(Path('sample.html').read_text(),Path('sample.html').resolve().as_uri())),5)
    def test_invalid(self):
        self.assertIn((1,'Invalid URL http://['),audit('<a href="http://[">','https://example.org'))
    def test_cache(self):
        calls = []
        issues = audit('<a href="a"><a href="a"><a href="#bad">','https://example.org',calls.append)
        self.assertEqual((len(calls),len(issues)),(1,3))
