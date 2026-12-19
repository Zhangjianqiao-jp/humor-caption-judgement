import json
import tempfile
import unittest
from pathlib import Path
from humor_judgement.review_bundle import export_review
from humor_judgement.core import digest


WEB = Path(__file__).resolve().parents[1] / "web"


class ReviewBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.out = self.root / "review.html"

    def test_self_contained_without_private_files(self):
        result = export_review(WEB, WEB, self.out)
        html = self.out.read_text()
        self.assertEqual(result["images"], 3)
        self.assertIn("data:image/png;base64,", html)
        self.assertNotIn('src="app.js"', html)
        self.assertNotIn('href="style.css"', html)
        self.assertIn("window.HCJ_EMBEDDED_REVIEW=", html)
        with self.assertRaises(FileExistsError):
            export_review(WEB, WEB, self.out)

    def test_size_limit_does_not_create_partial_bundle(self):
        with self.assertRaises(ValueError):
            export_review(WEB, WEB, self.out, max_bytes=100)
        self.assertFalse(self.out.exists())

    def test_script_caption_cannot_close_script_tag(self):
        packet = json.loads((WEB/"packet.json").read_text())
        packet["tasks"][0]["A"][0]["text"] = '</script><script>window.BAD=1</script>'
        packet.pop("packet_sha256")
        packet["packet_sha256"] = digest(packet)
        (self.root/"packet.json").write_text(json.dumps(packet))
        (self.root/"assets").symlink_to(WEB/"assets", target_is_directory=True)
        # External symlinks are rejected even if their image bytes would match.
        with self.assertRaises(ValueError):
            export_review(self.root, WEB, self.out)
        (self.root/"assets").unlink()
        import shutil
        shutil.copytree(WEB/"assets", self.root/"assets")
        (self.root/"private_mapping.json").write_text('PRIVATE_SENTINEL')
        export_review(self.root, WEB, self.out)
        html = self.out.read_text()
        self.assertNotIn('</script><script>window.BAD', html)
        self.assertNotIn('PRIVATE_SENTINEL', html)
        self.assertIn('\\u003c/script>', html)

    def test_changed_asset_is_rejected(self):
        import shutil
        shutil.copytree(WEB/"assets", self.root/"assets")
        packet = json.loads((WEB/"packet.json").read_text())
        (self.root/"packet.json").write_text(json.dumps(packet))
        (self.root/packet["tasks"][0]["image"]).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            export_review(self.root, WEB, self.out)
        self.assertFalse(self.out.exists())
