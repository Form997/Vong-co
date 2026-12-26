"""Build source locators from reviewed V2 registers. Never expand counts into rows."""
import hashlib
import re

from v3_validate import ROOT, strict_load

INDEX_PATH = "data/v3_7/phrase_index.json"
MANIFEST = ROOT / "data/v3_7/registers.json"


def read_rows(text, count):
    rows = []
    for line, raw in enumerate(text.splitlines(), 1):
        if not re.match(r"^\| *\d+ *\|", raw):
            continue
        cells = [c.strip().replace("**", "") for c in raw.strip().strip("|").split("|")]
        if int(cells[0]) != len(rows) + 1 or not all(cells):
            raise ValueError(f"Sổ V2 sai thứ tự hoặc thiếu ô ở dòng {line}")
        rows.append((line, cells))
    if len(rows) != count:
        raise ValueError(f"Sổ V2 có {len(rows)} hàng, cần {count}")
    return rows


def locator(piece, variant, line, cells):
    number = int(cells[0])
    label = cells[1]
    note = cells[-2]
    source_number = cells[2] if piece in (15, 16) else cells[0]
    music = lyric = None
    if piece == 7:
        music_ref = f"S1 · nhãn {source_number}"
        lyric_ref = "S4 có hệ nhãn riêng, chưa xác minh ghép từng câu với S1."
    else:
        if variant == "TST-52-4":
            pages = cells[2:4]
        else:
            pages = cells[{15: 4, 16: 3, 19: 3}.get(piece, 2)].split(" / ")
        music, lyric = map(int, pages)
        if music % 2 or lyric != music + 1:
            raise ValueError(f"Cặp trang không hợp lệ ở dòng {line}")
        music_ref = f"S1 · {label} · nhãn {source_number}"
        lyric_ref = f"Đối chiếu trang lời theo dòng {line} của sổ V2"
    if piece == 19:
        label = cells[1].split(" / ")[0]
        music_ref = f"S1 · nhãn {source_number}"
        note = f"Lớp S1 / S2 = {cells[1]}. Khúc nhạc / lời S1 = {cells[2]}. {note}"
        if music == 328:
            note += " Trang 328 chỉ được kiểm qua văn bản trích xuất."
    return dict(number=number, section=label, source_line=line,
                source_number=source_number, source_music_locator=music_ref,
                source_lyric_locator=lyric_ref, printed_music_page=music,
                printed_lyric_page=lyric, ending_token=None, pair_index=None,
                source_note=note)


def load_system(piece, variant, entry):
    code = variant["variant_id"]
    path = ROOT / entry["path"]
    if (path.parent != ROOT / "ban-to" / piece["slug"] or
            not re.fullmatch(r"v2-(kiem|ra-soat)-[a-z0-9-]+\.md", path.name)
            or variant["evidence_status"] != "source_indexed"):
        raise ValueError(f"Hệ ngoài phạm vi kiểm nguồn {code}")
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError(f"Sổ {code} đã đổi, cần kiểm lại trước khi xuất bản")
    text = raw.decode("utf-8")
    if variant["reference_url"] not in text:
        raise ValueError(f"Sai URL nguồn {code}")
    rows = read_rows(text, variant["phrase_count"])
    phrases = [locator(piece["id"], code, line, cells) for line, cells in rows]
    sections = []
    for row in phrases:
        if not sections or sections[-1]["label"] != row["section"]:
            sections.append(dict(label=row["section"], start=row["number"]))
        sections[-1]["end"] = row["number"]
    return dict(piece_id=piece["id"], slug=piece["slug"], title=piece["title"],
                variant_id=code, phrase_count=len(rows), beats_per_phrase=variant["beats_per_phrase"],
                source_register=entry["path"], source_url=variant["reference_url"],
                source_description=variant["qualification"], sections=sections, phrases=phrases)


def compile_index(catalog, legacy):
    pieces = {p["id"]: p for p in catalog["items"]}
    items = list(legacy["items"])
    for code, entry in strict_load(MANIFEST).items():
        piece = pieces[entry["piece_id"]]
        variants = {v["variant_id"]: v for v in piece["variants"]}
        items.append(load_system(piece, variants[code], entry))
    if (len({i["variant_id"] for i in items}) != 21 or
            {i["piece_id"] for i in items} != set(range(1, 21)) - {18} or
            sum(len(i["phrases"]) for i in items) != 1005):
        raise ValueError("Chỉ mục V3.7 không đủ 19 bài, 21 hệ, 1.005 vị trí")
    return dict(schema_version="3.7.0-alpha.1", started_on="2026-12-26",
                research_scope="source_label_index_only", performance_status="pending",
                rights_status="unverified", reader_notice=catalog["verification_notice"],
                items=sorted(items, key=lambda i: i["piece_id"]))
