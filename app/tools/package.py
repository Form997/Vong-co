"""Package native binaries, asserting that every bundle contains the local catalogue."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import tarfile
import zipfile

APP = Path(__file__).resolve().parents[1]
platform = sys.argv[1]
out = APP / "dist"
out.mkdir(exist_ok=True)
expected = (APP / "assets/library.json").read_bytes()
def verify(folder):
    files = list(folder.rglob("library.json"))
    if len(files) != 1 or files[0].read_bytes() != expected:
        raise ValueError("Missing or mismatched bundled offline data")
if platform == "android":
    src = APP / "build/app/outputs/flutter-apk/app-release.apk"
    with zipfile.ZipFile(src) as z:
        assert z.read("assets/flutter_assets/assets/library.json") == expected
        assert any(n.endswith("/libapp.so") for n in z.namelist())
        assert any(n.endswith("/libflutter.so") for n in z.namelist())
    archive = out / "HAI-DAT-android-preview.apk"
    shutil.copyfile(src, archive)
elif platform == "windows":
    folder = APP / "build/windows/x64/runner/Release"
    verify(folder)
    assert (folder / "hai_dat.exe").exists() and (folder / "flutter_windows.dll").exists()
    archive = out / "HAI-DAT-windows-x64.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                z.write(p, Path("HAI-DAT") / p.relative_to(folder))
elif platform == "linux":
    folder = APP / "build/linux/x64/release/bundle"
    verify(folder)
    assert (folder / "hai_dat").exists()
    archive = out / "HAI-DAT-linux-x64.tar.gz"
    with tarfile.open(archive, "w:gz") as t:
        t.add(folder, arcname="HAI-DAT")
elif platform in {"macos", "ios"}:
    parent = APP / ("build/macos/Build/Products/Release" if platform == "macos" else "build/ios/iphoneos")
    bundles = list(parent.glob("*.app"))
    assert len(bundles) == 1, bundles
    folder = bundles[0]
    verify(folder)
    archive = out / ("HAI-DAT-macos-preview.tar.gz" if platform == "macos" else "HAI-DAT-ios-unsigned.tar.gz")
    with tarfile.open(archive, "w:gz", dereference=False) as t:
        t.add(folder, arcname="HAI-DAT.app")
else:
    raise SystemExit("Unsupported platform")
sha = hashlib.sha256(archive.read_bytes()).hexdigest()
(out / (archive.name + ".sha256")).write_text(f"{sha}  {archive.name}\n", encoding="ascii")
print(f"Verified local data; {archive.name} {archive.stat().st_size:,} bytes SHA256 {sha}")
