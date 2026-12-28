"""Generate only the native platform runner from the pinned Flutter SDK."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

APP = Path(__file__).resolve().parents[1]
PLATFORMS = {"android", "ios", "windows", "macos", "linux"}
platform = sys.argv[1]
if platform not in PLATFORMS:
    raise SystemExit("Expected one native platform")
if (APP / platform).exists():
    raise SystemExit("Platform directory already exists; refusing to overwrite.")
flutter = shutil.which("flutter")
if not flutter:
    raise SystemExit("Flutter SDK must be on PATH")
with tempfile.TemporaryDirectory() as tmp:
    shell = Path(tmp) / "hai_dat"
    subprocess.run([flutter, "create", "--no-pub", "--platforms", platform,
                    "--project-name", "hai_dat", "--org", "vn.form997", str(shell)], check=True,
                   shell=sys.platform == "win32")
    shutil.copytree(shell / platform, APP / platform)
    shutil.copyfile(shell / ".metadata", APP / ".metadata")
subprocess.run([sys.executable, str(APP / "tools/prepare.py"), "--brand"], check=True)
