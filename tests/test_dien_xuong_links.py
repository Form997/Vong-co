import copy
import sys
import tempfile
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v3_validate import strict_load, CATALOG
from v3_build_site import build
from dien_xuong_links import load, validate, piece_section
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.all_links=[]
        self.ids=set()
        self.embeds=[]
    def handle_starttag(self,tag,attrs):
        if tag in ("audio","video","iframe","embed","object"): self.embeds.append(tag)
        a=dict(attrs)
        if "id" in a:self.ids.add(a["id"])
        if tag=="a" and "href" in a:self.all_links.append(a["href"])
        if tag=="a" and "video-watch" in a.get("class",""): self.links.append(a)
class VideoLinksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pieces=strict_load(CATALOG)["items"]
        cls.data=load(cls.pieces)
    def test_coverage_and_pending(self):
        self.assertEqual(len(self.data["pieces"]),20)
        self.assertEqual(sum(len(p["links"]) for p in self.data["pieces"]),26)
        self.assertEqual(len({r["video_id"] for p in self.data["pieces"] for r in p["links"]}),24)
        self.assertTrue(all(r["performance_review"]=="pending" for p in self.data["pieces"] for r in p["links"]))
        for p in self.data["pieces"]:
            html=piece_section(p)
            t=Links();t.feed(html)
            self.assertFalse(t.embeds)
            self.assertEqual([a["href"] for a in t.links],[r["watch_url"] for r in p["links"]])
            self.assertTrue(all(a["target"]=="_blank" and "noopener" in a["rel"] for a in t.links))
    def test_reject_bad_metadata(self):
        for mutation in ("missing","id","url","media","review","http","rights","timestamp","channel","title"):
            with self.subTest(mutation=mutation):
                d=copy.deepcopy(self.data);p=d["pieces"][0];r=p["links"][0]
                if mutation=="missing": d["pieces"].pop()
                elif mutation=="id": r["video_id"]="invalid"
                elif mutation=="url": r["watch_url"]="https://example.com/wrong"
                elif mutation=="media": r["audio_url"]="https://example.com/test"
                elif mutation=="review": r["performance_review"]="approved"
                elif mutation=="http": r["metadata_check"]["http_status"]=403
                elif mutation=="rights": r["rights"]="licensed"
                elif mutation=="timestamp": r["start"]=-1
                elif mutation=="channel": r["channel_url"]="https://other.example/@artist"
                elif mutation=="title": p["title"]="incorrect title"
                with self.assertRaises(ValueError): validate(d,self.pieces)
    def test_public_site_has_every_piece_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"site";res=build(root)
            self.assertEqual(res["pieces_with_video_links"],20)
            self.assertFalse(res["includes_rights_restricted_media"])
            self.assertTrue((root/"data/dien-xuong/20-ban-to.json").is_file())
            self.assertIn("/Vong-co/dien-xuong/",(root/"sitemap.xml").read_text())
            home=(root/"web/v3/index.html").read_text()
            self.assertIn('id="video-catalog-link"',home)
            hub=(root/"dien-xuong/index.html").read_text()
            t=Links();t.feed(hub)
            self.assertEqual(len(t.links),0, "No long list of external videos on hub")
            self.assertEqual(t.embeds,[])
            self.assertIn("Chưa nghiệm thu diễn xướng",hub)
            self.assertEqual(hub.count('class="group-card"'),4)
            self.assertEqual(hub.count('Mở nhanh từng bản'),4)
            self.assertEqual(len({i for i in t.ids if i.startswith("video-")}),20)
            for g,n in (("sau-bac",6),("bay-le",7),("ba-nam",3),("bon-oan",4)):
                group=root/"dien-xuong"/"nhom"/g/"index.html"
                text=group.read_text();q=Links();q.feed(text)
                self.assertEqual(text.count('class="song-card"'),n)
                self.assertEqual(len(q.links),0)
                self.assertTrue(any(a==f"nhom/{g}/" for a in t.all_links))
                self.assertIn(f"/Vong-co/dien-xuong/nhom/{g}/",(root/"sitemap.xml").read_text())
            for p in self.data["pieces"]:
                detail=(root/"bai"/p["slug"]/"index.html").read_text()
                t=Links();t.feed(detail)
                self.assertIn('id="dien-xuong"',detail)
                self.assertEqual([a["href"] for a in t.links],[r["watch_url"] for r in p["links"]])
                self.assertFalse(t.embeds)
                self.assertIn(f'../../dien-xuong/bai/{p["slug"]}/',detail)
                video=(root/"dien-xuong"/"bai"/p["slug"]/"index.html").read_text()
                vp=Links();vp.feed(video)
                self.assertEqual([a["href"] for a in vp.links],[r["watch_url"] for r in p["links"]])
                self.assertFalse(vp.embeds)
                self.assertIn(p["title"],video)
                self.assertTrue(all(p["links"][i]["variant"] in a.get("aria-label","") for i,a in enumerate(vp.links)))
                self.assertIn(f'/Vong-co/dien-xuong/bai/{p["slug"]}/',(root/"sitemap.xml").read_text())
            for page in (root/"dien-xuong").rglob("index.html"):
                parser=Links();parser.feed(page.read_text())
                for href in parser.all_links:
                    u=urlsplit(href)
                    if u.scheme or not u.path: continue
                    target=(page.parent/u.path).resolve()
                    if target.is_dir(): target/="index.html"
                    self.assertTrue(target.is_file(), (str(page),href))
                    if u.fragment:
                        target_parser=Links();target_parser.feed(target.read_text())
                        self.assertIn(u.fragment,target_parser.ids)
