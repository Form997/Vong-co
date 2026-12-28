"""Link-only reference register. Never fetch, embed, or reproduce recordings."""
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit
import re
from v3_validate import strict_load
DATA = Path(__file__).resolve().parents[1] / "data/dien-xuong/20-ban-to.json"
PAGE = "dien-xuong/index.html"
VIDEO_CSS = ".video-ref{border-radius:14px;background:#f6f8f2;border:1px solid #e0e7dd;padding:20px;overflow-wrap:anywhere;min-width:0}.video-ref h3{font-size:19px;line-height:1.4;margin:0 0 10px}.video-ref p{font-size:14px;color:#526659;margin:9px 0}.video-ref a.video-watch{display:inline-flex;min-height:44px;align-items:center;margin-top:8px}@media(max-width:600px){.video-ref{padding:15px}}"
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
            f'<p>{esc(r["artist"])}</p><p>Kênh: {esc(r["channel"])} · đăng {esc(r["date"])}</p>'
            f'<p class="muted">Tiêu đề trên YouTube: {esc(r["title"])}</p>'
            f'<a class="button main video-watch" href="{url}" target="_blank" rel="noopener noreferrer">Mở video trên YouTube ↗</a></article>')
def piece_section(record):
    if not record: return ""
    return ('<section class="section" aria-labelledby="dien-xuong"><h2 id="dien-xuong">Video diễn xướng tham khảo</h2>'
            f'<p class="muted">{esc(NOTICE)}</p><div class="variants">{"".join(link_card(r) for r in record["links"])}</div>'
            '<div class="actions"><a class="button" href="../../dien-xuong/">Xem video của cả 20 bản Tổ ↗</a></div></section>')
def render_index(data,pieces,css):
    validate(data,pieces)
    lookup={p["piece_id"]:p for p in data["pieces"]}
    groups={}
    for p in pieces:
        groups.setdefault(p["family_label"],[]).append(p)
    group_sections=[]
    for i,(group,items) in enumerate(groups.items(),1):
        cards=[]
        for p in items:
            r=lookup[p["id"]]
            cards.append(f'<section class="section" id="video-{p["id"]:02d}"><h2>{p["id"]:02d}. {esc(p["title"])}</h2>'
                         f'<p><a href="../bai/{esc(p["slug"])}/#dien-xuong">Hồ sơ bản Tổ ↗</a></p><div class="variants">'
                         +"".join(link_card(l) for l in r["links"])+"</div></section>")
        group_sections.append(f'<section id="nhom-video-{i}" aria-label="{esc(group,quote=True)}"><h2>{esc(group)}</h2>{"".join(cards)}</section>')
    group_links=" ".join(f'<a href="#nhom-video-{i}">{esc(g)}</a>' for i,g in enumerate(groups,1))
    total=sum(len(p["links"]) for p in data["pieces"])
    unique=len({r["video_id"] for p in data["pieces"] for r in p["links"]})
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video tham khảo 20 bản Tổ · HAI ĐẤT</title><meta name="description" content="Liên kết video biểu diễn tham khảo 20 bản Tổ, ghi dị bản, nghệ nhân, trích đoạn và nguồn.">
<link rel="canonical" href="https://form997.github.io/Vong-co/dien-xuong/"><style>{css}{VIDEO_CSS}
.video-index .detail-hero{{padding:35px 6%}}.video-index .detail-hero h1{{font-size:clamp(33px,5vw,58px)}}.video-index section[id^=nhom-video]>.section{{margin:14px 0;padding:20px}}.video-ref .video-watch{{display:inline-flex;min-height:44px;align-items:center}}.video-index section section h2{{font-size:clamp(22px,3vw,29px)}}.video-index .video-ref h3{{font-size:19px}}
</style></head><body class="video-index"><main class="container">
<nav aria-label="Điều hướng" class="actions"><a href="../web/v3/">← Thư viện</a> · <a href="../bai-ban/">72 bài bản</a> · <a href="../ly/">Bài lý</a></nav>
<header class="detail-hero"><span class="eyebrow">HAI ĐẤT · LIÊN KẾT NGHIÊN CỨU</span><h1>Video diễn xướng<br>20 bản Tổ</h1><p class="lead">Tra theo từng bài, nhận diện bản trọn, trích đoạn, dị bản và nghệ nhân theo nguồn đăng.</p>
<div class="quick-links">{group_links}</div><p class="lead">20/20 bản có liên kết · {total} dẫn mục · {unique} địa chỉ video khác nhau · kiểm metadata {esc(data["checked_on"])}.</p></header>
<aside class="notice"><strong>Chưa nghiệm thu chuyên môn.</strong> {esc(NOTICE)}</aside>
{"".join(group_sections)}
<footer class="section"><p>Chỉ dẫn link ngoài, không nhúng hoặc sao chép bản thu. <a href="../data/dien-xuong/20-ban-to.json">Dữ liệu nguồn JSON</a> · <a href="https://github.com/Form997/Vong-co/blob/main/docs/video-20-ban-to.md">Sổ đối chiếu GitHub</a></p></footer></main></body></html>"""
