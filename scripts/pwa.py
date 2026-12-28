"""Generate installable and offline components for the public website."""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import posixpath
import struct
import zlib
from html import escape

ROOT=Path(__file__).resolve().parents[1]
PAGE="cai-dat/index.html"
MANIFEST="manifest.webmanifest"
WORKER="service-worker.js"
PRECACHE="pwa-precache.json"
ICON_DIR="web/v3/pwa"
INSTALL_SCRIPT=f"{ICON_DIR}/install.js"
ICONS=[f"{ICON_DIR}/icon-{n}.png" for n in (180,192,512)]
FILES=[PAGE,MANIFEST,WORKER,PRECACHE,INSTALL_SCRIPT,*ICONS]
REVISION_PLACEHOLDER="__HAI_DAT_REVISION__"

def icon(size:int)->bytes:
    """Deterministic vector-like jade mark, no external fonts or image assets."""
    def pixel(x,y):
        # Gold double ring, white stylised Đ with a horizontal stroke.
        x,y=(x+.5)/size,(y+.5)/size
        center=math.hypot(x-.5,y-.5)
        gold=(224,193,131); white=(253,251,238); jade=(24,66,53)
        if .355<center<.365:return gold
        outer=((x-.44)/.23)**2+((y-.5)/.245)**2<1 and x>=.43
        inner=((x-.44)/.158)**2+((y-.5)/.172)**2<1 and x>=.45
        stem=.34<x<.44 and .255<y<.745
        bar=.26<x<.53 and .472<y<.526
        if (outer and not inner) or stem or bar:return white
        return jade
    raw=b"".join(b"\x00"+bytes(v for x in range(size) for v in pixel(x,y)) for y in range(size))
    def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")

def prepare(target:Path):
    manifest={"name":"HAI ĐẤT · Vọng cổ","short_name":"HAI ĐẤT","lang":"vi","id":"./","scope":"./","start_url":"./web/v3/","display":"standalone","background_color":"#f5f3ed","theme_color":"#184235","description":"Thư viện di sản đờn ca tài tử Nam Bộ","icons":[{"src":path,"sizes":f"{n}x{n}","type":"image/png","purpose":"any"} for n,path in zip((180,192,512),ICONS)]}
    (target/MANIFEST).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for n,path in zip((180,192,512),ICONS):
        p=target/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(icon(n))
    (target/INSTALL_SCRIPT).write_bytes((ROOT/INSTALL_SCRIPT).read_bytes())
    p=target/PAGE;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(render(),encoding="utf-8")

def cache_paths(target:Path):
    return sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file() and not p.relative_to(target).as_posix().startswith("luu-tru/") and p.suffix in (".html",".css",".js",".json",".png",".webmanifest") and p.relative_to(target).as_posix() not in (WORKER,PRECACHE,"site-version.json"))

def prepare_worker(target:Path):
    paths=cache_paths(target)
    script=(ROOT/ICON_DIR/"service-worker.js").read_text(encoding="utf-8").replace("__HAI_DAT_PATHS__",json.dumps(paths,ensure_ascii=True))
    (target/WORKER).write_text(script,encoding="utf-8")

def finish(target:Path,revision:str):
    worker=target/WORKER
    worker.write_text(worker.read_text(encoding="utf-8").replace(REVISION_PLACEHOLDER,revision),encoding="utf-8")
    info={"version":revision,"files":{name:hashlib.sha256((target/name).read_bytes()).hexdigest() for name in cache_paths(target)}}
    (target/PRECACHE).write_text(json.dumps(info,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf-8")

def metadata(relative:str):
    def rel(path):return escape(posixpath.relpath(path,posixpath.dirname(relative) or "."),quote=True)
    return (f'<link rel="manifest" href="{rel(MANIFEST)}">\n'
            '<meta name="theme-color" content="#184235">\n'
            f'<link rel="apple-touch-icon" href="{rel(ICONS[0])}">\n'
            f'<script defer src="{rel(INSTALL_SCRIPT)}"></script>\n')

def link(relative:str):
    path=posixpath.relpath(PAGE,posixpath.dirname(relative) or ".").removesuffix("index.html")
    return f'<div class="release-shortcut"><a href="{escape(path,quote=True)}">Cài ứng dụng HAI ĐẤT ↓</a></div>'

def render():
    return """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cài ứng dụng · HAI ĐẤT</title><link rel="canonical" href="https://form997.github.io/Vong-co/cai-dat/">
<style>*{box-sizing:border-box}body{margin:0;background:#f5f3ed;color:#18312a;font:16px/1.65 system-ui,sans-serif}.app-main{max-width:810px;margin:auto;padding:22px 16px 100px}a{color:#245c4d;text-underline-offset:4px}.app-hero{background:#153c30;color:#fffef5;border-radius:20px;padding:22px;margin:15px 0;display:grid;grid-template-columns:76px minmax(0,1fr);gap:12px 18px;align-items:center}.app-hero>button{grid-column:1/-1;justify-self:start}.app-hero img{width:76px;border-radius:18px}.app-hero h1{font:500 clamp(25px,5vw,40px)/1.2 Georgia,serif;margin:0}.app-hero p{font-size:14px;margin:8px 0;color:#d8e6d9}.app-card{background:#fffefb;border:1px solid #d5ddd1;border-radius:17px;margin:14px 0;padding:20px}.app-actions{display:flex;gap:10px;flex-wrap:wrap}.app-btn{border:1px solid #245c4d;border-radius:10px;padding:12px 16px;min-height:46px;background:#245c4d;color:white;font:700 14px/1.4 system-ui;cursor:pointer}.app-btn[hidden]{display:none}.app-btn:disabled{opacity:.6;cursor:wait}details{border-bottom:1px solid #d5ddd1;padding:9px 0}summary{cursor:pointer;font-weight:700;min-height:42px;padding:7px 0}:focus-visible{outline:3px solid #ad7a33;outline-offset:3px}footer{background:#153c30;color:#edf4e8;padding:24px}@media(max-width:450px){.app-btn{width:100%}.app-hero img{width:64px}.app-hero{padding:18px;grid-template-columns:64px minmax(0,1fr)}}</style></head>
<body><main class="app-main"><a href="../web/v3/">← Trang chủ HAI ĐẤT</a><section class="app-hero"><img src="../web/v3/pwa/icon-192.png" alt=""><div><h1>Cài ứng dụng HAI ĐẤT</h1><p>Nhẹ, dùng chung dữ liệu trên máy tính và điện thoại.</p></div></section>
<section class="app-card"><h2>Cài đặt &amp; đọc ngoại tuyến</h2><div class="app-actions"><button class="app-btn" id="install-app" hidden>Cài ứng dụng</button><button class="app-btn" id="offline-app" hidden>Lưu bản để đọc ngoại tuyến</button><button class="app-btn" id="clear-offline" hidden>Xóa bản lưu trên máy</button></div>
<p id="app-status" role="status" aria-live="polite">Dùng hướng dẫn bên dưới để cài. Nếu muốn đọc không có mạng, hãy lưu bản trước khi ngắt kết nối.</p>
<p>Chỉ lưu các trang và dữ liệu nghiên cứu công khai. Video và nguồn bên ngoài vẫn cần Internet. Không tự tải âm thanh, không yêu cầu tài khoản.</p></section>
<section class="app-card"><h2>Chọn hệ điều hành</h2>
<details open><summary>Android</summary><p>Mở trang bằng Chrome → menu ⋮ → Thêm vào màn hình chính hoặc Cài đặt ứng dụng.</p></details>
<details><summary>iPhone / iPad</summary><p>Mở Safari → Chia sẻ → Thêm vào màn hình chính → Mở dưới dạng ứng dụng web (nếu có) → Thêm.</p></details>
<details><summary>Windows / macOS / Linux</summary><p>Mở Chrome hoặc Edge → menu trình duyệt → Cài đặt trang dưới dạng ứng dụng. Trình duyệt có hỗ trợ sẽ tạo biểu tượng mở ứng dụng riêng.</p></details>
<details><summary>Hệ điều hành khác</summary><p>Mở website bằng trình duyệt có hỗ trợ. Nếu không có chức năng cài đặt, vẫn dùng web bình thường.</p></details>
<p><a href="https://support.google.com/chrome/answer/9658361">Hướng dẫn Chrome</a> · <a href="https://support.apple.com/guide/iphone/open-as-web-app-iphea86e5236/27/ios/27">Hướng dẫn iPhone</a></p>
</section><section class="app-card"><h2>Cập nhật</h2><p><a href="../phien-ban/">Trung tâm phiên bản</a> kiểm tra bản mới. Khi có mạng, mở lại trang cài đặt và lưu bản mới nếu cần. Bộ nhớ có thể bị hệ điều hành dọn; khi đó cần lưu lại. Đây là ứng dụng web, không phải tệp EXE/APK/IPA gốc của từng hệ điều hành.</p></section></main><footer>HAI ĐẤT · Thư viện di sản âm nhạc</footer></body></html>"""
