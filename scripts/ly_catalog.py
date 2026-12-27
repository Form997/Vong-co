"""Publish only the audited bibliographic metadata of the Lý catalogue."""
import json
import re
from collections import Counter
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit

CATALOG = Path(__file__).resolve().parents[1] / 'data/ly/danh-muc.json'
PAGE = 'ly/index.html'
LEVELS = ('Hồ sơ chi tiết', 'Nhiều dẫn nguồn', 'Một dẫn nguồn', 'Mã thư mục')
DOSSIER_LINKS = {'LY019': '01-ly-cay-bong/', 'LY163': '02-ly-con-sao-go-cong/'}
FIELDS = {'id', 'name', 'alias', 'zone', 'cat', 'level', 'loc', 'src'}


def validate(data):
    if set(data) != {'schema_version', 'reviewed_on', 'items', 'sources'} or data['schema_version'] != 1:
        raise ValueError('Danh mục lý sai cấu trúc')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', data['reviewed_on']):
        raise ValueError('Ngày rà soát không hợp lệ')
    ids = set()
    used = set()
    sources = data['sources']
    for key, source in sources.items():
        if not re.fullmatch(r'S\d{3}', key) or set(source) != {'name','url'} or not source['name']:
            raise ValueError('Nguồn lý sai cấu trúc')
        url = urlsplit(source['url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            raise ValueError('Nguồn lý phải là URL HTTPS công khai')
    for row in data['items']:
        if set(row) != FIELDS or not re.fullmatch(r'(?:LY\d{3}|TM\d{5}|CM\d{2}|LYA\d{3})', row['id']) or row['id'] in ids:
            raise ValueError('Mã danh mục lý sai hoặc trùng')
        if any(not isinstance(row[k], str) or len(row[k]) > 200 for k in FIELDS - {'src'}):
            raise ValueError('Chỉ chấp nhận trường mô tả ngắn')
        if not row['name'] or not row['zone'] or not row['cat'] or row['level'] not in LEVELS:
            raise ValueError('Thông tin lý không hợp lệ')
        if not isinstance(row['src'], list) or not row['src'] or len(set(row['src'])) != len(row['src']) or not set(row['src']) <= set(sources):
            raise ValueError('Mục lý thiếu nguồn')
        ids.add(row['id'])
        used.update(row['src'])
    if not ids or used != set(sources):
        raise ValueError('Nguồn lý không khớp danh mục')
    return data


def load_catalog():
    return validate(json.loads(CATALOG.read_text(encoding='utf-8')))


def render_catalog(data):
    validate(data)
    items = data['items']
    sources = data['sources']
    counts = Counter(row['level'] for row in items)
    def options(values):
        return ''.join(f'<option>{esc(v)}</option>' for v in values)
    rendered = []
    for row in items:
        rid = esc(row['id'])
        refs = ' '.join(f'<a href="#{esc(key)}" title="{esc(sources[key]["name"], quote=True)}">{esc(key)}</a>' for key in row['src'])
        dossier = f'<br><a href="{DOSSIER_LINKS[rid]}">Mở hồ sơ chi tiết ↗</a>' if rid in DOSSIER_LINKS else ''
        rendered.append(f'<tr id="{rid}" data-zone="{esc(row["zone"],quote=True)}" data-level="{esc(row["level"],quote=True)}"><th scope="row"><strong>{esc(row["name"])}</strong><br><small>{rid}</small>{dossier}</th><td>{esc(row["alias"]) or "—"}</td><td>{esc(row["zone"])}<br><small>{esc(row["cat"])}</small></td><td>{esc(row["level"])}<br><small>{esc(row["loc"])}</small></td><td class="refs">{refs}</td></tr>')
    bibliography = ''.join(f'<li id="{esc(key)}"><strong>{esc(key)}</strong> · <a href="{esc(src["url"],quote=True)}">{esc(src["name"])}</a></li>' for key,src in sources.items())
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Danh mục điệu lý · HAI ĐẤT</title><meta name="description" content="Tra cứu tên điệu lý, vùng miền, dị bản và nguồn tư liệu.">
<link rel="canonical" href="https://form997.github.io/Vong-co/ly/">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f6f4ee;color:#18312a;font:16px/1.65 system-ui,sans-serif}}main{{max-width:1140px;padding:24px;margin:auto}}a{{color:#176658;text-underline-offset:3px;overflow-wrap:anywhere}}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{{outline:3px solid #b48b4d;outline-offset:3px}}h1{{font:500 clamp(2rem,5vw,3.2rem)/1.2 Georgia,serif;margin:.4em 0}}h2{{font-family:Georgia,serif}}.hero{{color:#f8faf3;background:#153d32;border-radius:18px;padding:28px}}.hero p{{max-width:760px}}.notice{{border-left:4px solid #a17b38;background:#fff5df;padding:14px;margin:18px 0}}.filters{{display:grid;grid-template-columns:2fr 1fr 1fr auto;gap:12px;align-items:end;background:#fffefb;padding:16px;border-radius:14px;border:1px solid #d5ded5}}label{{display:block;font-weight:650}}input,select,button{{display:block;width:100%;min-height:42px;font:inherit;padding:8px;border:1px solid #aab9ac;border-radius:7px;background:#fff;color:#18312a}}button{{cursor:pointer;background:#e8f1e8}}table{{border-collapse:collapse;width:100%;background:#fffefb}}th,td{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #d7e1d5;overflow-wrap:anywhere}}thead{{background:#e8eee5}}small{{color:#526659}}.refs a{{display:inline-block;margin:1px 5px 1px 0}}li{{margin:8px 0;overflow-wrap:anywhere}}[hidden]{{display:none!important}}@media(max-width:720px){{main{{padding:14px}}.hero{{padding:20px}}.filters{{grid-template-columns:1fr}}table,tbody,tr,th,td{{display:block;width:100%}}thead{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}tbody tr{{margin:12px 0;padding:10px;border-radius:12px;border:1px solid #d5ded5}}th,td{{padding:5px;border:0}}td:nth-child(2):before{{content:"Tên khác/ghi chú: ";font-weight:650}}td:nth-child(3):before{{content:"Vùng: ";font-weight:650}}td:nth-child(4):before{{content:"Mức tư liệu: ";font-weight:650}}td:nth-child(5):before{{content:"Nguồn: ";font-weight:650}}}}
</style><script defer src="../web/v3/ly-catalog.js"></script></head><body class="heritage-catalog"><main>
<nav aria-label="Điều hướng"><a href="../web/v3/#bai-ly">← Thư viện HAI ĐẤT</a> · <a href="#danh-muc">Danh mục</a> · <a href="#so-nguon">Sổ nguồn</a></nav>
<header class="hero"><p>HAI ĐẤT · Nghiên cứu di sản</p><h1>Danh mục điệu lý Việt Nam</h1><p>Tra tên bài, dị bản ghi nhận, vùng miền và dẫn nguồn.</p><div class="catalog-metrics"><div><strong>{len(items)}</strong><span>Mục tra cứu</span></div><div><strong>{len(sources)}</strong><span>Dẫn nguồn</span></div><div><strong>{counts['Hồ sơ chi tiết']}</strong><span>Hồ sơ chi tiết</span></div></div><p class="catalog-date">Rà soát ngày {esc(data['reviewed_on'])} · Dữ liệu đang nghiên cứu</p></header>
<p class="notice"><strong>Phạm vi:</strong> {counts['Hồ sơ chi tiết']} hồ sơ chi tiết, {counts['Nhiều dẫn nguồn']} mục nhiều dẫn nguồn, {counts['Một dẫn nguồn']} mục một dẫn nguồn, {counts['Mã thư mục']} mục chỉ có mã thư mục. Cùng tên có thể là dị bản hoặc biểu ghi riêng. Không khẳng định đủ 469 điệu lý hoặc đã xác thực diễn xướng. Không công bố lời ca, ký âm hay âm thanh.</p>
<section id="danh-muc"><h2>Tra cứu danh mục</h2><div id="ly-filters" class="filters" hidden><label>Tìm theo tên, tên khác, mã<input id="ly-query" type="search" maxlength="150" placeholder="Ví dụ: lý cây bông"></label><label>Vùng miền<select id="ly-zone"><option value="">Tất cả</option>{options(sorted({r['zone'] for r in items}))}</select></label><label>Mức tư liệu<select id="ly-level"><option value="">Tất cả</option>{options(LEVELS)}</select></label><button id="ly-reset" type="button">Xóa lọc</button></div>
<div class="catalog-result"><p id="ly-count" role="status" aria-live="polite">{len(items)} / {len(items)} mục</p><label id="ly-size-label" hidden>Hiển thị<select id="ly-size"><option value="24">24 mục / trang</option><option value="48">48 mục / trang</option><option value="all">Tất cả</option></select></label></div>
<table aria-label="Danh mục điệu lý"><thead><tr><th scope="col">Tên / mã</th><th scope="col">Tên khác / ghi chú</th><th scope="col">Vùng / nhóm</th><th scope="col">Mức tư liệu / vị trí</th><th scope="col">Dẫn nguồn</th></tr></thead><tbody>{''.join(rendered)}</tbody></table><p id="ly-empty" hidden>Không có mục phù hợp. Hãy đổi bộ lọc.</p><nav id="ly-pagination" class="catalog-pagination" aria-label="Phân trang danh mục" hidden><button type="button" id="ly-prev">← Trang trước</button><output id="ly-page" aria-live="polite"></output><button type="button" id="ly-next">Trang sau →</button></nav></section>
<section id="so-nguon"><h2>Sổ nguồn · {len(sources)} dẫn mục</h2><p>Liên kết ngoài dùng để tra cứu theo nguồn gốc. Số mục dẫn nguồn không đồng nghĩa với số bản thu hoặc điệu độc lập.</p><ul>{bibliography}</ul><p><a href="../data/ly/danh-muc.json">Tải dữ liệu danh mục JSON</a> · <a href="#danh-muc">Về danh mục ↑</a></p></section></main></body></html>'''
