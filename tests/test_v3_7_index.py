"""Research boundaries for the cumulative V3.7 publication."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from v3_build_site import build
from v3_7_index import INDEX_PATH, MANIFEST, load_system, read_rows
from v3_validate import ROOT, CATALOG, strict_load


class RegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.site = Path(temp.name) / "site"
        build(cls.site)
        index = json.loads((cls.site / INDEX_PATH).read_text(encoding="utf-8"))
        cls.systems = {i["variant_id"]: i for i in index["items"]}

    def test_all_rows_trace_to_unique_anchors(self):
        self.assertEqual(len(self.systems), 21)
        self.assertNotIn("PH-48-8", self.systems)
        self.assertNotIn("NDT-60-4", self.systems)
        self.assertNotIn("DG-68-4", self.systems)
        for item in self.systems.values():
            page = (self.site / "bai" / item["slug"] / "index.html").read_text(encoding="utf-8")
            ids = re.findall(r'\bid="([^"]+)"', page)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(set(re.findall(r'href="#([^"]+)"', page)) <= set(ids))
            prefix = "he-" + item["variant_id"].lower() + "-" if item["piece_id"] in (4, 6) else ""
            lines = (ROOT / item["source_register"]).read_text(encoding="utf-8").splitlines()
            for row in item["phrases"]:
                self.assertIn(f'{prefix}cau-{row["number"]:02}', ids)
                if "source_line" in row:
                    self.assertEqual(int(lines[row["source_line"] - 1].split("|")[1]), row["number"])
                    self.assertIn(f'?plain=1#L{row["source_line"]}"', page)

    def test_numbering_resets(self):
        for code, starts in [("NA-84-4", [1, 5]), ("DG-67-4", [1, 5, 53])]:
            rows = self.systems[code]["phrases"]
            self.assertEqual([r["number"] for r in rows if r["source_number"] == "01"], starts)

    def test_divergent_layers_and_missing_pages(self):
        row = self.systems["GN-58-8"]["phrases"][46]
        self.assertIn("III / IV", row["source_note"])
        self.assertIn("trích xuất", row["source_note"])
        self.assertEqual(row["printed_music_page"], 328)
        self.assertTrue(all(r["printed_music_page"] is None for r in self.systems["XX-64-4"]["phrases"]))
        self.assertEqual(self.systems["TST-52-4"]["phrases"][-1]["printed_lyric_page"], 153)

    def test_reject_missing_duplicate_and_unreviewed_sources(self):
        for text in ["| 01 | I |", "| 01 | I |\n| 01 | II |", "| 01 | I |\n| 02 | |"]:
            with self.assertRaises(ValueError):
                read_rows(text, 2)
        piece = strict_load(CATALOG)["items"][5]
        entry = strict_load(MANIFEST)["TSV-26-4"]
        with self.assertRaisesRegex(ValueError, "đã đổi"):
            load_system(piece, piece["variants"][0], dict(entry, sha256="0"*64))
