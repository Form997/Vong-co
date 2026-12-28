import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_center import add_archive, pinned_archive_paths, render, ARCHIVE, PAGE
from v3_build_site import build

class ReleaseCenterTests(unittest.TestCase):
    def test_static_page_and_no_broken_archive_link_when_not_packaged(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)/"site"
            build(site)
            html = (site/PAGE).read_text()
            self.assertIn('id="check-release"',html)
            self.assertIn('id="tinh-nang"',html)
            self.assertNotIn('id="previous-release"',html)
            self.assertIn('Phiên bản &amp; cập nhật', (site/"dien-xuong/index.html").read_text())
            self.assertFalse((site/ARCHIVE).exists())
    def test_pinned_paths_and_fail_closed(self):
        self.assertEqual(len(pinned_archive_paths()),172)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            source=p/"source";source.mkdir()
            (source/"private.txt").write_text("not public")
            with self.assertRaises(ValueError):
                add_archive(source,p/"out")
            self.assertFalse((p/"out").exists())
    def test_packaged_link_has_fixed_path_and_no_mutation(self):
        self.assertIn(f'href="../{ARCHIVE}/web/v3/"',render(True))
        self.assertIn("Không hoàn tác main",render(True))
        self.assertNotIn("<form",render(True))
