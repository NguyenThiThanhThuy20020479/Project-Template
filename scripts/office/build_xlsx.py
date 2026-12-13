#!/usr/bin/env python3
"""Xuất 9 tài liệu Excel từ nguồn văn bản trong Git.

  python3 scripts/office/build_xlsx.py basic-design      [--version 1.0] [--outdir DIR | --out FILE]
  python3 scripts/office/build_xlsx.py detail-design
  python3 scripts/office/build_xlsx.py unit-test-case
  python3 scripts/office/build_xlsx.py unit-test-report  (--junit a.xml [b.xml ...] | --results file.yml) [--tester X]
  python3 scripts/office/build_xlsx.py api               # định nghĩa API từ api/openapi.yml
  python3 scripts/office/build_xlsx.py screen-flow       # sơ đồ màn hình (vẽ tự động)
  python3 scripts/office/build_xlsx.py erd               # sơ đồ vẽ bằng skill erd (không cần Graphviz)
  python3 scripts/office/build_xlsx.py common-message
  python3 scripts/office/build_xlsx.py env-config         [--env-example]   # --env-example: ghi lại .env.example
  python3 scripts/office/build_xlsx.py all ...            # tất cả (report chỉ khi có --junit/--results)
  python3 scripts/office/build_xlsx.py <doc> --check      # chỉ kiểm tra tham chiếu, không ghi file
  thêm --strict để coi cảnh báo là lỗi (exit 1)

Nguồn:
  docs/specs/_meta.yml               thông tin trang bìa
  docs/specs/basic-design.yml        màn hình, item, sự kiện, chuyển màn hình
  docs/specs/messages.yml            message dùng chung (màn hình và API chỉ ghi mã)
  docs/specs/config.yml              thông số cấu hình / biến môi trường theo từng môi trường
  docs/specs/db.yml                  bảng, cột, khoá ngoại → file Thiết kế CSDL (ERD)
  docs/specs/detail-design/*.yml     mỗi module một file
  docs/specs/unit-test/*.yml         test case, mỗi module một file (bỏ qua *.example.yml, results*.yml)
  docs/requirements/REQ-*.md         danh sách chức năng (tự động)
  docs/bugs/BUG-*.md                 thông tin lỗi trong báo cáo (tự động)
  api/openapi.yml                    định nghĩa API (OpenAPI 3 + x-id, x-req, x-errors)
Cần: pip install openpyxl pyyaml (pillow nếu muốn chèn ảnh chụp màn hình).
"""
import argparse, datetime as dt, glob, html, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import yaml
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError as e:
    sys.exit(f"Thiếu thư viện ({e.name}). Cài: pip install openpyxl pyyaml pillow")

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "docs" / "specs"
sys.path.insert(0, str(ROOT / "scripts"))
import ids  # quy ước mã định danh: docs/id-scheme.yml
IDS = ids.load()
DOCS = {
    "basic-design": ("THIẾT KẾ CƠ BẢN", "BasicDesign"),
    "detail-design": ("THIẾT KẾ CHI TIẾT", "DetailDesign"),
    "unit-test-case": ("UNIT TEST CASE", "UnitTestCase"),
    "unit-test-report": ("BÁO CÁO KẾT QUẢ UNIT TEST", "UnitTestReport"),
    "api": ("ĐỊNH NGHĨA API", "APIDefinition"),
    "screen-flow": ("SƠ ĐỒ MÀN HÌNH", "ScreenFlow"),
    "erd": ("THIẾT KẾ CƠ SỞ DỮ LIỆU (ERD)", "ERD"),
    "common-message": ("DANH SÁCH MESSAGE DÙNG CHUNG", "CommonMessage"),
    "env-config": ("THÔNG SỐ CẤU HÌNH MÔI TRƯỜNG", "EnvConfig"),
}
WARN = []

# ---------------------------------------------------------------- đọc nguồn

def warn(msg): WARN.append(msg)
def s(v):
    if v is None: return ""
    if isinstance(v, (list, tuple)): return ", ".join(s(x) for x in v)
    if isinstance(v, bool): return "Có" if v else ""
    if isinstance(v, (dt.date, dt.datetime)): return v.strftime("%d/%m/%Y")
    return str(v).rstrip("\n")
def lst(v): return v if isinstance(v, list) else ([v] if v not in (None, "") else [])
def yload(p):
    try:
        with open(p, encoding="utf-8") as f: return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        where = f" dòng {mark.line + 1}, cột {mark.column + 1}" if mark else ""
        sys.exit(f"Lỗi YAML trong {p}{where}: {getattr(e, 'problem', e)}\n"
                 "Gợi ý: giá trị chứa ': ' hoặc bắt đầu bằng {{ [ thì đặt trong ngoặc kép.")

def front_matter(path):
    m = re.match(r"^---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    if not m: return {}
    try: return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError: return {}

def load_ids(folder, kind):
    """{mã: front matter} của các file .md trong folder có tên bắt đầu bằng mã loại `kind`."""
    out = {}
    for f in sorted((ROOT / folder).glob("*.md")):
        if fid := IDS.id_from_filename(kind, f.name):
            meta = front_matter(f); meta["_file"] = f.relative_to(ROOT).as_posix(); out[meta.get("id") or fid] = meta
    return out

def load_openapi():
    p = ROOT / "api" / "openapi.yml"
    if not p.exists(): return []
    rows = []
    for path, ops in (yload(p).get("paths") or {}).items():
        for method, op in (ops or {}).items():
            if not isinstance(op, dict): continue
            rows.append({"id": op.get("x-id"), "method": method.upper(), "path": path, "summary": op.get("summary", ""),
                         "req": lst(op.get("x-req")), "codes": ", ".join(str(c) for c in (op.get("responses") or {}))})
    return rows

def screen_ids():
    return set(IDS.files("SCR"))

def check_id_formats():
    """Mọi mã được định nghĩa trong nguồn phải đúng quy ước docs/id-scheme.yml."""
    for p in IDS.problems(): warn(p)
    def chk(kind, value, where):
        if value and not IDS.valid(kind, s(value)):
            warn(f"mã {s(value)} ({where}) sai quy ước {kind}: dạng {IDS.label(kind)}, pattern {IDS.kinds[kind]['pattern']}")
    for folder, kind in (("docs/requirements", "REQ"), ("docs/bugs", "BUG"), ("docs/adr", "ADR")):
        for f in sorted((ROOT / folder).glob("*.md")):
            if f.name.startswith("_") or f.name.lower() == "readme.md": continue
            if not IDS.id_from_filename(kind, f.name): warn(f"{folder}/{f.name}: tên file không bắt đầu bằng mã {IDS.label(kind)}")
            elif (i := front_matter(f).get("id")): chk(kind, i, f"{folder}/{f.name}")
    if (SPECS / "basic-design.yml").exists():
        for x in yload(SPECS / "basic-design.yml").get("screens") or []: chk("SCR", x.get("id"), "basic-design.yml")
    for r in load_openapi(): chk("API", r["id"], f"x-id của {r['method']} {r['path']}")
    for m in load_modules():
        chk("MOD", (m.get("module") or {}).get("id"), m["_file"])
        for f in m.get("functions") or []: chk("FN", f.get("id"), m["_file"])
    for f in sorted((SPECS / "unit-test").glob("*.yml")) if (SPECS / "unit-test").exists() else []:
        if f.name.endswith(".example.yml") or f.name.startswith("results"): continue
        for c in yload(f).get("cases") or []: chk("UT", c.get("id"), f.relative_to(ROOT).as_posix())
    for m in load_messages(): chk("MSG", m.get("id"), "messages.yml")
    if (SPECS / "config.yml").exists():
        for g in yload(SPECS / "config.yml").get("groups") or []:
            for p in g.get("params") or []: chk("ENV", p.get("key"), "config.yml")

def load_db():
    p = SPECS / "db.yml"
    return yload(p) if p.exists() else {}

def load_messages():
    p = SPECS / "messages.yml"
    return (yload(p).get("messages") or []) if p.exists() else []

def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception: return ""

# ---------------------------------------------------------------- định dạng

THIN = Side(style="thin", color="808080")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
SUB_FILL = PatternFill("solid", fgColor="DDEBF7")
LABEL_FILL = PatternFill("solid", fgColor="F2F2F2")
RESULT_FILL = {"pass": "C6EFCE", "fail": "FFC7CE", "skip": "FFEB9C", "not-run": "D9D9D9"}
FONT = "Arial"
WRAP = Alignment(wrap_text=True, vertical="top")

def new_sheet(wb, title):
    ws = wb.create_sheet(title[:31])
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws

def title(ws, text, row=1, width=8):
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name=FONT, size=14, bold=True, color="1F4E78")
    return row + 2

def section(ws, row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name=FONT, size=11, bold=True, color="1F4E78")
    return row + 1

def _lines(text, width):
    """Ước lượng số dòng hiển thị của một ô có wrap."""
    cpl = max(4, int(width * 1.0))
    return sum(max(1, -(-len(line) // cpl)) for line in s(text).split("\n")) if s(text) else 1

def _height(ws, row, n):
    ws.row_dimensions[row].height = max(ws.row_dimensions[row].height or 0, 15, 13.5 * n)

def table(ws, row, headers, rows, fills=None):
    """headers: [(tên, độ rộng)] hoặc [(tên, độ rộng, số cột gộp)]; rows: list các list giá trị.
    Cột gộp dùng chung lưới cột của sheet, nên hai bảng khác nhau trên cùng sheet vẫn thẳng hàng.
    fills: [(chỉ số cột trong headers, màu)] cho từng dòng. Trả về dòng kế tiếp."""
    spans, col = [], 1
    for h in headers:
        name, w, span = (h + (1,))[:3]
        spans.append((col, span, w)); col += span
    for (c0, span, w), h in zip(spans, headers):
        c = ws.cell(row=row, column=c0, value=h[0])
        c.font = Font(name=FONT, bold=True, color="FFFFFF"); c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BORDER
        for k in range(1, span): ws.cell(row=row, column=c0 + k).border = BORDER; ws.cell(row=row, column=c0 + k).fill = HEAD_FILL
        if span > 1: ws.merge_cells(start_row=row, start_column=c0, end_row=row, end_column=c0 + span - 1)
        letter = get_column_letter(c0)
        if span == 1 and (ws.column_dimensions[letter].width or 0) < w: ws.column_dimensions[letter].width = w
    for i, r in enumerate(rows, 1):
        n = 1
        for (c0, span, w), v in zip(spans, r):
            is_num = isinstance(v, (int, float)) and not isinstance(v, bool)
            c = ws.cell(row=row + i, column=c0, value=v if is_num else s(v))
            c.font = Font(name=FONT, size=10); c.border = BORDER
            c.alignment = Alignment(horizontal="center", vertical="top") if is_num else WRAP
            for k in range(1, span): ws.cell(row=row + i, column=c0 + k).border = BORDER
            if span > 1: ws.merge_cells(start_row=row + i, start_column=c0, end_row=row + i, end_column=c0 + span - 1)
            real_w = sum((ws.column_dimensions[get_column_letter(c0 + k)].width or 8.43) for k in range(span))
            n = max(n, _lines(v, real_w))
        _height(ws, row + i, n)
        if fills and fills[i - 1]:
            idx, color = fills[i - 1]
            ws.cell(row=row + i, column=spans[idx - 1][0]).fill = PatternFill("solid", fgColor=color)
    if not rows:
        c = ws.cell(row=row + 1, column=1, value="(không có)"); c.font = Font(name=FONT, size=10, italic=True)
        return row + 3
    return row + len(rows) + 2

def kv(ws, row, pairs, label_w=22, last_col=8):
    """Khối nhãn – giá trị: nhãn ở cột A, giá trị gộp từ cột B tới last_col."""
    ws.column_dimensions["A"].width = max(ws.column_dimensions["A"].width or 0, label_w)
    for k, v in pairs:
        a = ws.cell(row=row, column=1, value=k); a.font = Font(name=FONT, bold=True, size=10)
        a.fill = LABEL_FILL; a.border = BORDER; a.alignment = WRAP
        b = ws.cell(row=row, column=2, value=s(v)); b.font = Font(name=FONT, size=10); b.border = BORDER; b.alignment = WRAP
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=last_col)
        for col in range(3, last_col + 1): ws.cell(row=row, column=col).border = BORDER
        width = sum((ws.column_dimensions[get_column_letter(c)].width or 8.43) for c in range(2, last_col + 1))
        _height(ws, row, _lines(v, width))
        row += 1
    return row + 1

def cover(wb, meta, doc_title, version, date):
    ws = wb.active; ws.title = "Bìa"; ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
    ws.column_dimensions["A"].width = 4; ws.column_dimensions["B"].width = 24; ws.column_dimensions["C"].width = 50
    c = ws.cell(row=4, column=2, value=s(meta.get("project")))
    c.font = Font(name=FONT, size=16, bold=True); ws.merge_cells("B4:F4")
    c = ws.cell(row=6, column=2, value=doc_title)
    c.font = Font(name=FONT, size=22, bold=True, color="1F4E78"); ws.merge_cells("B6:F6")
    r = 9
    for k, v in [("Mã dự án", meta.get("project_code")), ("Khách hàng", meta.get("customer")),
                 ("Phiên bản", version), ("Ngày", date), ("Đơn vị lập", meta.get("company"))]:
        a = ws.cell(row=r, column=2, value=k); a.font = Font(name=FONT, bold=True); a.fill = LABEL_FILL; a.border = BORDER
        b = ws.cell(row=r, column=3, value=s(v)); b.font = Font(name=FONT); b.border = BORDER
        r += 1
    r += 1
    for j, h in enumerate(["Người lập", "Người kiểm tra", "Người phê duyệt"]):
        col = 2 + j
        ws.column_dimensions[get_column_letter(col)].width = max(ws.column_dimensions[get_column_letter(col)].width or 0, 24)
        h_c = ws.cell(row=r, column=col, value=h); h_c.font = Font(name=FONT, bold=True, color="FFFFFF"); h_c.fill = HEAD_FILL
        h_c.alignment = Alignment(horizontal="center"); h_c.border = BORDER
        n = ws.cell(row=r + 1, column=col, value=s(meta.get(["author", "reviewer", "approver"][j])))
        n.border = BORDER; n.alignment = Alignment(horizontal="center"); n.font = Font(name=FONT)
        sig = ws.cell(row=r + 2, column=col); sig.border = BORDER
        ws.row_dimensions[r + 2].height = 50
    return ws

def history_sheet(wb, entries, extra_col=None):
    ws = new_sheet(wb, "Lịch sử sửa đổi")
    row = title(ws, "LỊCH SỬ SỬA ĐỔI")
    headers = [("Phiên bản", 11), ("Ngày", 13)] + ([(extra_col, 14)] if extra_col else []) + [("Người sửa", 18), ("Nội dung", 70)]
    rows = []
    for h in entries:
        rows.append([h.get("version"), h.get("date")] + ([h.get("_extra")] if extra_col else []) + [h.get("author"), h.get("content")])
    table(ws, row, headers, rows)

def link(ws, row, col, sheet):
    c = ws.cell(row=row, column=col); c.hyperlink = f"#'{sheet[:31]}'!A1"; c.font = Font(name=FONT, size=10, color="0563C1", underline="single")

def latest_version(entries, default="1.0"):
    return s(entries[-1].get("version")) if entries else default

# ---------------------------------------------------------------- Thiết kế cơ bản

def build_basic(wb, meta, version, date):
    src = yload(SPECS / "basic-design.yml")
    reqs, apis = load_ids("docs/requirements", "REQ"), load_openapi()
    screens = src.get("screens") or []
    sids = {x.get("id") for x in screens} | screen_ids()
    msgs = {m.get("id"): m for m in load_messages()}
    msg_ids = set(msgs)
    api_keys = {f"{a['method']} {a['path']}" for a in apis}

    cover(wb, meta, DOCS["basic-design"][0], version, date)
    history_sheet(wb, src.get("history") or [])

    ws = new_sheet(wb, "Danh sách chức năng"); row = title(ws, "DANH SÁCH CHỨC NĂNG (lấy từ docs/requirements)")
    table(ws, row, [("Mã", 10), ("Tên chức năng", 40), ("Trạng thái", 13), ("Ưu tiên", 10), ("Màn hình", 14), ("API", 26), ("ADR", 12)],
          [[k, v.get("title"), v.get("status"), v.get("priority"), lst(v.get("screens")), lst(v.get("apis")), lst(v.get("adrs"))]
           for k, v in reqs.items()])

    ws = new_sheet(wb, "Danh sách màn hình"); row = title(ws, "DANH SÁCH MÀN HÌNH")
    table(ws, row, [("No", 5), ("Mã", 10), ("Tên màn hình", 30), ("Đối tượng", 22), ("Mô tả", 50), ("Chức năng (REQ)", 18)],
          [[i, x.get("id"), x.get("name"), x.get("role"), x.get("description"), lst(x.get("req"))] for i, x in enumerate(screens, 1)])
    for i, x in enumerate(screens, 1): link(ws, row + i, 2, x.get("id", ""))

    tr = src.get("transitions") or []   # sơ đồ và bảng chuyển màn hình: file Sơ đồ màn hình (screen-flow)
    for t in tr:
        for k in ("from", "to"):
            if t.get(k) and t[k] not in sids: warn(f"basic-design: chuyển màn hình tham chiếu {t[k]} chưa có trong screens/design")

    for x in screens:
        sid = x.get("id", "?")
        for r in lst(x.get("req")):
            if r not in reqs: warn(f"basic-design: {sid} tham chiếu {r} không có file REQ")
        ws = new_sheet(wb, sid); row = title(ws, f"{sid} — {s(x.get('name'))}")
        for col, w in zip("ABCDEFGHIJ", (22, 22, 12, 12, 10, 24, 12, 28, 28, 12)): ws.column_dimensions[col].width = w
        row = kv(ws, row, [("Mã màn hình", sid), ("Tên màn hình", x.get("name")), ("Đối tượng", x.get("role")),
                           ("Mô tả", x.get("description")), ("Chức năng (REQ)", lst(x.get("req")))], last_col=9)
        shot = next(iter(sorted((ROOT / "design" / "screenshots").glob(f"{sid}*.png"))), None)
        if shot:
            try:
                from openpyxl.drawing.image import Image
                img = Image(str(shot)); ratio = 640 / img.width if img.width > 640 else 1
                img.width, img.height = int(img.width * ratio), int(img.height * ratio)
                row = section(ws, row, "Bố cục màn hình"); ws.add_image(img, f"A{row}"); row += int(img.height / 20) + 2
            except Exception as e:
                warn(f"basic-design: không chèn được ảnh {shot.name} ({e})")
        row = section(ws, row, "Định nghĩa item")
        row = table(ws, row, [("No", 5), ("Tên item", 22), ("Loại", 12), ("I/O", 12), ("Bắt buộc", 10), ("Định dạng / độ dài", 24),
                              ("Mặc định", 12), ("Kiểm tra", 28), ("Ghi chú", 28)],
                    [[i, it.get("name"), it.get("type"), it.get("io"), it.get("required"), it.get("format"), it.get("default"),
                      it.get("validation"), it.get("note")] for i, it in enumerate(x.get("items") or [], 1)])
        row = section(ws, row, "Xử lý sự kiện")
        evs = x.get("events") or []
        table(ws, row, [("No", 5), ("Item", 22), ("Sự kiện", 12), ("Xử lý", 0, 4), ("API", 28), ("Message", 28), ("REQ", 12)],
              [[i, e.get("item"), e.get("event"), e.get("process"), e.get("api"), lst(e.get("messages")), lst(e.get("req"))]
               for i, e in enumerate(evs, 1)])
        for e in evs:
            if e.get("api") and e["api"] not in api_keys: warn(f"basic-design: {sid} gọi {e['api']} chưa có trong api/openapi.yml")
            for m in lst(e.get("messages")):
                if m not in msg_ids: warn(f"basic-design: {sid} dùng {m} chưa có trong messages.yml")

    used = {}
    for x in screens:
        for e in x.get("events") or []:
            for m in lst(e.get("messages")): used.setdefault(m, []).append(x.get("id"))
    ws = new_sheet(wb, "Danh sách message"); row = title(ws, "MESSAGE DÙNG TRONG MÀN HÌNH (định nghĩa ở Danh sách message dùng chung)")
    table(ws, row, [("No", 5), ("Mã", 11), ("Loại", 10), ("Nội dung", 60), ("Dùng ở", 18)],
          [[i, m, msgs.get(m, {}).get("type"), msgs.get(m, {}).get("text"), list(dict.fromkeys(used[m]))]
           for i, m in enumerate(sorted(used), 1)])
    return src.get("history") or []

# ---------------------------------------------------------------- Thiết kế chi tiết

def load_modules():
    mods = []
    for f in sorted((SPECS / "detail-design").glob("*.yml")):
        d = yload(f); d["_file"] = f.relative_to(ROOT).as_posix(); mods.append(d)
    return mods

def build_detail(wb, meta, version, date):
    mods, reqs = load_modules(), load_ids("docs/requirements", "REQ")
    msg_ids = {m.get("id") for m in load_messages()}
    tnames = {t.get("name") for t in load_db().get("tables") or []}
    hist = []
    for m in mods:
        for h in m.get("history") or []:
            hist.append({**h, "_extra": (m.get("module") or {}).get("id")})
    hist.sort(key=lambda h: (s(h.get("date")), s(h.get("version"))))

    cover(wb, meta, DOCS["detail-design"][0], version, date)
    history_sheet(wb, hist, extra_col="Module")

    ws = new_sheet(wb, "Danh sách module"); row = title(ws, "DANH SÁCH MODULE")
    table(ws, row, [("No", 5), ("Mã", 12), ("Tên module", 24), ("Mô tả", 46), ("File / lớp", 40), ("Số hàm", 8), ("REQ", 14)],
          [[i, (m.get("module") or {}).get("id"), (m.get("module") or {}).get("name"), (m.get("module") or {}).get("description"),
            "\n".join(lst((m.get("module") or {}).get("files"))), len(m.get("functions") or []), lst((m.get("module") or {}).get("req"))]
           for i, m in enumerate(mods, 1)])
    for i, m in enumerate(mods, 1): link(ws, row + i, 2, (m.get("module") or {}).get("id", ""))

    ws = new_sheet(wb, "Danh sách hàm"); row = title(ws, "DANH SÁCH HÀM / PHƯƠNG THỨC")
    table(ws, row, [("No", 5), ("Mã", 13), ("Module", 12), ("Tên", 28), ("Chữ ký", 50), ("REQ", 14)],
          [[i, f.get("id"), (m.get("module") or {}).get("id"), f.get("name"), f.get("signature"), lst(f.get("req"))]
           for i, (m, f) in enumerate([(m, f) for m in mods for f in m.get("functions") or []], 1)])

    for m in mods:
        mod = m.get("module") or {}; mid = mod.get("id", "?")
        ws = new_sheet(wb, mid); row = title(ws, f"{mid} — {s(mod.get('name'))}")
        for col in "BCDEFGH": ws.column_dimensions[col].width = 16
        row = kv(ws, row, [("Mã module", mid), ("Tên", mod.get("name")), ("Mô tả", mod.get("description")),
                           ("File / lớp", lst(mod.get("files"))), ("REQ", lst(mod.get("req"))), ("Nguồn", m["_file"])])
        for f in m.get("functions") or []:
            for r in lst(f.get("req")):
                if r not in reqs: warn(f"detail-design: {f.get('id')} tham chiếu {r} không có file REQ")
            for t in lst(f.get("tables")):
                if t not in tnames: warn(f"detail-design: {f.get('id')} dùng bảng {t} chưa có trong db.yml")
            for e in f.get("errors") or []:
                if e.get("message") and e.get("message") not in msg_ids:
                    warn(f"detail-design: {f.get('id')} dùng {e.get('message')} chưa có trong messages.yml")
            row = section(ws, row, f"{s(f.get('id'))}  {s(f.get('name'))}")
            row = kv(ws, row, [("Chữ ký", f.get("signature")), ("Mô tả", f.get("description")), ("REQ", lst(f.get("req"))),
                               ("Bảng CSDL", lst(f.get("tables"))), ("Đầu ra", f.get("output"))])
            row = table(ws, row, [("No", 5), ("Tham số vào", 22), ("Kiểu", 16), ("Mô tả", 0, 5)],
                        [[i, p.get("name"), p.get("type"), p.get("description")] for i, p in enumerate(f.get("input") or [], 1)])
            row = kv(ws, row, [("Xử lý", f.get("steps"))])
            row = table(ws, row, [("No", 5), ("Mã lỗi", 22), ("HTTP", 16), ("Message", 0, 5)],
                        [[i, e.get("code"), e.get("http"), e.get("message")] for i, e in enumerate(f.get("errors") or [], 1)])

    return hist

# ---------------------------------------------------------------- Unit test

def load_cases():
    files = [f for f in sorted((SPECS / "unit-test").glob("*.yml"))
             if not f.name.endswith(".example.yml") and not f.name.startswith("results")]
    groups = []
    for f in files:
        d = yload(f)
        groups.append({"module": d.get("module") or f.stem, "file": f.relative_to(ROOT).as_posix(),
                       "history": d.get("history") or [], "cases": d.get("cases") or []})
    return groups

def check_cases(groups):
    reqs, bugs = load_ids("docs/requirements", "REQ"), load_ids("docs/bugs", "BUG")
    seen, test_src = set(), ""
    for d in ("tests", "src/test", "test", "__tests__"):
        for f in (ROOT / d).rglob("*") if (ROOT / d).exists() else []:
            if f.is_file(): test_src += f.read_text(encoding="utf-8", errors="ignore")
    for g in groups:
        for c in g["cases"]:
            cid = c.get("id")
            if cid in seen: warn(f"unit-test: trùng mã {cid}")
            seen.add(cid)
            for r in lst(c.get("req")):
                if r not in reqs: warn(f"unit-test: {cid} tham chiếu {r} không có file REQ")
            for b in lst(c.get("bug")):
                if b not in bugs: warn(f"unit-test: {cid} tham chiếu {b} không có file BUG")
            if c.get("test") and c["test"] not in test_src:
                warn(f"unit-test: {cid} trỏ tới test '{c['test']}' chưa thấy trong thư mục test")
    covered = {r for g in groups for c in g["cases"] for r in lst(c.get("req"))}
    for rid, r in reqs.items():
        if r.get("status") in ("approved", "in-progress", "done") and rid not in covered:
            warn(f"unit-test: {rid} ({r.get('status')}) chưa có unit test case nào")

CASE_HEAD = [("No", 5), ("Mã case", 13), ("Hàm", 22), ("REQ", 10), ("AC", 6), ("BUG", 10), ("Phân loại", 11),
             ("Nội dung kiểm tra", 30), ("Điều kiện trước", 28), ("Thao tác / dữ liệu vào", 32), ("Kết quả mong đợi", 34),
             ("Hàm test tự động", 30), ("Ưu tiên", 9)]
CAT = {"normal": "Bình thường", "abnormal": "Bất thường", "boundary": "Biên"}

def case_row(i, c):
    return [i, c.get("id"), c.get("function"), c.get("req"), c.get("ac"), c.get("bug"), CAT.get(c.get("category"), c.get("category")),
            c.get("title"), c.get("precondition"), c.get("steps"), c.get("expected"), c.get("test"), c.get("priority")]

def build_ut_case(wb, meta, version, date):
    groups = load_cases(); check_cases(groups)
    hist = sorted(({**h, "_extra": g["module"]} for g in groups for h in g["history"]),
                  key=lambda h: (s(h.get("date")), s(h.get("version"))))
    cover(wb, meta, DOCS["unit-test-case"][0], version, date)
    history_sheet(wb, hist, extra_col="Module")

    ws = new_sheet(wb, "Tổng hợp"); row = title(ws, "TỔNG HỢP TEST CASE")
    rows = []
    for g in groups:
        cs = g["cases"]
        rows.append([g["module"], len(cs)] + [sum(1 for c in cs if c.get("category") == k) for k in CAT] +
                    [sum(1 for c in cs if c.get("priority") == p) for p in ("high", "medium", "low")])
    rows.append(["Tổng"] + [sum(r[i] for r in rows) for i in range(1, 8)])
    row = table(ws, row, [("Module", 16), ("Tổng", 8), ("Bình thường", 12), ("Bất thường", 12), ("Biên", 8),
                          ("Ưu tiên cao", 12), ("Trung bình", 11), ("Thấp", 8)], rows)
    for i, g in enumerate(groups, 1): link(ws, row - len(rows) - 2 + i, 1, g["module"])
    reqs = load_ids("docs/requirements", "REQ")
    row = section(ws, row, "Độ phủ theo yêu cầu")
    table(ws, row, [("REQ", 16), ("Tên", 40), ("Trạng thái", 12), ("Số case", 8)],
          [[rid, r.get("title"), r.get("status"), sum(1 for g in groups for c in g["cases"] if rid in lst(c.get("req")))]
           for rid, r in reqs.items()])

    for g in groups:
        ws = new_sheet(wb, g["module"]); row = title(ws, f"UNIT TEST CASE — {g['module']}")
        row = kv(ws, row, [("Module", g["module"]), ("Nguồn", g["file"]), ("Số case", len(g["cases"]))])
        table(ws, row, CASE_HEAD, [case_row(i, c) for i, c in enumerate(g["cases"], 1)])
        ws.freeze_panes = ws.cell(row=row + 1, column=3)
    return hist

def load_results(args):
    """Trả về (thông tin lần chạy, {case_id: {result, bug, note}})."""
    groups = load_cases()
    by_test = {c.get("test"): c.get("id") for g in groups for c in g["cases"] if c.get("test")}
    run, res = {}, {}
    if args.results:
        d = yload(args.results); run = d.get("run") or {}
        for r in d.get("results") or []:
            res[r.get("id")] = {"result": s(r.get("result")).lower() or "not-run", "bug": r.get("bug"), "note": r.get("note")}
    for pattern in args.junit or []:
        for f in glob.glob(pattern):
            for tc in ET.parse(f).getroot().iter("testcase"):
                name = tc.get("name", "")
                cid = by_test.get(name) or next((v for k, v in by_test.items() if k and k in name), None)
                if not cid: continue
                if tc.find("failure") is not None or tc.find("error") is not None:
                    el = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
                    out = {"result": "fail", "note": (el.get("message") or "")[:300]}
                elif tc.find("skipped") is not None: out = {"result": "skip", "note": tc.find("skipped").get("message")}
                else: out = {"result": "pass"}
                res[cid] = {**res.get(cid, {}), **out}
    if args.tester: run["tester"] = args.tester
    return groups, run, res

def build_ut_report(wb, meta, version, date, args):
    groups, run, res = load_results(args)
    bugs = load_ids("docs/bugs", "BUG")
    known = {c.get("id") for g in groups for c in g["cases"]}
    for cid in res:
        if cid not in known: warn(f"unit-test-report: kết quả cho {cid} nhưng không có case này")
    cover(wb, meta, DOCS["unit-test-report"][0], version, date)

    ws = new_sheet(wb, "Tổng hợp"); row = title(ws, "TỔNG HỢP KẾT QUẢ UNIT TEST")
    row = kv(ws, row, [("Ngày chạy", run.get("date") or date), ("Phiên bản phần mềm", run.get("version") or version),
                       ("Commit", git_commit()), ("Môi trường", run.get("environment")), ("Người test", run.get("tester")),
                       ("Nguồn kết quả", ", ".join(args.junit or []) or s(args.results))])
    keys = ("pass", "fail", "skip", "not-run"); rows = []
    for g in groups:
        cnt = {k: 0 for k in keys}
        for c in g["cases"]: cnt[res.get(c.get("id"), {}).get("result", "not-run")] = cnt.get(res.get(c.get("id"), {}).get("result", "not-run"), 0) + 1
        total = len(g["cases"]); rows.append([g["module"], total] + [cnt[k] for k in keys] + [f"{cnt['pass'] / total:.0%}" if total else "-"])
    tot = [sum(r[i] for r in rows) for i in range(1, 6)]
    rows.append(["Tổng"] + tot + [f"{tot[1] / tot[0]:.0%}" if tot[0] else "-"])
    row = table(ws, row, [("Module", 16), ("Tổng case", 10), ("Đạt", 8), ("Lỗi", 8), ("Bỏ qua", 9), ("Chưa chạy", 10), ("Tỉ lệ đạt", 10)], rows)
    verdict = "ĐẠT" if tot[0] and tot[2] == 0 and tot[4] == 0 else "CHƯA ĐẠT"
    c = ws.cell(row=row, column=1, value=f"Kết luận: {verdict}  (đạt khi không còn case Lỗi và Chưa chạy)")
    c.font = Font(name=FONT, bold=True, size=12, color="006100" if verdict == "ĐẠT" else "9C0006")

    ws = new_sheet(wb, "Chi tiết kết quả"); row = title(ws, "CHI TIẾT KẾT QUẢ")
    label = {"pass": "Đạt", "fail": "Lỗi", "skip": "Bỏ qua", "not-run": "Chưa chạy"}
    rows, fills = [], []
    for g in groups:
        for c in g["cases"]:
            r = res.get(c.get("id"), {}); st = r.get("result", "not-run")
            rows.append([len(rows) + 1, c.get("id"), g["module"], c.get("function"), c.get("req"), c.get("title"),
                         label.get(st, st), r.get("bug") or c.get("bug"), r.get("note")])
            fills.append((7, RESULT_FILL.get(st, "FFFFFF")))
    table(ws, row, [("No", 5), ("Mã case", 13), ("Module", 12), ("Hàm", 22), ("REQ", 10), ("Nội dung kiểm tra", 34),
                    ("Kết quả", 10), ("BUG", 10), ("Ghi chú", 40)], rows, fills)
    ws.freeze_panes = ws.cell(row=row + 1, column=3)

    ws = new_sheet(wb, "Danh sách lỗi"); row = title(ws, "DANH SÁCH LỖI PHÁT HIỆN / LIÊN QUAN")
    ids = []
    for g in groups:
        for c in g["cases"]:
            for b in lst(res.get(c.get("id"), {}).get("bug")) + ([] if res.get(c.get("id"), {}).get("result") == "pass" else []):
                ids.append((b, c.get("id")))
    seen, rows = {}, []
    for b, cid in ids: seen.setdefault(b, []).append(cid)
    for b, cids in seen.items():
        info = bugs.get(b, {})
        if not info: warn(f"unit-test-report: {b} không có file BUG")
        rows.append([len(rows) + 1, b, info.get("title"), info.get("severity"), info.get("status"), cids, info.get("fixed_in")])
    table(ws, row, [("No", 5), ("Mã lỗi", 10), ("Tên lỗi", 40), ("Mức độ", 10), ("Trạng thái", 11), ("Case", 18), ("Sửa ở bản", 12)], rows)
    return []

# ---------------------------------------------------------------- main

# ---------------------------------------------------------------- Message dùng chung

MSG_TYPE = (IDS.kinds.get("MSG") or {}).get("types") or {}  # chữ loại trong mã → type (docs/id-scheme.yml)

def build_common_message(wb, meta, version, date):
    src = yload(SPECS / "messages.yml")
    msgs, reqs = src.get("messages") or [], load_ids("docs/requirements", "REQ")
    # nơi dùng: màn hình (basic-design) và hàm (detail-design)
    used = {}
    if (SPECS / "basic-design.yml").exists():
        for x in yload(SPECS / "basic-design.yml").get("screens") or []:
            for e in x.get("events") or []:
                for m in lst(e.get("messages")): used.setdefault(m, []).append(x.get("id"))
    for mod in load_modules():
        for f in mod.get("functions") or []:
            for e in f.get("errors") or []:
                if e.get("message"): used.setdefault(e["message"], []).append(f.get("id"))
    seen = set()
    for m in msgs:
        mid = s(m.get("id"))
        if mid in seen: warn(f"common-message: trùng mã {mid}")
        seen.add(mid)
        mm = IDS.match("MSG", mid) if "MSG" in IDS.kinds else None
        t = (mm.groupdict().get("type") if mm else None)
        if mm and t and MSG_TYPE.get(t) and MSG_TYPE[t] != m.get("type"):
            warn(f"common-message: {mid} có type {m.get('type')} không khớp chữ {t} ({MSG_TYPE[t]})")
        n_ph = len(set(re.findall(r"\{(\d+)\}", s(m.get("text")))))
        if n_ph != len(lst(m.get("params"))): warn(f"common-message: {mid} có {n_ph} tham số {{n}} nhưng params ghi {len(lst(m.get('params')))}")
        if not m.get("text_en"): warn(f"common-message: {mid} thiếu text_en")
        for r in lst(m.get("req")):
            if r not in reqs: warn(f"common-message: {mid} tham chiếu {r} không có file REQ")
        if m.get("scope") != "common" and m.get("status") != "deprecated" and mid not in used:
            warn(f"common-message: {mid} chưa được màn hình hay hàm nào dùng")

    cover(wb, meta, DOCS["common-message"][0], version, date)
    history_sheet(wb, src.get("history") or [])

    ws = new_sheet(wb, "Quy ước"); row = title(ws, "QUY ƯỚC MESSAGE")
    row = section(ws, row, "Mã message")
    row = table(ws, row, [("Thành phần", 22), ("Ý nghĩa", 0, 4)],
                [["MSG-E…", "Lỗi (error)"], ["MSG-W…", "Cảnh báo (warning)"], ["MSG-I…", "Thông tin, thành công (info)"],
                 ["MSG-C…", "Xác nhận (confirm)"], ["001–099", "Dùng chung cho mọi màn hình"],
                 ["101 trở đi", "Theo chức năng / module"], ["{0}, {1}…", "Tham số thay vào lúc hiển thị, theo thứ tự cột Tham số"]])
    for col in "BCDE": ws.column_dimensions[col].width = max(ws.column_dimensions[col].width or 0, 20)
    row = section(ws, row, "Cách hiển thị")
    kv(ws, row, [(r.get("name"), r.get("value")) for r in src.get("rules") or []], last_col=5)

    ws = new_sheet(wb, "Danh sách message"); row = title(ws, "DANH SÁCH MESSAGE")
    head = row
    color = {"error": "FFC7CE", "warning": "FFEB9C", "info": "C6EFCE", "confirm": "DDEBF7"}
    table(ws, row, [("No", 5), ("Mã", 11), ("Loại", 9), ("Phạm vi", 11), ("Nội dung (VI)", 42), ("Nội dung (EN)", 38),
                    ("Tham số", 18), ("Hiển thị", 9), ("HTTP", 7), ("Mã lỗi API", 20), ("Dùng ở", 18), ("REQ", 10), ("Trạng thái", 11)],
          [[i, m.get("id"), m.get("type"), m.get("scope"), m.get("text"), m.get("text_en"), lst(m.get("params")), m.get("display"),
            m.get("http"), m.get("code"), list(dict.fromkeys(used.get(m.get("id"), []))), lst(m.get("req")), m.get("status") or "active"]
           for i, m in enumerate(msgs, 1)],
          fills=[(3, color.get(m.get("type"))) if m.get("type") in color else None for m in msgs])
    ws.auto_filter.ref = f"A{head}:M{head + len(msgs)}"; ws.freeze_panes = f"C{head + 1}"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3   # bảng rộng: in A3 cho đủ cỡ chữ
    return src.get("history") or []

# ---------------------------------------------------------------- Thông số cấu hình môi trường

def _is_ref(v): return isinstance(v, str) and v.startswith("<") and v.endswith(">")

def build_env_config(wb, meta, version, date, env_example=False):
    src = yload(SPECS / "config.yml")
    envs, groups = src.get("environments") or [], src.get("groups") or []
    env_ids, reqs = [e.get("id") for e in envs], load_ids("docs/requirements", "REQ")
    keys = set()
    for g in groups:
        for p in g.get("params") or []:
            k = s(p.get("key")); vals = p.get("values") or {}
            if k in keys: warn(f"env-config: trùng biến {k}")
            keys.add(k)
            for e in vals:
                if e not in env_ids: warn(f"env-config: {k} có giá trị cho môi trường '{e}' không có trong environments")
            for e in env_ids:
                v = vals.get(e, p.get("default"))
                if p.get("required") and v in (None, ""): warn(f"env-config: {k} bắt buộc nhưng môi trường {e} chưa có giá trị")
                if p.get("secret") and e != "local" and v not in (None, "") and not _is_ref(v):
                    warn(f"env-config: {k} là bí mật nhưng môi trường {e} ghi giá trị thật — đổi thành <secret:...>")
            for r in lst(p.get("req")):
                if r not in reqs: warn(f"env-config: {k} tham chiếu {r} không có file REQ")

    example = env_example_text(src)
    ex = ROOT / ".env.example"
    if env_example:
        ex.write_text(example, encoding="utf-8"); print(f"Đã ghi .env.example ({len(keys)} biến)")
    elif not ex.exists() or ex.read_text(encoding="utf-8") != example:
        warn("env-config: .env.example chưa khớp config.yml — chạy build_xlsx.py env-config --env-example")

    cover(wb, meta, DOCS["env-config"][0], version, date)
    history_sheet(wb, src.get("history") or [])

    ws = new_sheet(wb, "Môi trường"); row = title(ws, "DANH SÁCH MÔI TRƯỜNG")
    table(ws, row, [("No", 5), ("Mã", 12), ("Tên", 24), ("URL", 34), ("Nơi lưu bí mật", 34)],
          [[i, e.get("id"), e.get("name"), e.get("url"), e.get("secret_store")] for i, e in enumerate(envs, 1)])

    ws = new_sheet(wb, "Danh sách tham số"); row = title(ws, "DANH SÁCH THAM SỐ CẤU HÌNH")
    head = [("No", 5), ("Biến môi trường", 22), ("Khoá cấu hình", 30), ("Mô tả", 30), ("Kiểu", 8), ("Bắt buộc", 9),
            ("Mặc định", 12), ("Bí mật", 8)] + [(e.get("id"), 20) for e in envs] + [("REQ", 10)]
    n = 0
    for g in groups:
        row = section(ws, row, s(g.get("name")))
        rows, fills = [], []
        for p in g.get("params") or []:
            n += 1; vals = p.get("values") or {}
            per_env = [vals[e] if e in vals else ("" if p.get("default") in (None, "") else "(mặc định)") for e in env_ids]
            rows.append([n, p.get("key"), p.get("property"), p.get("description"), p.get("type"), "✓" if p.get("required") else "",
                         p.get("default"), "✓" if p.get("secret") else ""] + per_env + [lst(p.get("req"))])
            fills.append((8, "FFEB9C") if p.get("secret") else None)
        row = table(ws, row, head, rows, fills)
    ws.freeze_panes = "C4"; ws.page_setup.paperSize = ws.PAPERSIZE_A3
    row = section(ws, row + 1, "Ghi chú")
    kv(ws, row, [("(mặc định)", "Môi trường dùng giá trị ở cột Mặc định."),
                 ("<secret:...>", "Giá trị bí mật, lấy từ nơi lưu ghi ở sheet Môi trường. Tài liệu không chứa giá trị thật."),
                 ("Khoá cấu hình", "Tên khoá trong file cấu hình ứng dụng (vd application.yml) nhận giá trị từ biến môi trường.")], last_col=8)
    return src.get("history") or []

def env_example_text(src):
    out = ["# SINH TỰ ĐỘNG từ docs/specs/config.yml — không sửa tay.",
           "# Chạy lại: python3 scripts/office/build_xlsx.py env-config --env-example",
           "# Chép thành .env rồi điền giá trị cho máy của bạn (.env không commit).", ""]
    for g in src.get("groups") or []:
        out.append(f"# ---- {s(g.get('name'))}")
        for p in g.get("params") or []:
            v = (p.get("values") or {}).get("local", p.get("default"))
            v = "" if v is None or _is_ref(v) else s(v)
            flags = ", ".join(x for x in ["bắt buộc" if p.get("required") else "", "bí mật" if p.get("secret") else ""] if x)
            out.append(f"# {s(p.get('description'))}" + (f" ({flags})" if flags else ""))
            out.append(f"{p.get('key')}={v}")
        out.append("")
    return "\n".join(out)

# ---------------------------------------------------------------- Thiết kế CSDL (ERD)

def load_draw_erd():
    """Bộ vẽ ERD của skill erd (Python thuần + Pillow, không cần Graphviz)."""
    sys.path.insert(0, str(ROOT / ".claude" / "skills" / "erd" / "scripts"))
    import draw_erd
    return draw_erd

def build_erd(wb, meta, version, date, outdir=None):
    src = load_db()
    tables, reqs = src.get("tables") or [], load_ids("docs/requirements", "REQ")
    draw_erd = load_draw_erd()
    rels, problems = draw_erd.relations(tables)
    for pr in problems: warn(f"erd: {pr}")
    seen = set()
    for t in tables:
        n = t.get("name")
        if n in seen: warn(f"erd: trùng bảng {n}")
        seen.add(n)
        cnames = [c.get("name") for c in t.get("columns") or []]
        if not any(c.get("pk") for c in t.get("columns") or []): warn(f"erd: bảng {n} không có khoá chính")
        for x in t.get("indexes") or []:
            for c in lst(x.get("columns")):
                if c not in cnames: warn(f"erd: index {x.get('name')} dùng cột {n}.{c} không tồn tại")
        for r in lst(t.get("req")):
            if r not in reqs: warn(f"erd: bảng {n} tham chiếu {r} không có file REQ")
    # bảng được hàm nào dùng (detail-design → tables)
    used = {}
    for mod in load_modules():
        for f in mod.get("functions") or []:
            for tn in lst(f.get("tables")): used.setdefault(tn, []).append(f.get("id"))

    cover(wb, meta, DOCS["erd"][0], version, date)
    history_sheet(wb, src.get("history") or [])

    ws = new_sheet(wb, "ERD"); title(ws, "SƠ ĐỒ QUAN HỆ THỰC THỂ (ERD)")
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.cell(row=2, column=1, value="Vẽ tự động từ docs/specs/db.yml (skill erd). Chú giải ở cuối hình."
            ).font = Font(name=FONT, size=9, italic=True, color="666666")
    if outdir is not None and tables:
        png = Path(tempfile.mkdtemp()) / "erd.png"
        for n in draw_erd.draw(tables, png=png, svg=outdir / "_erd.svg"):
            if "trỏ tới" not in n: warn(f"erd: {n}")
        if png.exists():
            from openpyxl.drawing.image import Image
            img = Image(str(png)); ratio = min(1, 1300 / img.width)
            img.width, img.height = int(img.width * ratio), int(img.height * ratio)
            ws.add_image(img, "A4")
            outdir.mkdir(parents=True, exist_ok=True)
            shutil.copy(png, outdir / "_erd.png")   # main() đổi tên theo file Excel
    ws.column_dimensions["A"].width = 12

    ws = new_sheet(wb, "Danh sách bảng"); row = title(ws, "DANH SÁCH BẢNG")
    table(ws, row, [("No", 5), ("Tên bảng", 22), ("Tên logic", 22), ("Nhóm", 14), ("Mô tả", 46), ("Số cột", 8), ("REQ", 12), ("Dùng bởi hàm", 22)],
          [[i, t.get("name"), t.get("logical"), t.get("group"), t.get("description"), len(t.get("columns") or []), lst(t.get("req")),
            list(dict.fromkeys(used.get(t.get("name"), [])))] for i, t in enumerate(tables, 1)])
    for i, t in enumerate(tables, 1): link(ws, row + i, 2, t.get("name", ""))

    ws = new_sheet(wb, "Quan hệ"); row = title(ws, "DANH SÁCH QUAN HỆ (KHOÁ NGOẠI)")
    table(ws, row, [("No", 5), ("Tên khoá ngoại", 30), ("Bảng cha", 18), ("Cột cha", 12), ("Bảng con", 18), ("Cột FK", 14),
                    ("Kiểu", 7), ("Bắt buộc", 9), ("ON DELETE", 12)],
          [[i, r["name"], r["parent"], r["pcol"], r["child"], r["ccol"], r["kind"], "" if r["optional"] else "✓", r["on_delete"]]
           for i, r in enumerate(rels, 1)])

    for t in tables:
        ws = new_sheet(wb, t.get("name")); row = title(ws, f"{s(t.get('name'))} — {s(t.get('logical'))}")
        for col, w in zip("ABCDEFGHIJK", (22, 18, 22, 13, 8, 5, 18, 9, 8, 22, 30)): ws.column_dimensions[col].width = w
        row = kv(ws, row, [("Tên bảng", t.get("name")), ("Tên logic", t.get("logical")), ("Nhóm", t.get("group")),
                           ("Mô tả", t.get("description")), ("REQ", lst(t.get("req"))),
                           ("Dùng bởi hàm", list(dict.fromkeys(used.get(t.get("name"), []))))], last_col=11)
        row = section(ws, row, "Định nghĩa cột")
        row = table(ws, row, [("No", 5), ("Tên cột", 18), ("Tên logic", 22), ("Kiểu", 13), ("Độ dài", 8), ("PK", 5),
                              ("FK → bảng.cột", 18), ("Not null", 9), ("Unique", 8), ("Mặc định", 16), ("Ghi chú", 30)],
                    [[i, c.get("name"), c.get("logical"), c.get("type"), c.get("length"), "✓" if c.get("pk") else "",
                      f"{c['fk'].get('table')}.{c['fk'].get('column', 'id')}" if c.get("fk") else "",
                      "✓" if c.get("nullable") is False else "", "✓" if c.get("unique") else "", c.get("default"), c.get("note")]
                     for i, c in enumerate(t.get("columns") or [], 1)])
        row = section(ws, row, "Index")
        table(ws, row, [("No", 5), ("Tên index", 18), ("Cột", 22), ("Unique", 13)],
              [[i, x.get("name"), lst(x.get("columns")), "✓" if x.get("unique") else ""] for i, x in enumerate(t.get("indexes") or [], 1)])
    return src.get("history") or []

# ---------------------------------------------------------------- Định nghĩa API

def api_doc():
    p = ROOT / "api" / "openapi.yml"
    return yload(p) if p.exists() else {}

def _ref(doc, node, seen=()):
    """Thay $ref bằng nội dung; trả về (schema, tên schema nếu là ref)."""
    if isinstance(node, dict) and "$ref" in node:
        ref = node["$ref"]
        if not ref.startswith("#/") or ref in seen:
            warn(f"api: $ref {ref} không giải được"); return {}, ref.split("/")[-1]
        cur = doc
        for part in ref[2:].split("/"):
            cur = (cur or {}).get(part) if isinstance(cur, dict) else None
        if cur is None: warn(f"api: $ref {ref} không tồn tại"); return {}, ref.split("/")[-1]
        sch, _ = _ref(doc, cur, seen + (ref,))
        return sch, ref.split("/")[-1]
    return node or {}, None

def _type_of(doc, sch):
    sch, name = _ref(doc, sch)
    t = s(sch.get("type")) or ("object" if sch.get("properties") else "")
    if t == "array":
        it, iname = _ref(doc, sch.get("items") or {})
        t = f"array<{iname or s(it.get('type')) or 'object'}>"
    elif name and t == "object": t = name
    return t

def _constraints(sch):
    out = []
    for k, lab in (("format", ""), ("minLength", "min "), ("maxLength", "max "), ("minimum", "≥ "), ("maximum", "≤ "), ("pattern", "pattern ")):
        if sch.get(k) is not None: out.append(f"{lab}{sch[k]}")
    if sch.get("enum"): out.append("enum: " + ", ".join(map(str, sch["enum"])))
    return "; ".join(out)

def flatten_schema(doc, sch, prefix="", required=(), depth=0, seen=()):
    """Trải schema thành dòng: tên (a.b, a[].c), kiểu, ràng buộc, bắt buộc, mô tả, ví dụ."""
    sch, name = _ref(doc, sch)
    if name and name in seen: return []
    seen = seen + ((name,) if name else ())
    rows = []
    if sch.get("type") == "array" and not prefix:
        return flatten_schema(doc, sch.get("items") or {}, "[]", (), depth, seen)
    for pn, ps in (sch.get("properties") or {}).items():
        full = f"{prefix}.{pn}" if prefix else pn
        rs, _ = _ref(doc, ps)
        rows.append([full, _type_of(doc, ps), _constraints(rs), "✓" if pn in (sch.get("required") or []) else "",
                     rs.get("description") or ps.get("description"), rs.get("example")])
        if depth < 4:
            if rs.get("type") == "array":
                rows += flatten_schema(doc, rs.get("items") or {}, full + "[]", (), depth + 1, seen)
            elif rs.get("properties"):
                rows += flatten_schema(doc, rs, full, (), depth + 1, seen)
    return rows

def build_api(wb, meta, version, date):
    doc = api_doc()
    info, reqs = doc.get("info") or {}, load_ids("docs/requirements", "REQ")
    msgs = {m.get("id"): m for m in load_messages()}
    callers = {}
    if (SPECS / "basic-design.yml").exists():
        for x in yload(SPECS / "basic-design.yml").get("screens") or []:
            for e in x.get("events") or []:
                if e.get("api"): callers.setdefault(s(e["api"]).strip(), []).append(x.get("id"))
    ops, ids = [], set()
    for path, item in (doc.get("paths") or {}).items():
        for method, op in (item or {}).items():
            if method not in ("get", "post", "put", "patch", "delete", "head", "options") or not isinstance(op, dict): continue
            aid = s(op.get("x-id"))
            if not aid: warn(f"api: {method.upper()} {path} chưa có x-id"); aid = f"API-?{len(ops) + 1}"
            elif aid in ids: warn(f"api: trùng x-id {aid}")
            ids.add(aid)
            for r in lst(op.get("x-req")):
                if r not in reqs: warn(f"api: {aid} tham chiếu {r} không có file REQ")
            for e in op.get("x-errors") or []:
                if e.get("message") and e["message"] not in msgs: warn(f"api: {aid} dùng {e['message']} chưa có trong messages.yml")
            sec = op.get("security", doc.get("security"))
            ops.append({"id": aid, "method": method.upper(), "path": path, "op": op, "params": (item.get("parameters") or []) + (op.get("parameters") or []),
                        "auth": ", ".join(k for d in (sec or []) for k in d) or "Không",
                        "callers": list(dict.fromkeys(callers.get(f"{method.upper()} {path}", [])))})
    ops.sort(key=lambda o: o["id"])

    cover(wb, meta, DOCS["api"][0], version, date)
    history_sheet(wb, info.get("x-history") or [])

    ws = new_sheet(wb, "Quy ước chung"); row = title(ws, "QUY ƯỚC CHUNG")
    for col, w in zip("ABCDEF", (24, 22, 22, 22, 22, 22)): ws.column_dimensions[col].width = w
    row = kv(ws, row, [("Tên", info.get("title")), ("Phiên bản API", info.get("version")), ("Mô tả", info.get("description"))], last_col=6)
    row = section(ws, row, "Địa chỉ máy chủ theo môi trường")
    row = table(ws, row, [("Môi trường", 24), ("Base URL", 0, 5)], [[x.get("description"), x.get("url")] for x in doc.get("servers") or []])
    row = section(ws, row, "Xác thực")
    sch = (doc.get("components") or {}).get("securitySchemes") or {}
    row = table(ws, row, [("Tên", 24), ("Kiểu", 22), ("Mô tả", 0, 4)],
                [[k, " ".join(s(v.get(x)) for x in ("type", "scheme", "bearerFormat") if v.get(x)), v.get("description")] for k, v in sch.items()])
    err = ((doc.get("components") or {}).get("schemas") or {}).get("Error")
    if err:
        row = section(ws, row, "Định dạng lỗi chung (schema Error)")
        table(ws, row, [("Trường", 24), ("Kiểu", 22), ("Ràng buộc", 22), ("Bắt buộc", 0, 1), ("Mô tả", 0, 2)],
              [[r[0], r[1], r[2], r[3], r[4]] for r in flatten_schema(doc, err)])

    ws = new_sheet(wb, "Danh sách API"); row = title(ws, "DANH SÁCH API")
    table(ws, row, [("No", 5), ("Mã", 10), ("Method", 9), ("Đường dẫn", 30), ("Tóm tắt", 36), ("Nhóm", 12), ("Xác thực", 12),
                    ("REQ", 12), ("Màn hình gọi", 16)],
          [[i, o["id"], o["method"], o["path"], o["op"].get("summary"), lst(o["op"].get("tags")), o["auth"],
            lst(o["op"].get("x-req")), o["callers"]] for i, o in enumerate(ops, 1)])
    for i, o in enumerate(ops, 1): link(ws, row + i, 2, o["id"])

    PH = [("Tên", 26), ("Kiểu", 18), ("Ràng buộc", 22), ("Bắt buộc", 9), ("Mô tả", 36), ("Ví dụ", 24)]
    for o in ops:
        op = o["op"]
        ws = new_sheet(wb, o["id"]); row = title(ws, f"{o['id']}  {o['method']} {o['path']}")
        for col, w in zip("ABCDEF", [w for _, w in PH]): ws.column_dimensions[col].width = w
        row = kv(ws, row, [("Mã API", o["id"]), ("Method / đường dẫn", f"{o['method']} {o['path']}"), ("Tóm tắt", op.get("summary")),
                           ("Mô tả", op.get("description")), ("Nhóm", lst(op.get("tags"))), ("Xác thực", o["auth"]),
                           ("REQ", lst(op.get("x-req"))), ("Màn hình gọi", o["callers"])], label_w=26, last_col=6)
        if o["params"]:
            row = section(ws, row, "Tham số (path / query / header)")
            prow = []
            for pr in o["params"]:
                pr, _ = _ref(doc, pr); ps, _ = _ref(doc, pr.get("schema") or {})
                prow.append([f"{pr.get('name')} ({pr.get('in')})", _type_of(doc, pr.get("schema") or {}), _constraints(ps),
                             "✓" if pr.get("required") else "", pr.get("description"), pr.get("example", ps.get("example"))])
            row = table(ws, row, PH, prow)
        body = op.get("requestBody")
        if body:
            body, _ = _ref(doc, body)
            for ctype, c in (body.get("content") or {}).items():
                row = section(ws, row, f"Request body ({ctype})" + (" — bắt buộc" if body.get("required") else ""))
                row = table(ws, row, PH, flatten_schema(doc, c.get("schema") or {}))
        for code, resp in (op.get("responses") or {}).items():
            resp, _ = _ref(doc, resp)
            content = resp.get("content") or {}
            row = section(ws, row, f"Response HTTP {code} — {s(resp.get('description'))}")
            if not content:
                ws.cell(row=row, column=1, value="(không có body)").font = Font(name=FONT, size=10, italic=True); row += 2; continue
            for ctype, c in content.items():
                rows = flatten_schema(doc, c.get("schema") or {})
                _, sname = _ref(doc, c.get("schema") or {})
                if sname == "Error": ws.cell(row=row, column=1, value="Body theo định dạng lỗi chung (sheet Quy ước chung).").font = Font(name=FONT, size=10, italic=True); row += 2
                else: row = table(ws, row, PH, rows)
        if op.get("x-errors"):
            row = section(ws, row, "Lỗi nghiệp vụ")
            table(ws, row, [("Mã lỗi", 26), ("HTTP", 18), ("Message", 22), ("Nội dung", 0, 3)],
                  [[e.get("code"), e.get("http"), e.get("message"), msgs.get(e.get("message"), {}).get("text")] for e in op["x-errors"]])

    schemas = (doc.get("components") or {}).get("schemas") or {}
    if schemas:
        ws = new_sheet(wb, "Schema"); row = title(ws, "ĐỊNH NGHĨA SCHEMA DÙNG CHUNG")
        for name, sc in schemas.items():
            row = section(ws, row, f"{name}" + (f" — {sc.get('description')}" if isinstance(sc, dict) and sc.get("description") else ""))
            row = table(ws, row, PH, flatten_schema(doc, sc))
    return info.get("x-history") or []

# ---------------------------------------------------------------- Sơ đồ màn hình

def build_screen_flow(wb, meta, version, date, outdir=None):
    src = yload(SPECS / "basic-design.yml")
    screens, tr = src.get("screens") or [], src.get("transitions") or []
    names = {x.get("id"): x.get("name") for x in screens}
    cover(wb, meta, DOCS["screen-flow"][0], version, date)
    history_sheet(wb, src.get("history") or [])

    ws = new_sheet(wb, "Sơ đồ màn hình"); title(ws, "SƠ ĐỒ MÀN HÌNH")
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.cell(row=2, column=1, value="Vẽ tự động từ docs/specs/basic-design.yml (screens, transitions) và design/screenshots/."
            ).font = Font(name=FONT, size=9, italic=True, color="666666")
    if outdir is not None and screens:
        sys.path.insert(0, str(ROOT / "scripts" / "office"))
        import draw_screenflow
        png = Path(tempfile.mkdtemp()) / "flow.png"
        for n in draw_screenflow.draw(screens, tr, png=png, svg=outdir / "_flow.svg", scale=1.6):
            if "chưa có trong screens" not in n: warn(f"screen-flow: {n}")
        if png.exists():
            from openpyxl.drawing.image import Image
            img = Image(str(png)); ratio = min(1, 1500 / img.width)
            img.width, img.height = int(img.width * ratio), int(img.height * ratio)
            ws.add_image(img, "A4"); outdir.mkdir(parents=True, exist_ok=True)
            shutil.copy(png, outdir / "_flow.png")

    out_, in_, api = {}, {}, {}
    for t in tr:
        out_.setdefault(t.get("from"), []).append(t.get("to")); in_.setdefault(t.get("to"), []).append(t.get("from"))
    for x in screens:
        api[x.get("id")] = list(dict.fromkeys(e.get("api") for e in x.get("events") or [] if e.get("api")))
    shots = ROOT / "design" / "screenshots"
    ws = new_sheet(wb, "Danh sách màn hình"); row = title(ws, "DANH SÁCH MÀN HÌNH")
    table(ws, row, [("No", 5), ("Mã", 10), ("Tên màn hình", 26), ("Nhóm", 16), ("Đối tượng", 20), ("REQ", 11), ("Ảnh", 6),
                    ("Item", 6), ("Sự kiện", 8), ("API gọi", 24), ("Đến từ", 16), ("Đi tới", 16)],
          [[i, x.get("id"), x.get("name"), x.get("group"), x.get("role"), lst(x.get("req")),
            "✓" if shots.is_dir() and any(shots.glob(f"{x.get('id')}*.png")) else "", len(x.get("items") or []), len(x.get("events") or []),
            api[x.get("id")], list(dict.fromkeys(in_.get(x.get("id"), []))), list(dict.fromkeys(out_.get(x.get("id"), [])))]
           for i, x in enumerate(screens, 1)])

    ws = new_sheet(wb, "Chuyển màn hình"); row = title(ws, "DANH SÁCH CHUYỂN MÀN HÌNH")
    table(ws, row, [("No", 5), ("Từ", 10), ("Tên màn hình nguồn", 24), ("Đến", 10), ("Tên màn hình đích", 24), ("Sự kiện", 28), ("Điều kiện", 28)],
          [[i, t.get("from"), names.get(t.get("from"), "(chưa định nghĩa)"), t.get("to"), names.get(t.get("to"), "(chưa định nghĩa)"),
            t.get("trigger"), t.get("condition")] for i, t in enumerate(tr, 1)])
    return src.get("history") or []

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("doc", choices=list(DOCS) + ["all"])
    ap.add_argument("--version", help="phiên bản ghi trên bìa và tên file (mặc định: mục cuối của history)")
    ap.add_argument("--date", default=dt.date.today().strftime("%d/%m/%Y"))
    ap.add_argument("--outdir", default="build/docs", help="thư mục ghi file (mặc định build/docs, không đưa vào Git)")
    ap.add_argument("--out", help="đường dẫn file cụ thể (chỉ khi xuất 1 tài liệu)")
    ap.add_argument("--junit", nargs="*", help="file JUnit XML (chấp nhận glob) cho unit-test-report")
    ap.add_argument("--results", help="file YAML kết quả nhập tay cho unit-test-report")
    ap.add_argument("--tester")
    ap.add_argument("--check", action="store_true", help="chỉ kiểm tra tham chiếu, không ghi file")
    ap.add_argument("--strict", action="store_true", help="có cảnh báo → exit 1")
    ap.add_argument("--env-example", action="store_true", help="env-config: ghi lại .env.example từ config.yml")
    a = ap.parse_args()

    meta = yload(SPECS / "_meta.yml") if (SPECS / "_meta.yml").exists() else {}
    docs = list(DOCS) if a.doc == "all" else [a.doc]
    if a.doc == "all" and not (a.junit or a.results): docs.remove("unit-test-report")
    if "unit-test-report" in docs and not (a.junit or a.results):
        sys.exit("unit-test-report cần --junit <file.xml> hoặc --results <file.yml>")
    if a.out and len(docs) > 1: sys.exit("--out chỉ dùng khi xuất 1 tài liệu; dùng --outdir")

    builders = {"basic-design": build_basic, "detail-design": build_detail, "unit-test-case": build_ut_case,
                "common-message": build_common_message, "api": build_api,
                "screen-flow": lambda wb, m, v, d: build_screen_flow(wb, m, v, d, None if a.check else (Path(a.out).parent if a.out else ROOT / a.outdir)),
                "erd": lambda wb, m, v, d: build_erd(wb, m, v, d, None if a.check else (Path(a.out).parent if a.out else ROOT / a.outdir)),
                "env-config": lambda wb, m, v, d: build_env_config(wb, m, v, d, a.env_example)}
    sources = {"common-message": SPECS / "messages.yml", "env-config": SPECS / "config.yml", "erd": SPECS / "db.yml",
               "api": ROOT / "api" / "openapi.yml", "screen-flow": SPECS / "basic-design.yml"}
    docs = [d for d in docs if d not in sources or sources[d].exists()]
    check_id_formats()
    for d in docs:
        wb = Workbook()
        if d == "unit-test-report":
            hist = build_ut_report(wb, meta, a.version or "", a.date, a)
            version = a.version or (yload(a.results).get("run", {}).get("version") if a.results else "") or "0"
        else:
            hist = builders[d](wb, meta, a.version or "", a.date)
            version = a.version or latest_version(hist)
        # ghi lại phiên bản thật lên bìa
        wb["Bìa"]["C11"] = version
        if a.check: continue
        out = Path(a.out) if a.out else ROOT / a.outdir / f"{meta.get('project_code') or 'PROJECT'}_{DOCS[d][1]}_v{version}.xlsx"
        if "<" in out.name: out = out.with_name(re.sub(r"<[^>]*>", "PROJECT", out.name))
        out.parent.mkdir(parents=True, exist_ok=True); wb.save(out)
        if d in ("erd", "screen-flow"):   # hình sơ đồ đi kèm, cùng tên file Excel
            tag = "_erd" if d == "erd" else "_flow"
            for ext in (".png", ".svg"):
                if (out.parent / f"{tag}{ext}").exists(): (out.parent / f"{tag}{ext}").replace(out.with_suffix(ext))
        print(f"Đã ghi {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}  ({len(wb.sheetnames)} sheet)")

    for w in dict.fromkeys(WARN): print(f"! {w}", file=sys.stderr)
    print(f"{len(set(WARN))} cảnh báo", file=sys.stderr)
    if a.strict and WARN: sys.exit(1)

if __name__ == "__main__":
    main()
