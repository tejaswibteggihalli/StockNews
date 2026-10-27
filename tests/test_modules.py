import unittest
from osintx.modules.email import EMAIL_RE
from osintx.modules.domain import normalize_domain
from osintx.modules.registry import get_modules

class Tests(unittest.TestCase):
    def test_email_syntax(self):
        self.assertTrue(EMAIL_RE.match("person@example.com"))
        self.assertFalse(EMAIL_RE.match("bad-email"))
    def test_domain_normalization(self):
        self.assertEqual(normalize_domain("https://Example.com/path"),"example.com")
        self.assertEqual(normalize_domain("example.com."),"example.com")
    def test_registry(self):
        for kind in ["Username","Email","Domain","IP address"]:
            self.assertEqual(len(get_modules(kind)),1)
        self.assertEqual(get_modules("other"),[])

if __name__=="__main__": unittest.main()
