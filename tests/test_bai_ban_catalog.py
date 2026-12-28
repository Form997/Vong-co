import copy
import json
import sys
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bai_ban_catalog import load_catalog, validate, render_catalog, GROUPS
from v3_validate import strict_load, CATALOG
from v3_build_site import build

class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a":
            self.links.append(a["href"])

class BaiBanCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pieces = strict_load(CATALOG)["items"]
        cls.data = load_catalog(cls.pieces)

    def test_counts_and_distinction(self):
        self.assertEqual(Counter(r["group"] for r in self.data["entries"]), GROUPS)
        self.assertEqual(len({r["id"] for r in self.data["entries"]}), 72)
        self.assertEqual(sum(r["label_kind"] == "structural_slot_not_source_title" for r in self.data["entries"]), 36)
        self.assertEqual(len({r["ban_to_family_path"] for r in self.data["entries"] if "ban_to_family_path" in r}), 20)
        self.assertEqual(len(self.data["sources"]), 8)
        html = render_catalog(self.data, self.pieces)
        self.assertEqual(html.count('<article class="entry"'), 72)
        self.assertIn("Không phải 72 tác phẩm độc lập", html)
        self.assertNotIn("<audio", html)
        self.assertNotIn("<iframe", html)
        self.assertNotIn("<video", html)

    def test_fail_closed_on_bad_data(self):
        for mutation in ("lyrics", "duplicate", "source", "unsafe_url", "fictional_path", "promote_bac", "promote_score", "counts", "matrix"):
            with self.subTest(mutation=mutation):
                data = copy.deepcopy(self.data)
                r = data["entries"][0]
                if mutation == "lyrics": r["lyrics"] = "placeholder"
                elif mutation == "duplicate": data["entries"][1]["id"] = r["id"]
                elif mutation == "source": r["sources"] = ["S99"]
                elif mutation == "unsafe_url": data["sources"][0]["url"] = "javascript:alert(1)"
                elif mutation == "fictional_path": r["ban_to_family_path"] = "foo/bar"
                elif mutation == "promote_bac": r["label_kind"] = "attested_title"
                elif mutation == "promote_score": r["performance_verified"] = True
                elif mutation == "counts": data["counts"]["catalog_slots"] = 92
                elif mutation == "matrix": data["entries"][1]["tempo_class"] = r["tempo_class"]
                with self.assertRaises(ValueError):
                    validate(data, self.pieces)

    def test_public_paths_and_source_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "site"
            report = build(root)
            self.assertEqual(report["bai_ban_catalog_slots"], 72)
            self.assertFalse(report["includes_rights_restricted_media"])
            self.assertIn("/Vong-co/bai-ban/", (root / "sitemap.xml").read_text())
            self.assertIn('id="bai-ban-catalog-link"', (root / "web/v3/index.html").read_text())
            page = root / "bai-ban/index.html"
            parser = PageLinks()
            parser.feed(page.read_text())
            self.assertTrue({s["id"] for s in self.data["sources"]} <= parser.ids)
            self.assertTrue({s["url"] for s in self.data["sources"]} <= set(parser.links))
            for href in parser.links:
                u = urlsplit(href)
                if u.scheme: continue
                if not u.path:
                    self.assertIn(u.fragment, parser.ids)
                else:
                    dest = (page.parent / u.path).resolve()
                    if dest.is_dir(): dest /= "index.html"
                    self.assertTrue(dest.is_file(), href)
            self.assertEqual(json.loads((root / "data/bai-ban/72/danh-muc.json").read_text()), self.data)

    def test_escape_text(self):
        data = copy.deepcopy(self.data)
        data["entries"][0]["note"] = '<img src=x onerror=alert(1)>'
        html = render_catalog(data, self.pieces)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;img src=x", html)
