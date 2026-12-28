"""Link-only reference register. Never fetch, embed, or reproduce recordings."""
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit
import re
from v3_validate import strict_load
from v3_family_pages import FAMILIES
DATA = Path(__file__).resolve().parents[1] / "data/dien-xuong/20-ban-to.json"
PAGE = "dien-xuong/index.html"
VIDEO_CSS = ".video-provenance{margin-top:12px;font-size:13px;color:#526659}.video-provenance summary{font-weight:650;cursor:pointer;min-height:32px}.video-ref{border-radius:14px;background:#f6f8f2;border:1px solid #e0e7dd;padding:20px;overflow-wrap:anywhere;min-width:0}.video-ref h3{font-size:19px;line-height:1.4;margin:0 0 10px}.video-ref p{font-size:14px;color:#526659;margin:9px 0}.video-ref a.video-watch{display:inline-flex;min-height:44px;align-items:center;margin-top:8px}@media(max-width:600px){.video-ref{padding:15px}}"
FIELDS = {"video_id","date","variant","scope","kind","artist","title","channel","channel_url","watch_url","metadata_check","performance_review","rights"}
NOTICE = ("Chỉ có liên kết ngoài, tiêu đề/mô tả và người đăng. Kiểm tra YouTube oEmbed trả HTTP 200; "
          "chưa kiểm hình ảnh, nghe, thẩm định lòng bản, nhịp hoặc quyền tái sử dụng. "
          "Có bản trọn theo mô tả nguồn, bản trích và liên khúc. Không phải 20/20 nghiệm thu diễn xướng.")
def short(value, limit=450):
    if not isinstance(value,str) or not value.strip() or len(value)>limit:
        raise ValueError("Metadata video sai hoặc quá dài")
def validate(data, pieces):
    if set(data)!={"schema_version","checked_on","scope","pieces"} or data["schema_version"]!=1:
        raise ValueError("Sai cấu trúc danh mục video")
    date.fromisoformat(data["checked_on"])
    short(data["scope"],800)
    expected={p["id"]:(p["slug"],p["title"]) for p in pieces}
    seen=set()
    for p in data["pieces"]:
        if set(p)!={"piece_id","slug","title","links"} or p["piece_id"] in seen or expected.get(p["piece_id"])!=(p["slug"],p["title"]):
            raise ValueError("Sai mã, tên hoặc trùng bản Tổ")
        seen.add(p["piece_id"])
        if not isinstance(p["links"],list) or not p["links"] or len(p["links"])>8:
            raise ValueError("Bản Tổ thiếu liên kết")
        urls=set()
        for r in p["links"]:
            if not FIELDS <= set(r) <= (FIELDS|{"start"}) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",r["video_id"]):
                raise ValueError("Chỉ chấp nhận link YouTube và metadata")
            for k in FIELDS-{"metadata_check"}: short(r[k], 700)
            if r["performance_review"]!="pending" or r["rights"]!="external_link_only":
                raise ValueError("Không được tự nâng mức nghiệm thu hoặc quyền")
            date.fromisoformat(r["date"])
            check=r["metadata_check"]
            if set(check)!={"method","http_status","date"} or check["method"]!="YouTube oEmbed metadata only" or check["http_status"]!=200 or check["date"]!=data["checked_on"]:
                raise ValueError("Link chưa có kiểm metadata trực tiếp")
            channel=urlsplit(r["channel_url"])
            if channel.scheme!="https" or channel.netloc!="www.youtube.com" or not channel.path.startswith("/@") or channel.query or channel.fragment or any(c.isspace() for c in r["channel_url"]):
                raise ValueError("Địa chỉ kênh không hợp lệ")
            url="https://www.youtube.com/watch?v="+r["video_id"]
            if "start" in r:
                if type(r["start"]) is not int or not 0<=r["start"]<=86400:
                    raise ValueError("Mốc thời gian không hợp lệ")
                url+="&t="+str(r["start"])+"s"
            if r["watch_url"]!=url or url in urls:
                raise ValueError("Sai hoặc trùng địa chỉ video")
            urls.add(url)
    if seen!=set(expected):
        raise ValueError("Thiếu một hoặc nhiều bản Tổ")
    return data
def load(pieces):
    return validate(strict_load(DATA),pieces)
def link_card(r):
    url=esc(r["watch_url"],quote=True)
    return (f'<article class="video-ref"><h3>{esc(r["variant"])}</h3>'
            f'<p><strong>{esc(r["kind"])}</strong> · {esc(r["scope"])}</p>'
            f'<p>{esc(r["artist"])}</p>'
            f'<a class="button main video-watch" aria-label="Mở video trên YouTube: {esc(r["variant"], quote=True)} · {esc(r["channel"], quote=True)}" href="{url}" target="_blank" rel="noopener noreferrer">Mở video trên YouTube ↗</a>'
            f'<details class="video-provenance"><summary>Thông tin nguồn</summary><p>Kênh: {esc(r["channel"])} · đăng {esc(r["date"])}</p>'
            f'<p class="muted">Tiêu đề trên YouTube: {esc(r["title"])}</p></details></article>')
def piece_section(record):
    if not record: return ""
    return ('<section class="section" aria-labelledby="dien-xuong"><h2 id="dien-xuong">Video diễn xướng tham khảo</h2>'
            f'<p class="muted">{esc(NOTICE)}</p><div class="variants">{"".join(link_card(r) for r in record["links"])}</div>'
            f'<div class="actions"><a class="button main" href="../../dien-xuong/bai/{esc(record["slug"],quote=True)}/">Trang video riêng của bản này ↗</a><a class="button" href="../../dien-xuong/">Về danh mục video ↗</a></div></section>')

# Physical pages, not tabbed content hidden in one very long document.
VIDEO_DIRECTORY_CSS = """
.video-directory .container{max-width:1020px}
.video-directory main{padding:18px 24px 32px}
.video-directory .crumbs{display:flex;gap:8px 14px;flex-wrap:wrap;margin:0 0 14px;font-size:14px}
.video-directory .crumbs a{font-weight:650}
.video-directory .detail-hero{padding:30px 32px;margin:0 0 18px;border-radius:18px}
.video-directory .detail-hero h1{font-size:clamp(32px,5vw,49px);margin:10px 0 12px}
.video-directory .detail-hero .lead{margin:4px 0;font-size:14px}
.video-directory h2{font-size:clamp(23px,3vw,32px);margin:0 0 12px}
.video-directory .notice{display:block;margin:14px 0 18px;padding:12px 15px}
.video-directory .group-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0 22px}
.video-directory .group-card{display:flex;flex-direction:column;min-width:0;border:1px solid var(--line);background:var(--surface);border-radius:15px;padding:16px 19px;overflow-wrap:anywhere}
.group-card .badge{color:#63502f;font-size:12px;font-weight:700}
.group-card .group-open{display:flex;justify-content:space-between;gap:12px;align-items:center;color:var(--forest);text-decoration:none;font:600 24px/1.3 Georgia,serif;padding:6px 0 10px;min-height:44px}
.group-card .group-open:hover{text-decoration:underline}
.group-card .group-open span{color:var(--gold);font-size:21px}
.group-card details{padding-top:10px;border-top:1px solid var(--line);margin-top:auto;font-size:14px}
.group-card summary{cursor:pointer;color:#286954;font-weight:650;min-height:36px;display:flex;align-items:center;gap:6px}
.group-card summary:before{content:"+";font-size:19px}
.group-card details[open] summary:before{content:"−"}
.video-directory .group-card ul{list-style:none;padding:0;margin:8px 0}
.group-card li a{display:block;padding:8px 0;border-bottom:1px solid var(--line)}
.video-directory .song-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:12px 0 24px}
.song-card{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink);border:1px solid var(--line);background:var(--surface);border-radius:14px;padding:15px 16px;min-width:0}
.song-card:hover{border-color:var(--gold);background:#f0f4ed}
.song-num{font:italic 23px Georgia,serif;color:#84623e;min-width:29px}
.song-label{flex:1;min-width:0;overflow-wrap:anywhere}.song-label strong{display:block;font-size:16px;line-height:1.35}.song-label small{font-size:13px;color:var(--dim)}
.song-arrow{color:#987040}
.video-directory .page-controls{display:flex;gap:9px;flex-wrap:wrap;margin:16px 0}.video-directory .page-controls .button{align-items:center;justify-content:center;min-height:44px;padding:8px 12px}
.video-directory .small-note{font-size:13px;color:var(--dim);margin:18px 0;line-height:1.65}
.video-directory .video-ref h3{font-size:19px}
.video-directory .video-ref details{margin:10px 0;font-size:13px;color:var(--dim)}
.video-directory .video-ref summary{cursor:pointer;font-weight:650}
.video-directory .simple-footer{margin:26px 0 12px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--dim)}
@media(max-width:580px){.video-directory main{padding:13px 14px 32px}.video-directory .detail-hero{padding:23px 19px}.video-directory .group-grid{gap:9px}.video-directory .group-card{padding:12px}.group-card .group-open{font-size:19px}.group-card summary{font-size:12px}.video-directory .song-grid{grid-template-columns:1fr}.song-card{padding:12px}.video-directory .notice{font-size:12px}.video-directory .crumbs{font-size:13px}.video-directory .detail-hero h1{font-size:35px}}
"""
def group_page_path(slug):
    return f"dien-xuong/nhom/{slug}/index.html"

def video_piece_path(slug):
    return f"dien-xuong/bai/{slug}/index.html"

def video_page_paths(pieces):
    return [PAGE]+[group_page_path(slug) for slug,*_ in FAMILIES]+[video_piece_path(p["slug"]) for p in pieces]

def _html(title, canonical, body, css):
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · HAI ĐẤT</title><meta name="description" content="Danh mục video tham khảo, phân theo nhóm và từng bản Tổ.">
<link rel="canonical" href="{esc(canonical,quote=True)}"><style>{css}{VIDEO_CSS}{VIDEO_DIRECTORY_CSS}</style></head>
<body class="video-directory"><main class="container">{body}</main></body></html>"""

def _notice():
    return f'<aside class="notice"><strong>Chưa nghiệm thu chuyên môn.</strong> {esc(NOTICE)}</aside>'

def _hero(title,sub,lead=""):
    return f'<header class="detail-hero"><span class="eyebrow">{esc(sub)}</span><h1>{esc(title)}</h1><p class="lead">{esc(lead)}</p></header>'

def _footer(prefix):
    return (f'<div class="simple-footer">HAI ĐẤT · <a href="{prefix}data/dien-xuong/20-ban-to.json">Dữ liệu JSON</a> · '
            '<a href="https://github.com/Form997/Vong-co/blob/main/docs/video-20-ban-to.md">Sổ nguồn GitHub</a></div>')

def _song_link(p, record, prefix):
    return (f'<a class="song-card" id="video-{p["id"]:02d}" href="{prefix}bai/{esc(p["slug"],quote=True)}/">'
            f'<span class="song-num">{p["id"]:02d}</span><span class="song-label"><strong>{esc(p["title"])}</strong>'
            f'<small>{len(record["links"])} link video tham khảo</small></span><span class="song-arrow" aria-hidden="true">›</span></a>')

def render_index(data,pieces,css):
    validate(data,pieces)
    lookup={p["piece_id"]:p for p in data["pieces"]};by_id={p["id"]:p for p in pieces}
    cards=[]
    for i,(slug,label,_,ids,_) in enumerate(FAMILIES,1):
        fast="".join(f'<li id="video-{pid:02d}"><a href="bai/{esc(by_id[pid]["slug"],quote=True)}/">{pid:02d}. {esc(by_id[pid]["title"])}</a></li>' for pid in ids)
        cards.append(f'<div class="group-card" id="nhom-video-{i}"><span class="badge">{len(ids)} bản Tổ</span>'
                     f'<a class="group-open" href="nhom/{esc(slug,quote=True)}/">{esc(label)} <span aria-hidden="true">›</span></a>'
                     f'<details><summary>Mở nhanh từng bản</summary><ul>{fast}</ul></details></div>')
    total=sum(len(p["links"]) for p in data["pieces"])
    unique=len({r["video_id"] for p in data["pieces"] for r in p["links"]})
    body=('<nav class="crumbs" aria-label="Điều hướng"><a href="../web/v3/">← Thư viện</a><a href="../bai-ban/">72 bài bản</a><a href="../ly/">Bài lý</a></nav>'
          +_hero("Video 20 bản Tổ","HAI ĐẤT · THƯ VIỆN VIDEO",f"20 bản · {total} dẫn mục · {unique} video khác nhau. Chọn nhóm để xem riêng từng bản.")
          +'<h2>Chọn nhóm bài bản</h2><div class="group-grid">'+''.join(cards)+'</div>'
          +'<p class="small-note"><strong>Tư liệu tham khảo.</strong> Có bản trọn, trích đoạn và liên khúc theo nguồn. Chưa nghiệm thu diễn xướng; chỉ dẫn liên kết ngoài.</p>'
          +_footer("../"))
    return _html("Video 20 bản Tổ","https://form997.github.io/Vong-co/dien-xuong/",body,css)

def render_group(data,pieces,group_slug,css):
    lookup={p["piece_id"]:p for p in data["pieces"]};by_id={p["id"]:p for p in pieces}
    slug,label,_,ids,_=next(g for g in FAMILIES if g[0]==group_slug)
    cards="".join(_song_link(by_id[pid],lookup[pid],"../../") for pid in ids)
    tabs="".join(f'<a class="button{" main" if s==slug else ""}" href="../{esc(s,quote=True)}/"{" aria-current=page" if s==slug else ""}>{esc(l)}</a>' for s,l,*_ in FAMILIES)
    body=('<nav class="crumbs" aria-label="Điều hướng"><a href="../../">← Video 20 bản Tổ</a><a href="../../../web/v3/">Thư viện</a></nav>'
          +_hero(label,"VIDEO THAM KHẢO",f"{len(ids)} bản riêng. Chọn tên bài để mở video và thông tin nguồn.")
          +'<nav class="page-controls" aria-label="Nhóm bài bản">'+tabs+'</nav><div class="song-grid">'+cards+'</div>'
          +'<p class="small-note">Chọn từng bản để xem dị bản, nghệ nhân, link YouTube và phạm vi tư liệu.</p>'+_footer("../../../"))
    return _html("Video · "+label,f"https://form997.github.io/Vong-co/dien-xuong/nhom/{slug}/",body,css)

def render_piece(data,pieces,slug,css):
    lookup={p["piece_id"]:p for p in data["pieces"]};by_id={p["id"]:p for p in pieces}
    p=next(p for p in pieces if p["slug"]==slug);record=lookup[p["id"]]
    g=next(g for g in FAMILIES if p["id"] in g[3]);group_slug,label,_,ids,_=g
    idx=ids.index(p["id"]); prev_next=[]
    if idx: prev_next.append(f'<a class="button" href="../{esc(by_id[ids[idx-1]]["slug"],quote=True)}/">← {esc(by_id[ids[idx-1]]["title"])}</a>')
    if idx+1<len(ids): prev_next.append(f'<a class="button" href="../{esc(by_id[ids[idx+1]]["slug"],quote=True)}/">{esc(by_id[ids[idx+1]]["title"])} →</a>')
    prev_next.append(f'<a class="button" href="../../nhom/{group_slug}/">Về nhóm {esc(label)}</a>')
    body=(f'<nav class="crumbs" aria-label="Điều hướng"><a href="../../">← Video 20 bản Tổ</a><a href="../../nhom/{group_slug}/">{esc(label)}</a></nav>'
          +_hero(p["title"],f"{label.upper()} · BẢN TỔ {p['id']:02d}",f"{len(record['links'])} liên kết video tham khảo. Rà metadata {data['checked_on']}.")
          +'<div class="variants">'+"".join(link_card(r) for r in record["links"])+'</div>'
          +f'<div class="page-controls"><a class="button main" href="../../../bai/{esc(slug,quote=True)}/">Hồ sơ nghiên cứu bản Tổ ↗</a></div>'
          +_notice()+'<nav class="page-controls" aria-label="Chuyển bản">'+"".join(prev_next)+'</nav>'+_footer("../../../"))
    return _html("Video · "+p["title"],f"https://form997.github.io/Vong-co/dien-xuong/bai/{slug}/",body,css)
