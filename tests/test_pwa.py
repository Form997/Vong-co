"""The PWA cache is derived only from public artifacts; hashes cover every cached byte."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v3_build_site import build
from pwa import PAGE,MANIFEST,WORKER,PRECACHE,ICONS,cache_paths

class PwaBuildTests(unittest.TestCase):
    def test_manifest_cache_exact_public_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"site"
            d=build(p)
            spec=json.loads((p/MANIFEST).read_text())
            self.assertEqual(spec["start_url"],"./web/v3/")
            self.assertEqual(spec["scope"],"./")
            self.assertEqual(spec["display"],"standalone")
            self.assertEqual([v["src"] for v in spec["icons"]],ICONS)
            for size,path in zip((180,192,512),ICONS):
                raw=(p/path).read_bytes()
                self.assertEqual(raw[:8],b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">II",raw[16:24]),(size,size))
            manifest=json.loads((p/PRECACHE).read_text())
            self.assertEqual(manifest["version"],d["site_revision"])
            self.assertEqual(sorted(manifest["files"]),cache_paths(p))
            self.assertTrue({PAGE,"web/v3/index.html","data/v3/catalog.json","dien-xuong/index.html","ly/index.html"}<=set(manifest["files"]))
            for name,sha in manifest["files"].items():
                self.assertEqual(hashlib.sha256((p/name).read_bytes()).hexdigest(),sha)
                self.assertFalse(name.startswith("luu-tru/"))
                self.assertNotIn(name,("site-version.json",WORKER,PRECACHE))
            self.assertIn(d["site_revision"],(p/WORKER).read_text())
            self.assertNotIn("__HAI_DAT_", (p/WORKER).read_text())
            self.assertIn('href="../../manifest.webmanifest"',(p/"web/v3/index.html").read_text())
            self.assertIn('id="offline-app"',(p/PAGE).read_text())
