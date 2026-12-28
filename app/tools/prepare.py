"""Prepare narrowly scoped, offline metadata and branded platform icons."""
from pathlib import Path
import json
import hashlib
import sys
import struct
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
sys.path.insert(0, str(ROOT / "scripts"))
from pwa import icon

FILES = {
    "to": "data/v3/catalog.json",
    "ly": "data/ly/danh-muc.json",
    "repertoire": "data/bai-ban/72/danh-muc.json",
    "performance": "data/dien-xuong/20-ban-to.json",
}
def prepare():
    library = {}
    hashes = {}
    for group, path in FILES.items():
        raw = (ROOT / path).read_bytes()
        library[group] = json.loads(raw)
        hashes[path] = hashlib.sha256(raw).hexdigest()
    assert len(library["to"]["items"]) == 20
    assert len(library["repertoire"]["entries"]) == 72
    assert len(library["ly"]["items"]) >= 308
    assert len(library["performance"]["pieces"]) == 20
    library["source_hashes"] = hashes
    library["source_revision"] = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    assets = APP / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "library.json").write_text(
        json.dumps(library, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    (assets / "mark.png").write_bytes(icon(192))
    print("Bundled verified source files:", json.dumps(hashes))

def brand():
    # Run after Flutter's official platform scaffolding. Never include web.
    android = APP / "android/app/src/main/AndroidManifest.xml"
    if android.exists():
        s = android.read_text(encoding="utf-8")
        s = re.sub(r'android:label="[^"]+"', 'android:label="HAI ĐẤT"', s, count=1)
        android.write_text(s, encoding="utf-8")
    for p in [*APP.glob("android/app/src/main/res/mipmap-*/ic_launcher.png"),
              *APP.glob("ios/Runner/Assets.xcassets/AppIcon.appiconset/*.png"),
              *APP.glob("macos/Runner/Assets.xcassets/AppIcon.appiconset/*.png")]:
        width, height = struct.unpack(">II", p.read_bytes()[16:24])
        if width != height:
            raise ValueError(f"Unexpected icon {p}")
        p.write_bytes(icon(width))
    ios = APP / "ios/Runner/Info.plist"
    if ios.exists():
        s = ios.read_text(encoding="utf-8")
        s = re.sub(r'(<key>CFBundleDisplayName</key>\s*<string>)[^<]+', r'\g<1>HAI ĐẤT', s)
        ios.write_text(s, encoding="utf-8")

if __name__ == "__main__":
    prepare()
    if "--brand" in sys.argv:
        brand()
