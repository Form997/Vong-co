"""Render the source register of 72 catalogue slots; no music or lyrics."""
from collections import Counter
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit
import re
from v3_validate import strict_load

CATALOG = Path(__file__).resolve().parents[1] / "data/bai-ban/72/danh-muc.json"
PAGE = "bai-ban/index.html"
GROUPS = {"BAC": 36, "LE": 7, "NAM": 3, "OAN": 6, "NGU": 8, "NHI": 2, "LHU": 10}
LEVELS = {
    "group_formula_verified_individual_variant_unverified": "Vị trí cấu trúc · chưa kiểm bản riêng",
    "title_and_group_verified": "Tên và nhóm đã đọc được",
    "title_verified_older_six_membership_inferred": "Tên có nguồn · thuộc hệ cũ còn suy luận",
    "title_and_group_verified_in_older_classification": "Tên có nguồn · hệ phân loại cũ",
    "source_title_disagreement": "Tên giữa các nguồn chưa thống nhất",
}
ROOT_FIELDS = {"schema_version", "catalog", "attribution", "checked_at", "scope", "groups", "counts", "sources", "entries"}
SOURCE_FIELDS = {"id", "title", "publisher", "url", "locator", "role", "access_status", "checked_at"}
ROW_REQUIRED = {"id", "group", "display_label", "label_kind", "evidence_status", "sources", "source_locator", "overlap", "specific_score_verified", "performance_verified"}
ROW_ALLOWED = ROW_REQUIRED | {"family", "form_class", "tempo_class", "ban_to_family_path", "source_spellings", "note"}
OVERLAP = {
    "same_family_not_exact_variant": "Cùng họ bản Tổ; chưa xác nhận đúng dị bản",
    "existing_ban_to_family": "Đã có hồ sơ họ bản Tổ",
    "no_ban_to_family_match_identified": "Chưa xác định trùng họ bản Tổ",
}

def check_text(value, limit=700):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("Trường metadata sai hoặc quá dài")

def check_url(value):
    check_text(value, 1000)
    p = urlsplit(value)
    if p.scheme != "https" or not p.hostname or p.username or p.password or any(c.isspace() for c in value):
        raise ValueError("Nguồn phải là URL HTTPS công khai")

def validate(data, pieces):
    if not isinstance(data, dict) or set(data) != ROOT_FIELDS or data["schema_version"] != "0.1":
        raise ValueError("Sai phiên bản danh mục 72")
    for key in ("catalog", "attribution", "scope"):
        check_text(data[key])
    date.fromisoformat(data["checked_at"])
    groups = {}
    for g in data["groups"]:
        if set(g) != {"id", "label", "catalog_slots"} or g["id"] in groups:
            raise ValueError("Nhóm sai hoặc trùng")
        check_text(g["label"])
        groups[g["id"]] = g["catalog_slots"]
    if groups != GROUPS:
        raise ValueError("Sai cơ cấu 72 vị trí")
    sources = {}
    for src in data["sources"]:
        if set(src) != SOURCE_FIELDS or not re.fullmatch(r"S\d{2}", src["id"]) or src["id"] in sources:
            raise ValueError("Nguồn sai hoặc trùng")
        for key in SOURCE_FIELDS - {"url"}:
            check_text(src[key])
        check_url(src["url"])
        date.fromisoformat(src["checked_at"])
        if src["access_status"] != "opened_readable_passage":
            raise ValueError("Chỉ xuất bản sổ nguồn đã đọc")
        sources[src["id"]] = src
    if len(sources) != 8 or len({s["url"] for s in sources.values()}) != 8:
        raise ValueError("Sai sổ nguồn")
    piece_paths = {p["readme_document"]: p["slug"] for p in pieces}
    ids, used, overlap, matrix = set(), set(), set(), set()
    counts = Counter()
    for r in data["entries"]:
        if not ROW_REQUIRED <= set(r) <= ROW_ALLOWED or r["group"] not in GROUPS:
            raise ValueError("Chỉ chấp nhận metadata đã định nghĩa")
        if not re.fullmatch(r"72-" + r["group"] + r"-\d{2}", r["id"]) or r["id"] in ids:
            raise ValueError("Mã vị trí sai hoặc trùng")
        ids.add(r["id"])
        counts[r["group"]] += 1
        for key in set(r) - {"sources", "source_spellings", "specific_score_verified", "performance_verified"}:
            check_text(r[key])
        if "source_spellings" in r:
            if not isinstance(r["source_spellings"], list) or len(r["source_spellings"]) > 8:
                raise ValueError("Tên ghi khác sai")
            for spelling in r["source_spellings"]:
                check_text(spelling, 150)
        if not isinstance(r["sources"], list) or not r["sources"] or len(r["sources"]) != len(set(r["sources"])) or not set(r["sources"]) <= set(sources):
            raise ValueError("Vị trí thiếu nguồn")
        used.update(r["sources"])
        if r["specific_score_verified"] is not False or r["performance_verified"] is not False or r["evidence_status"] not in LEVELS or r["overlap"] not in OVERLAP:
            raise ValueError("Không được nâng mức nghiệm thu")
        path = r.get("ban_to_family_path")
        if path is not None:
            if path not in piece_paths or r["overlap"] == "no_ban_to_family_match_identified":
                raise ValueError("Hồ sơ Tổ không tồn tại hoặc sai quan hệ")
            overlap.add(path)
        elif r["overlap"] != "no_ban_to_family_match_identified":
            raise ValueError("Thiếu liên kết họ bản Tổ")
        if r["group"] == "BAC":
            if (r["label_kind"] != "structural_slot_not_source_title"
                or r["evidence_status"] != "group_formula_verified_individual_variant_unverified"
                or r["overlap"] != "same_family_not_exact_variant"
                or r.get("form_class") not in {"Thủ", "Vĩ"}
                or r.get("tempo_class") not in {"Trường / Chấn", "Vắn / Đoản", "Tấu / Tẩu mã"}
                or not path or not r.get("family")):
                raise ValueError("Không được coi vị trí Bắc là tên bản đã kiểm")
            key = (path, r["form_class"], r["tempo_class"])
            if key in matrix:
                raise ValueError("Ô cấu trúc Bắc trùng")
            matrix.add(key)
        elif (r["label_kind"] != "attested_title" or r["evidence_status"] == "group_formula_verified_individual_variant_unverified"
              or any(k in r for k in ("family", "form_class", "tempo_class"))):
            raise ValueError("Sai loại tên ngoài Bắc")
    expected_counts = {"catalog_slots": 72, "structured_bac_slots": 36, "named_non_bac_slots": 36, "ban_to_families_linked": 20,
                       "individually_verified_scores": 0, "performances_accepted": 0, "opened_sources": 8}
    if counts != GROUPS or len(ids) != 72 or len(matrix) != 36 or len({m[0] for m in matrix}) != 6 or len(overlap) != 20 or (used | {"S05"}) != set(sources) or data["counts"] != expected_counts:
        raise ValueError("Số liệu danh mục không khớp")
    return data

def load_catalog(pieces):
    return validate(strict_load(CATALOG), pieces)

def render_catalog(data, pieces):
    validate(data, pieces)
    labels = {g["id"]: g["label"] for g in data["groups"]}
    sources = {s["id"]: s for s in data["sources"]}
    piece_paths = {p["readme_document"]: p["slug"] for p in pieces}
    def option(value, label):
        return f'<option value="{esc(value, quote=True)}">{esc(label)}</option>'
    group_options = option("", "Tất cả 7 nhóm") + "".join(option(k, f"{labels[k]} ({n})") for k, n in GROUPS.items())
    level_options = option("", "Tất cả mức tư liệu") + "".join(option(k, v) for k, v in LEVELS.items())
    cards = []
    for r in data["entries"]:
        group = esc(labels[r["group"]])
        ref = " ".join(f'<a href="#{esc(k)}" aria-label="{esc(sources[k]["title"],quote=True)}">{esc(k)}</a>' for k in r["sources"])
        linked = (f'<a class="family-link" href="../bai/{esc(piece_paths[r["ban_to_family_path"]],quote=True)}/">Hồ sơ họ bản Tổ ↗</a>'
                  if "ban_to_family_path" in r else "")
        note = f'<p class="entry-note">{esc(r["note"])}</p>' if r.get("note") else ""
        names = f'<p>Tên ghi khác: {esc(" · ".join(r["source_spellings"]))}</p>' if r.get("source_spellings") else ""
        search = " ".join([r["id"], r["display_label"], labels[r["group"]], *r.get("source_spellings", [])])
        cards.append(f'<article class="entry" id="{esc(r["id"])}" data-group="{esc(r["group"])}" data-level="{esc(r["evidence_status"])}" data-search="{esc(search,quote=True)}">'
                     f'<div class="entry-top"><span>{group}</span><a class="entry-id" href="#{esc(r["id"])}" aria-label="Liên kết vị trí {esc(r["id"])}">{esc(r["id"])}</a></div>'
                     f'<h3>{esc(r["display_label"])}</h3><p class="evidence">{esc(LEVELS[r["evidence_status"]])}</p>'
                     f'<p class="relation">{esc(OVERLAP[r["overlap"]])}</p>{names}{note}'
                     f'<details class="entry-evidence"><summary>Vị trí kiểm chứng</summary><p>{esc(r["source_locator"])}</p></details>'
                     f'<div class="entry-footer"><span class="refs">Nguồn: {ref}</span>{linked}</div></article>')
    bibliography = "".join(f'<li id="{esc(s["id"])}"><span class="source-id">{esc(s["id"])}</span><div><h3>{esc(s["title"])}</h3>'
                           f'<p>{esc(s["publisher"])} · {esc(s["locator"])}</p><p>{esc(s["role"])}</p>'
                           f'<a href="{esc(s["url"],quote=True)}" target="_blank" rel="noopener noreferrer">Mở tài liệu gốc ↗</a>'
                           f' <small>Đã đọc đoạn liên quan ngày {esc(s["checked_at"])}</small></div></li>' for s in data["sources"])
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>72 bài bản tài tử · HAI ĐẤT</title>
<meta name="description" content="Tra cứu 72 vị trí danh mục cổ nhạc Nam phần, tên, nhóm, dị bản và chứng cứ nguồn.">
<link rel="canonical" href="https://form997.github.io/Vong-co/bai-ban/">
<link rel="stylesheet" href="../web/v3/bai-ban.css">
<script defer src="../web/v3/bai-ban.js"></script></head>
<body class="bai-ban-catalog"><main>
<nav class="crumbs" aria-label="Điều hướng"><a href="../web/v3/">← HAI ĐẤT</a><a href="../web/v3/#tra-cuu">20 bản Tổ</a><a href="../ly/">Bài lý</a><a href="#so-nguon">Sổ nguồn</a></nav>
<header class="hero"><p class="kicker">THƯ VIỆN DI SẢN · DANH MỤC NGHIÊN CỨU</p>
<h1>72 bài bản<br><em>cổ nhạc Nam phần</em></h1><p>Thất thập nhị huyền công · Hệ danh mục thường gắn với nhạc sư Nguyễn Văn Thinh (Giáo Thinh).</p>
<a class="hero-cta" href="#danh-muc">Tra cứu ngay ↓</a>
<div class="catalog-metrics"><div><strong>72</strong><span>Vị trí danh mục</span></div><div><strong>7</strong><span>Nhóm bài bản</span></div><div><strong>8</strong><span>Nguồn đã đọc</span></div><div><strong>0</strong><span>Nghiệm thu diễn xướng</span></div></div>
<p class="catalog-date">Rà nguồn ngày {esc(data['checked_at'])} · Dữ liệu nghiên cứu</p></header>
<aside class="notice"><strong>Đọc đúng con số 72.</strong> 36 vị trí Bắc thuộc 6 họ bản, còn 36 vị trí ngoài Bắc có tên nguồn. Không phải 72 tác phẩm độc lập, không cộng thêm 20 bản Tổ. Hai vị trí Oán còn suy luận, hai vị trí Thập Thủ có tên khác nhau giữa nguồn. Chưa xem bảng gốc Giáo Thinh; không có ký âm, lời hay bản thu.</aside>
<section id="danh-muc" aria-labelledby="catalog-title"><div class="section-head"><div><p class="kicker">DANH MỤC THEO HỆ</p><h2 id="catalog-title">Tìm bài bản</h2></div><a href="#so-nguon">Xem sổ nguồn ↓</a></div>
<div class="filters" id="bb-filters" hidden><label>Tên, tên khác hoặc mã<input type="search" id="bb-query" maxlength="150" placeholder="Ví dụ: Tương Tư, Bắc, 72-NGU-06"></label>
<label>Nhóm<select id="bb-group">{group_options}</select></label><label>Mức chứng cứ<select id="bb-level">{level_options}</select></label><button type="button" id="bb-reset">Xóa lọc</button></div>
<div class="result"><p id="bb-count" role="status" aria-live="polite">72 / 72 vị trí</p><label id="bb-size-label" hidden>Hiển thị<select id="bb-size"><option value="12">12 vị trí / trang</option><option value="24">24 vị trí / trang</option><option value="all">Tất cả</option></select></label></div>
<div class="entries" id="bb-entries">{''.join(cards)}</div><p class="empty" id="bb-empty" hidden>Không có vị trí phù hợp. Thử đổi tên tìm hoặc xóa lọc.</p>
<nav class="pagination" id="bb-pagination" hidden aria-label="Phân trang"><button type="button" id="bb-prev">← Trang trước</button><output id="bb-page" aria-live="polite"></output><button type="button" id="bb-next">Trang sau →</button></nav></section>
<section id="so-nguon" class="sources" aria-labelledby="source-title"><p class="kicker">CHỨNG CỨ VÀ GIỚI HẠN</p><h2 id="source-title">Sổ nguồn · 8 tài liệu</h2>
<p>Liên kết gốc đã mở và đọc đoạn liên quan ngày {esc(data['checked_at'])}. Điều này không thay thế phản biện chuyên ngành. S03 và S04 cùng tác giả.</p><p>{esc(data['attribution'])}</p>
<ul class="source-list">{bibliography}</ul><p class="links"><a href="../data/bai-ban/72/danh-muc.json">Dữ liệu JSON ↗</a><a href="https://github.com/Form997/Vong-co/blob/main/docs/72-bai-ban.md">Biên bản đối chiếu GitHub ↗</a><a href="#danh-muc">Về danh mục ↑</a></p>
</section><footer>HAI ĐẤT · Tư liệu nghiên cứu · <a href="../web/v3/legal.html">Pháp lý và quyền sử dụng</a></footer></main></body></html>"""
