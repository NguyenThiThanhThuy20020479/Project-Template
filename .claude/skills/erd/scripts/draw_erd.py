#!/usr/bin/env python3
"""Vẽ sơ đồ ERD từ docs/specs/db.yml — chạy trên mọi máy có Python 3.

  python3 draw_erd.py docs/specs/db.yml -o build/docs/erd.png            # PNG (cần Pillow)
  python3 draw_erd.py docs/specs/db.yml --svg build/docs/erd.svg         # SVG (không cần thư viện vẽ)
  python3 draw_erd.py docs/specs/db.yml -o erd.png --group "Xác thực"    # chỉ vẽ một nhóm
  python3 draw_erd.py docs/specs/db.yml -o erd.png --tables users,orders # chỉ vẽ vài bảng

Không cần Graphviz hay trình duyệt: tự xếp bảng, tự vẽ đường quan hệ kiểu chân chim (crow's foot).
Phụ thuộc: PyYAML (đọc YAML); Pillow chỉ khi xuất PNG. Font: tự tìm DejaVu Sans / Arial / Liberation / Noto
trên Linux, Windows, macOS; chỉ định riêng bằng --font hoặc biến môi trường ERD_FONT, ERD_FONT_BOLD.

Dùng như thư viện:  import draw_erd; notes = draw_erd.draw(tables, png="erd.png", svg="erd.svg")
"""
import argparse, html, math, os, sys
from pathlib import Path

C = dict(head="#1F4E78", head_sub="#DDEBF7", border="#1F4E78", muted="#666666", key="#C00000", text="#1A1A1A",
         line="#1F4E78", group="#9DB7D5", group_text="#1F4E78", row_alt="#F4F7FB", bg="#FFFFFF")
FS, HEAD_FS, SUB_FS = 11, 12, 10
ROW_H, HEAD_H, PAD = 20, 40, 8
GAP_X, GAP_Y, MARGIN = 96, 30, 24
GROUP_PAD, GROUP_LABEL_H, GROUP_GAP = 22, 22, 36

# ---------------------------------------------------------------- font

FONT_NAMES = {
    False: ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf",
            "segoeui.ttf", "Arial Unicode.ttf", "FreeSans.ttf"],
    True: ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf",
           "segoeuib.ttf", "FreeSansBold.ttf"],
}
FONT_DIRS = ["/usr/share/fonts", "/usr/local/share/fonts", "~/.fonts", "~/.local/share/fonts",
             "C:/Windows/Fonts", os.path.expandvars("%LOCALAPPDATA%/Microsoft/Windows/Fonts"),
             "/Library/Fonts", "/System/Library/Fonts", "~/Library/Fonts"]

def find_font(bold=False):
    env = os.environ.get("ERD_FONT_BOLD" if bold else "ERD_FONT")
    if env and Path(env).is_file(): return env
    for name in FONT_NAMES[bold]:
        for d in FONT_DIRS:
            d = Path(d).expanduser()
            if not d.is_dir(): continue
            if (d / name).is_file(): return str(d / name)
            hit = next(d.rglob(name), None)
            if hit: return str(hit)
    return None

class Fonts:
    def __init__(self, scale, font=None, bold=None):
        self.scale, self.cache = scale, {}
        reg = font or find_font(False)
        self.paths = {False: reg, True: bold or find_font(True) or reg}
        self.warn = None if reg else ("không tìm thấy font TrueType (DejaVu Sans/Arial…): chữ tiếng Việt có thể mất dấu. "
                                      "Chỉ định bằng --font hoặc biến ERD_FONT")
        try:
            from PIL import ImageFont  # noqa: F401
            self.pil = True
        except ImportError:
            self.pil = False

    def get(self, size, bold=False):
        key = (size, bold)
        if key not in self.cache:
            from PIL import ImageFont
            px = max(6, int(round(size * self.scale)))
            if self.paths[bold]: f = ImageFont.truetype(self.paths[bold], px)
            else:
                try: f = ImageFont.load_default(size=px)
                except TypeError: f = ImageFont.load_default()
            self.cache[key] = f
        return self.cache[key]

    def width(self, text, size, bold=False):
        if not text: return 0
        if not self.pil: return len(text) * size * (0.64 if bold else 0.58)
        f = self.get(size, bold)
        return (f.getlength(text) if hasattr(f, "getlength") else f.getsize(text)[0]) / self.scale

# ---------------------------------------------------------------- dữ liệu

def s(v): return "" if v is None else str(v)

def relations(tables):
    """Quan hệ suy ra từ cột có fk. Trả về (rels, problems)."""
    cols = {t.get("name"): {c.get("name"): c for c in t.get("columns") or []} for t in tables}
    rels, problems = [], []
    for t in tables:
        for c in t.get("columns") or []:
            fk = c.get("fk")
            if not fk: continue
            pt, pc = fk.get("table"), fk.get("column", "id")
            if pt not in cols:
                problems.append(f"{t.get('name')}.{c.get('name')} trỏ tới bảng {pt} không có trong db.yml"); continue
            if pc not in cols[pt]: problems.append(f"{t.get('name')}.{c.get('name')} trỏ tới cột {pt}.{pc} không tồn tại")
            rels.append({"parent": pt, "pcol": pc, "child": t.get("name"), "ccol": c.get("name"),
                         "kind": "1-1" if c.get("unique") else "1-N", "optional": c.get("nullable") is not False,
                         "on_delete": fk.get("on_delete") or "", "name": fk.get("name") or f"fk_{t.get('name')}_{c.get('name')}"})
    return rels, problems

# ---------------------------------------------------------------- vẽ trừu tượng (dùng chung cho PNG và SVG)

class Canvas:
    def __init__(self): self.ops = []
    def rect(self, x, y, w, h, fill=None, outline=None, width=1.0, dash=False, radius=0):
        self.ops.append(("rect", x, y, w, h, fill, outline, width, dash, radius))
    def line(self, pts, color, width=1.4): self.ops.append(("line", pts, color, width))
    def circle(self, cx, cy, r, outline, fill, width=1.4): self.ops.append(("circle", cx, cy, r, outline, fill, width))
    def text(self, x, y, txt, size, bold=False, color="#000000", anchor="l"):
        self.ops.append(("text", x, y, txt, size, bold, color, anchor))
    def poly(self, pts, fill): self.ops.append(("poly", pts, fill))
    def image(self, path, x, y, w, h): self.ops.append(("image", str(path), x, y, w, h))   # giữ tỉ lệ, căn giữa khung

def marker(cv, x, y, sx, kind):
    """Ký hiệu đầu đường quan hệ. (x, y) nằm trên cạnh bảng; sx = +1 nếu đường đi ra bên phải, -1 nếu sang trái.
    one: ||  (đúng một) · zero_one: o| (không hoặc một) · many: o< (không hoặc nhiều)"""
    col = C["line"]
    if kind in ("one", "zero_one"): cv.line([(x + sx * 10, y - 6), (x + sx * 10, y + 6)], col)
    if kind == "one": cv.line([(x + sx * 15, y - 6), (x + sx * 15, y + 6)], col)
    if kind == "many":
        for dy in (-6, 0, 6): cv.line([(x + sx * 12, y), (x, y + dy)], col)
    if kind in ("zero_one", "many"): cv.circle(x + sx * (20 if kind == "zero_one" else 18), y, 4, col, C["bg"])

# ---------------------------------------------------------------- xếp bảng

def table_box(t, fonts, fk_cols):
    rows = []
    for c in t.get("columns") or []:
        key = " ".join(k for k in ("PK" if c.get("pk") else "", "FK" if (t.get("name"), c.get("name")) in fk_cols else "") if k)
        name = s(c.get("name")) + (" *" if c.get("nullable") is False and not c.get("pk") else "")
        typ = s(c.get("type")) + (f"({c.get('length')})" if c.get("length") else "")
        rows.append((key, name, typ, bool(c.get("pk"))))
    kw = max([fonts.width(r[0], FS - 1, True) for r in rows] + [fonts.width("PK", FS - 1, True)]) + 2 * PAD
    nw = max([fonts.width(r[1], FS, r[3]) for r in rows] + [40]) + 2 * PAD
    tw = max([fonts.width(r[2], FS - 1) for r in rows] + [30]) + 2 * PAD
    hw = max(fonts.width(s(t.get("name")), HEAD_FS, True), fonts.width(s(t.get("logical")), SUB_FS)) + 2 * PAD
    w = max(kw + nw + tw, hw); nw += w - (kw + nw + tw)
    return {"name": s(t.get("name")), "logical": s(t.get("logical")), "rows": rows, "kw": kw, "nw": nw, "tw": tw,
            "w": w, "h": HEAD_H + len(rows) * ROW_H + 4, "x": 0, "y": 0,
            "rowidx": {s(c.get("name")): i for i, c in enumerate(t.get("columns") or [])}}

def layout_group(names, boxes, rels):
    """Bảng cha bên trái, bảng con bên phải (theo tầng khoá ngoại); bảng đứng riêng xếp lưới ở cuối."""
    inside = set(names)
    edges = [(r["parent"], r["child"]) for r in rels if r["parent"] in inside and r["child"] in inside and r["parent"] != r["child"]]
    deg = {n: 0 for n in names}
    for p, c in edges: deg[p] += 1; deg[c] += 1
    linked, lonely = [n for n in names if deg[n]], [n for n in names if not deg[n]]
    level = {n: 0 for n in linked}
    for _ in range(len(linked)):
        changed = False
        for p, c in edges:
            if level[c] < level[p] + 1 < len(linked): level[c] = level[p] + 1; changed = True
        if not changed: break
    cols = []
    for n in linked:
        while len(cols) <= level[n]: cols.append([])
        cols[level[n]].append(n)
    pos = {}
    for k, col in enumerate(cols):
        if k:
            def bary(n):
                ps = [pos[p] for p, c in edges if c == n and p in pos]
                return sum(ps) / len(ps) if ps else 1e9
            col.sort(key=lambda n: (bary(n), names.index(n)))
        for i, n in enumerate(col): pos[n] = i
    if lonely:
        per = max(1, math.ceil(math.sqrt(len(lonely))))
        cols += [lonely[i:i + per] for i in range(0, len(lonely), per)]
    if not cols: return 0, 0
    col_w = [max(boxes[n]["w"] for n in col) for col in cols]
    col_h = [sum(boxes[n]["h"] for n in col) + GAP_Y * (len(col) - 1) for col in cols]
    H, x = max(col_h), 0
    for col, w, h in zip(cols, col_w, col_h):
        y = (H - h) / 2
        for n in col: boxes[n]["x"], boxes[n]["y"] = x, y; y += boxes[n]["h"] + GAP_Y
        x += w + GAP_X
    return x - GAP_X, H

def paint(tables, rels, fonts):
    cv = Canvas()
    fk_cols = {(r["child"], r["ccol"]) for r in rels}
    boxes = {s(t.get("name")): table_box(t, fonts, fk_cols) for t in tables}
    groups = {}
    for t in tables: groups.setdefault(s(t.get("group")), []).append(s(t.get("name")))
    y, right = MARGIN, MARGIN
    group_rects = []
    for g, names in groups.items():
        W, H = layout_group(names, boxes, rels)
        if g:
            ox, oy = MARGIN + GROUP_PAD, y + GROUP_LABEL_H + GROUP_PAD
            gw, gh = W + 2 * GROUP_PAD, H + GROUP_LABEL_H + 2 * GROUP_PAD
            group_rects.append((MARGIN, y, gw, gh, g)); y += gh + GROUP_GAP; right = max(right, MARGIN + gw)
        else:
            ox, oy = MARGIN, y; y += H + GROUP_GAP; right = max(right, MARGIN + W)
        for n in names: boxes[n]["x"] += ox; boxes[n]["y"] += oy

    for gx, gy, gw, gh, g in group_rects:
        cv.rect(gx, gy, gw, gh, outline=C["group"], width=1.2, dash=True, radius=10)
        cv.text(gx + 12, gy + 14, g, SUB_FS + 1, True, C["group_text"])

    # đường quan hệ (vẽ trước bảng); ký hiệu đầu đường vẽ sau cùng
    # 1) tính tuyến cơ bản; 2) đường dọc chung một khe được chia làn để không chồng nhau
    routes = []
    for r in rels:
        P, Q = boxes[r["parent"]], boxes[r["child"]]
        py = P["y"] + HEAD_H + P["rowidx"].get(r["pcol"], 0) * ROW_H + ROW_H / 2
        qy = Q["y"] + HEAD_H + Q["rowidx"].get(r["ccol"], 0) * ROW_H + ROW_H / 2
        if r["parent"] != r["child"] and Q["x"] >= P["x"] + P["w"] + 40:      # con bên phải
            lo, hi = P["x"] + P["w"], Q["x"]; x0, x1, ps, qs, loop = lo, hi, 1, -1, False
        elif r["parent"] != r["child"] and P["x"] >= Q["x"] + Q["w"] + 40:    # con bên trái
            lo, hi = Q["x"] + Q["w"], P["x"]; x0, x1, ps, qs, loop = hi, lo, -1, 1, False
        else:                                                                 # cùng cột / tự tham chiếu: vòng bên phải
            lo = max(P["x"] + P["w"], Q["x"] + Q["w"]); hi = lo + 2 * GAP_X / 3
            x0, x1, ps, qs, loop = P["x"] + P["w"], Q["x"] + Q["w"], 1, 1, True
        routes.append(dict(r=r, py=py, qy=qy, lo=lo, hi=hi, x0=x0, x1=x1, ps=ps, qs=qs, loop=loop))
    lanes = {}
    for rt in routes: lanes.setdefault((round(rt["lo"]), round(rt["hi"])), []).append(rt)
    for (lo, hi), group in lanes.items():
        group.sort(key=lambda rt: (min(rt["py"], rt["qy"]), max(rt["py"], rt["qy"])))
        n = len(group)
        if group[0]["loop"]:
            for j, rt in enumerate(group): rt["mx"] = lo + 28 + j * 9
        else:
            step = min(10, max(4, (hi - lo - 60) / max(n, 1)))
            for j, rt in enumerate(group): rt["mx"] = (lo + hi) / 2 + (j - (n - 1) / 2) * step

    # đường dọc của các khe khác nhau có thể trùng x: dịch dần cho tới khi cách ≥ 7px với đoạn dọc đã đặt
    placed = []
    for rt in sorted(routes, key=lambda rt: abs(rt["qy"] - rt["py"]), reverse=True):
        y0, y1 = sorted((rt["py"], rt["qy"]))
        for _ in range(12):
            clash = [x for x, a, b in placed if abs(x - rt["mx"]) < 7 and a < y1 + 4 and y0 - 4 < b]
            if not clash: break
            step = 8 if rt["loop"] or rt["ps"] == 1 else -8
            rt["mx"] += step if (rt["hi"] - rt["mx"] > 24 or rt["loop"]) else -step
        placed.append((rt["mx"], y0, y1))

    marks, loop_right = [], right
    for rt in routes:
        r = rt["r"]
        pts = [(rt["x0"], rt["py"]), (rt["mx"], rt["py"]), (rt["mx"], rt["qy"]), (rt["x1"], rt["qy"])]
        loop_right = max(loop_right, rt["mx"])
        cv.line(pts, C["line"])
        marks.append((rt["x0"], rt["py"], rt["ps"], "zero_one" if r["optional"] else "one"))
        marks.append((rt["x1"], rt["qy"], rt["qs"], "zero_one" if r["kind"] == "1-1" else "many"))

    for b in boxes.values():
        x, y, w = b["x"], b["y"], b["w"]
        cv.rect(x, y, w, b["h"], fill=C["bg"], outline=C["border"], width=1.2)
        cv.rect(x, y, w, HEAD_H, fill=C["head"])
        cv.text(x + w / 2, y + 14, b["name"], HEAD_FS, True, "#FFFFFF", "c")
        cv.text(x + w / 2, y + 29, b["logical"], SUB_FS, False, C["head_sub"], "c")
        for i, (key, name, typ, pk) in enumerate(b["rows"]):
            ry = y + HEAD_H + i * ROW_H
            if i % 2: cv.rect(x + 1, ry, w - 2, ROW_H, fill=C["row_alt"])
            cy = ry + ROW_H / 2
            if key: cv.text(x + PAD, cy, key, FS - 1, True, C["key"])
            cv.text(x + b["kw"] + PAD, cy, name, FS, pk, C["text"])
            cv.text(x + b["kw"] + b["nw"] + PAD, cy, typ, FS - 1, False, C["muted"])
        cv.rect(x, y, w, b["h"], outline=C["border"], width=1.2)
    for m in marks: marker(cv, *m)

    # chú giải
    ly = y + 6 if not boxes else max(b["y"] + b["h"] for b in boxes.values()) + 30
    if group_rects: ly = max(ly, max(gy + gh for _, gy, _, gh, _ in group_rects) + 24)
    lx = MARGIN
    cv.text(lx, ly, "PK khoá chính · FK khoá ngoại · * bắt buộc (NOT NULL)", FS - 1, False, C["muted"]); ly += 20
    for kind, label in (("one", "đúng một"), ("zero_one", "không hoặc một"), ("many", "không hoặc nhiều")):
        cv.line([(lx, ly), (lx + 44, ly)], C["line"]); marker(cv, lx + 44, ly, -1, kind)
        cv.text(lx + 54, ly, label, FS - 1, False, C["muted"]); lx += 54 + fonts.width(label, FS - 1) + 28
    if not boxes: cv.text(MARGIN, MARGIN, "(chưa có bảng)", FS, False, C["muted"])
    W = max(loop_right, lx) + MARGIN + 10
    return cv, W, ly + 20

# ---------------------------------------------------------------- xuất PNG / SVG

def to_png(cv, W, H, fonts, path):
    from PIL import Image, ImageDraw
    k = fonts.scale
    img = Image.new("RGB", (int(W * k), int(H * k)), C["bg"]); d = ImageDraw.Draw(img)
    for op in cv.ops:
        if op[0] == "rect":
            _, x, y, w, h, fill, outline, width, dash, radius = op
            box = [x * k, y * k, (x + w) * k, (y + h) * k]; lw = max(1, round(width * k))
            if dash:
                seg = 6 * k
                for (x0, y0, x1, y1) in ((box[0], box[1], box[2], box[1]), (box[2], box[1], box[2], box[3]),
                                         (box[2], box[3], box[0], box[3]), (box[0], box[3], box[0], box[1])):
                    L = math.hypot(x1 - x0, y1 - y0); n = int(L // seg)
                    for j in range(0, n, 2):
                        t0, t1 = j * seg / L, min(1, (j + 1) * seg / L)
                        d.line([x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0, x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1], fill=outline, width=lw)
            elif radius: d.rounded_rectangle(box, radius * k, fill=fill, outline=outline, width=lw if outline else 0)
            else: d.rectangle(box, fill=fill, outline=outline, width=lw if outline else 0)
        elif op[0] == "line":
            _, pts, color, width = op
            d.line([(px * k, py * k) for px, py in pts], fill=color, width=max(1, round(width * k)), joint="curve")
        elif op[0] == "circle":
            _, cx, cy, r, outline, fill, width = op
            d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=fill, outline=outline, width=max(1, round(width * k)))
        elif op[0] == "poly":
            d.polygon([(px * k, py * k) for px, py in op[1]], fill=op[2])
        elif op[0] == "image":
            _, src, x, y, w, h = op
            try:
                im = Image.open(src).convert("RGB"); im.thumbnail((int(w * k), int(h * k)))
                img.paste(im, (int(x * k + (w * k - im.width) / 2), int(y * k + (h * k - im.height) / 2)))
            except Exception: pass
        elif op[0] == "text":
            _, x, y, txt, size, bold, color, anchor = op
            f = fonts.get(size, bold)
            try: d.text((x * k, y * k), txt, font=f, fill=color, anchor="mm" if anchor == "c" else "lm")
            except (ValueError, TypeError):
                bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
                d.text((x * k - (tw / 2 if anchor == "c" else 0), y * k - th / 2), txt, font=f, fill=color)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path, dpi=(96 * k, 96 * k))

def to_svg(cv, W, H, path):
    e = lambda v: html.escape(str(v))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" '
           'font-family="DejaVu Sans, Arial, Helvetica, sans-serif">', f'<rect width="100%" height="100%" fill="{C["bg"]}"/>']
    for op in cv.ops:
        if op[0] == "rect":
            _, x, y, w, h, fill, outline, width, dash, radius = op
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill or "none"}" '
                       f'stroke="{outline or "none"}" stroke-width="{width}"' + (' stroke-dasharray="6 6"' if dash else "") + "/>")
        elif op[0] == "line":
            _, pts, color, width = op
            out.append(f'<polyline points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
        elif op[0] == "circle":
            _, cx, cy, r, outline, fill, width = op
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{outline}" stroke-width="{width}"/>')
        elif op[0] == "poly":
            out.append(f'<polygon points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in op[1])}" fill="{op[2]}"/>')
        elif op[0] == "image":
            import base64
            _, src, x, y, w, h = op
            try: data = base64.b64encode(Path(src).read_bytes()).decode()
            except OSError: continue
            mime = "image/jpeg" if src.lower().endswith((".jpg", ".jpeg")) else "image/png"
            out.append(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid meet" href="data:{mime};base64,{data}"/>')
        elif op[0] == "text":
            _, x, y, txt, size, bold, color, anchor = op
            out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" dominant-baseline="central"'
                       + (' text-anchor="middle"' if anchor == "c" else "") + (' font-weight="bold"' if bold else "") + f">{e(txt)}</text>")
    out.append("</svg>")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(out), encoding="utf-8")

def draw(tables, png=None, svg=None, scale=2.0, font=None, font_bold=None):
    """Vẽ ERD. Trả về danh sách ghi chú/cảnh báo (rỗng = ổn)."""
    fonts = Fonts(scale, font, font_bold)
    rels, notes = relations(tables)
    names = {s(t.get("name")) for t in tables}
    rels = [r for r in rels if r["parent"] in names and r["child"] in names]
    cv, W, H = paint(tables, rels, fonts)
    if png:
        if fonts.pil:
            to_png(cv, W, H, fonts, png)
            if fonts.warn: notes.append(fonts.warn)
        else: notes.append("thiếu Pillow nên không xuất được PNG (pip install pillow); SVG vẫn xuất được")
    if svg: to_svg(cv, W, H, svg)
    return notes

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", nargs="?", default="docs/specs/db.yml")
    ap.add_argument("-o", "--png", help="file PNG")
    ap.add_argument("--svg", help="file SVG")
    ap.add_argument("--group", help="chỉ vẽ các bảng thuộc nhóm này (trường group)")
    ap.add_argument("--tables", help="chỉ vẽ các bảng này, phân cách bằng dấu phẩy")
    ap.add_argument("--scale", type=float, default=2.0, help="độ nét PNG (mặc định 2)")
    ap.add_argument("--font"); ap.add_argument("--font-bold")
    a = ap.parse_args()
    if not (a.png or a.svg): ap.error("cần -o file.png và/hoặc --svg file.svg")
    try: import yaml
    except ImportError: sys.exit("Thiếu PyYAML: pip install pyyaml")
    tables = (yaml.safe_load(Path(a.source).read_text(encoding="utf-8")) or {}).get("tables") or []
    if a.group: tables = [t for t in tables if s(t.get("group")) == a.group]
    if a.tables:
        keep = {x.strip() for x in a.tables.split(",")}; tables = [t for t in tables if t.get("name") in keep]
    notes = draw(tables, a.png, a.svg, a.scale, a.font, a.font_bold)
    for n in notes: print(f"! {n}", file=sys.stderr)
    for f in (a.png, a.svg):
        if f and Path(f).exists(): print(f"Đã ghi {f}")

if __name__ == "__main__":
    main()
