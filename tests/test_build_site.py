import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

import build_site


class TestVerifyLive(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.index = Path(tmp.name) / "index.html"
        self.index.write_bytes(b"new")

    def verify(self, responses, **kw):
        with patch("build_site.requests.get", side_effect=responses) as get:
            build_site.verify_live(self.index, "https://example.test/", interval=0, **kw)
        return get

    def test_retries_until_new_page_is_served(self):
        get = self.verify([requests.ConnectionError("down"), Mock(status_code=404, content=b""),
                           Mock(status_code=200, content=b"old"), Mock(status_code=200, content=b"new")])
        self.assertEqual(get.call_count, 4)

    def test_404_raises(self):
        with self.assertRaisesRegex(RuntimeError, "HTTP 404"):
            self.verify([Mock(status_code=404, content=b"new")], timeout=0)

    def test_stale_page_raises(self):
        with self.assertRaisesRegex(RuntimeError, "stale"):
            self.verify([Mock(status_code=200, content=b"old")], timeout=0)

    def test_publish_does_not_claim_success_when_not_live(self):
        with patch("build_site.subprocess.run", return_value=Mock(returncode=0)), \
                patch("build_site.verify_live", side_effect=RuntimeError("HTTP 404")), \
                patch("builtins.print") as out:
            with self.assertRaises(RuntimeError):
                build_site.publish(self.index.parent, 1)
        self.assertNotIn("Published", str(out.call_args_list))


if __name__ == "__main__":
    unittest.main()
