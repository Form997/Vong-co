"""Public presentation of releases; the archive is a pinned read-only build."""
from html import escape
import hashlib
import json
from pathlib import Path, PurePosixPath
import posixpath
import re

ROOT = Path(__file__).resolve().parents[1]
PAGE = "phien-ban/index.html"
ARCHIVE = "luu-tru/2026-12-28-phien-ban"
OLDER_ARCHIVE = "luu-tru/2026-12-28-video"
MANIFEST = ROOT / "data/releases/previous.json"
PREVIOUS_COMMIT = "8018b7c19602ab14aca2a7407b309da558865bd9"
PREVIOUS_REVISION = "98ac7ef8291c82d5ea3a42626d593a904272a9ca256bf5690f36d7c2ccefaa77"

def pinned_archive_paths():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data["commit"] != PREVIOUS_COMMIT or data["revision"] != PREVIOUS_REVISION or data["id"] != "2026-12-28-phien-ban":
        raise ValueError("Mã bản lưu trữ không khớp.")
    paths = data["files"]
    if len(paths) != 172 or "site-version.json" not in paths or "web/v3/index.html" not in paths:
        raise ValueError("Danh sách bản lưu trữ không đủ.")
    for name, digest in paths.items():
        p = PurePosixPath(name)
        if p.is_absolute() or name != p.as_posix() or ".." in p.parts or "\\" in name or not re.fullmatch("[0-9a-f]{64}",digest):
            raise ValueError("Đường dẫn hoặc mã băm không hợp lệ.")
        if name not in (".nojekyll", "robots.txt", "sitemap.xml") and p.suffix not in (".html", ".js", ".css", ".json"):
            raise ValueError("Tệp ngoài phạm vi dữ liệu công khai.")
    return paths

def add_archive(previous: Path, output: Path):
    """Only publish files matching the exact already-public pinned build."""
    previous = Path(previous)
    hashes = pinned_archive_paths()
    if previous.is_symlink() or not previous.is_dir():
        raise ValueError("Thư mục phiên bản trước không hợp lệ.")
    found = {p.relative_to(previous).as_posix() for p in previous.rglob("*") if p.is_file()}
    if found != set(hashes) or any(p.is_symlink() for p in previous.rglob("*")):
        raise ValueError("Bản lưu trữ thiếu hoặc thừa tệp.")
    for name, digest in hashes.items():
        if hashlib.sha256((previous / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Bản lưu trữ sai mã kiểm tra: " + name)
    files = []
    for name in hashes:
        if name in (".nojekyll","robots.txt","sitemap.xml"):
            continue
        data = (previous / name).read_bytes()
        # Preserve the already-published older archive at its original URL; never
        # nest duplicate archives with each release. Its bytes were hash-checked.
        older = name.startswith(OLDER_ARCHIVE + "/")
        destination = name if older else ARCHIVE + "/" + name
        dest = output / destination
        dest.parent.mkdir(parents=True, exist_ok=True)
        if name.endswith(".html") and not older:
            text = data.decode("utf-8")
            if name == PAGE:
                text = text.replace("../" + OLDER_ARCHIVE + "/", "../../" + OLDER_ARCHIVE.removeprefix("luu-tru/") + "/")
            href = posixpath.relpath(PAGE, posixpath.dirname(ARCHIVE + "/" + name)).removesuffix("index.html")
            banner = ('<aside aria-label="Bản lưu trữ" style="padding:12px 16px;background:#fff0ce;color:#463511;'
                      'font:600 14px/1.5 system-ui,sans-serif;text-align:center">'
                      'Bản lưu trữ 28/12/2026 · Chỉ xem, không thay đổi website chính. '
                      f'<a style="color:#163b30" href="{escape(href, quote=True)}">Trở về phiên bản mới nhất ↗</a></aside>')
            text = re.sub(r'<meta\s+name="robots"[^>]*>', '', text)
            text = text.replace("</head>", '<meta name="robots" content="noindex,follow"></head>', 1)
            text, count = re.subn(r"(<body\b[^>]*>)", lambda m:m.group(1)+banner, text, count=1)
            if count != 1:
                raise ValueError("Thiếu body ở bản lưu trữ.")
            data = text.encode("utf-8")
        dest.write_bytes(data)
        files.append(destination)
    return files

def release_link(relative):
    href = posixpath.relpath(PAGE, posixpath.dirname(relative) or ".").removesuffix("index.html")
    return f'<div class="release-shortcut"><a href="{escape(href,quote=True)}">↻ Phiên bản &amp; cập nhật</a></div>'

def render(archive_ready):
    archive = (f'<a class="release-button secondary" id="previous-release" href="../{ARCHIVE}/web/v3/">Quay về bản trước ↗</a>'
               if archive_ready else '<p class="release-muted">Bản lưu trữ không có trong gói chạy cục bộ này.</p>')
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Phiên bản &amp; cập nhật · HAI ĐẤT</title>
<link rel="canonical" href="https://form997.github.io/Vong-co/phien-ban/">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f3ed;color:#18312a;font:16px/1.65 system-ui,sans-serif}}
.release-main{{max-width:850px;margin:auto;padding:22px 18px 110px}}
a{{color:#245c4d;text-underline-offset:4px}}button,a{{touch-action:manipulation}}
h1{{font:500 clamp(30px,6vw,53px)/1.15 Georgia,serif;margin:12px 0}}h2{{font-size:21px;margin:0 0 12px}}
.release-hero{{padding:26px;border-radius:20px;background:#153c30;color:#fffef5; margin:18px 0}}
.release-hero p{{color:#d9e7dc}}.release-card{{padding:24px;border:1px solid #d5ddd1;border-radius:17px;background:#fffefb;margin:14px 0}}
.release-actions{{display:flex;flex-wrap:wrap;gap:10px}}.release-button{{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:10px 15px;border:1px solid #245c4d;border-radius:10px;background:#245c4d;color:#fff;font:700 14px/1.4 system-ui,sans-serif;text-decoration:none;cursor:pointer}}
.release-button.secondary{{background:#fffefb;color:#245c4d}}.release-button[hidden]{{display:none}}.release-button:disabled{{opacity:.6;cursor:wait}}.release-muted{{color:#536b60}}.release-status{{min-height:2em;margin-bottom:0}}
code{{overflow-wrap:anywhere}}:focus-visible{{outline:3px solid #ad7a33;outline-offset:3px}}footer{{padding:24px;background:#153c30;color:#edf4e8}}@media(max-width:480px){{.release-card,.release-hero{{padding:18px}}.release-actions>*{{width:100%}}}}
</style></head>
<body><main class="release-main"><a href="../web/v3/">← Trang chủ HAI ĐẤT</a>
<section class="release-hero"><p>TRUNG TÂM PHIÊN BẢN · HAI ĐẤT</p><h1>Phiên bản &amp; cập nhật</h1><p>Kiểm tra bản đang dùng, xem tính năng mới và mở lại bản lưu trữ.</p></section>
<section class="release-card" aria-labelledby="current-title"><h2 id="current-title">Bản hiện tại · Ứng dụng đa thiết bị</h2>
<p>Mã bản dựng: <code id="release-current">Đang đọc mã bản…</code></p>
<div class="release-actions"><button type="button" class="release-button" id="check-release" hidden>Kiểm tra &amp; cập nhật</button><a class="release-button secondary" href="#tinh-nang">Xem tính năng mới ↓</a>{archive}</div>
<p class="release-status" id="release-status" role="status" aria-live="polite">Bản website đang mở.</p><noscript><p>Bật JavaScript để kiểm tra cập nhật hoặc tải lại trang bằng trình duyệt.</p></noscript></section>
<section class="release-card" id="tinh-nang"><h2>Tính năng mới</h2><ul><li>Cài ứng dụng HAI ĐẤT trên máy tính và điện thoại; tùy chọn lưu bản đọc ngoại tuyến (không lưu video). <a href="../cai-dat/">Hướng dẫn cài đặt</a>.</li><li>Trung tâm quản lý phiên bản và kiểm tra cập nhật theo yêu cầu.</li><li>20 bản Tổ có trang video riêng, chia bốn nhóm Bắc, Lễ, Nam, Oán.</li><li>Danh mục 72 bài bản, tìm kiếm và lọc theo nhóm.</li><li>Hỗ trợ đọc nội dung, không thay đổi nguồn tư liệu đã kiểm chứng.</li></ul><p class="release-muted">Đây là ghi chú tính năng website, không phải nghiệm thu âm nhạc.</p></section>
<section class="release-card"><h2>Bản lưu trữ · 28/12/2026</h2><p>Bản quản lý phiên bản, trước khi thêm ứng dụng đa hệ điều hành. Mã bản: <code>{PREVIOUS_REVISION[:12]}</code>.</p>
<div class="release-actions"><a href="https://github.com/Form997/Vong-co/tree/{PREVIOUS_COMMIT}">Mã nguồn gốc ↗</a></div>
<p class="release-muted">Quay về bản trước chỉ mở bản lưu trữ riêng. Không hoàn tác main, không xóa dữ liệu. Chỉ người có quyền quản trị mới thay đổi bản chính thức trên GitHub.</p></section>
<section class="release-card"><h2>Nguồn chính thức</h2><p><a href="https://github.com/Form997/Vong-co">Kho Form997/Vong-co</a> · <a href="https://github.com/Form997/Vong-co/actions">Lịch sử kiểm thử</a> · <a href="../site-version.json">Mã phiên bản hiện hành</a>.</p><p>Không nhập mật khẩu hay mã truy cập GitHub vào website này. Bản sao hoặc bản sửa đổi ngoài kho chính không phải bản chính thức.</p></section>
</main><footer>HAI ĐẤT · Gìn giữ tiếng đờn, không đánh mất xuất xứ.</footer></body></html>"""
