#!/usr/bin/env python3
"""Vẽ sơ đồ màn hình (screen flow) từ docs/specs/basic-design.yml — chạy trên mọi máy có Python 3.

  python3 scripts/office/draw_screenflow.py -o build/docs/screenflow.png [--svg build/docs/screenflow.svg]
  python3 scripts/office/draw_screenflow.py --group "Sau đăng nhập" -o ...   # chỉ một nhóm màn hình

Mỗi màn hình là một khung: mã + tên, ảnh thu nhỏ (design/screenshots/SCR-NNN*.png nếu có), đối tượng dùng.
Mũi tên = transitions (nhãn: sự kiện [điều kiện]). Màn hình bắt đầu (entry: true, hoặc không có mũi tên vào)
có chấm tròn "Bắt đầu". Mũi tên quay lại màn hình trước đi dưới đáy sơ đồ.
Dùng chung bộ vẽ của skill erd (.claude/skills/erd/scripts/draw_erd.py): PNG cần Pillow, SVG không cần.
"""
import argparse, sys, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "erd" / "scripts"))
import draw_erd as D  # noqa: E402

NODE_W, HEAD_H, THUMB_H, FOOT_H, PAD = 230, 42, 130, 24, 10
GAP_Y, MARGIN, LANE = 46, 30, 14
PALETTE = ["#1F4E78", "#2E7D6B", "#7A4E9C", "#A0522D", "#3B6EA8", "#6B7B2E"]

def s(v): return "" if v is None else str(v)

SHOTS = ROOT / "design" / "screenshots"

def screenshot(sid):
    d = SHOTS
    return next(iter(sorted(d.glob(f"{sid}*.png")) + sorted(d.glob(f"{sid}*.jpg"))), None) if d.is_dir() else None

def load(source):
    import yaml
    src = yaml.safe_load(Path(source).read_text(encoding="utf-8")) or {}
    return src.get("screens") or [], src.get("transitions") or []

def draw(screens, transitions, png=None, svg=None, scale=2.0, group=None):
    """Trả về danh sách ghi chú/cảnh báo."""
    fonts = D.Fonts(scale); notes = []
    if group:
        screens = [x for x in screens if s(x.get("group")) == group]
        keep = {x.get("id") for x in screens}
        transitions = [t for t in transitions if t.get("from") in keep or t.get("to") in keep]
    nodes = {s(x.get("id")): x for x in screens}
    for t in transitions:                                   # màn hình được nhắc tới nhưng chưa định nghĩa
        for k in ("from", "to"):
            sid = s(t.get(k))
            if sid and sid not in nodes:
                nodes[sid] = {"id": sid, "name": "(chưa định nghĩa)", "_missing": True}
                notes.append(f"chuyển màn hình tham chiếu {sid} chưa có trong screens")
    order = list(nodes)

    # gộp nhiều chuyển cùng cặp màn hình thành một mũi tên nhiều nhãn
    edges = {}
    for t in transitions:
        a, b = s(t.get("from")), s(t.get("to"))
        if not (a and b): continue
        lab = s(t.get("trigger")) + (f" [{t.get('condition')}]" if t.get("condition") else "")
        edges.setdefault((a, b), []).append(lab)

    # tầng: BFS từ màn hình bắt đầu
    incoming = {b for (a, b) in edges if a != b}
    entries = [n for n in order if nodes[n].get("entry")] or [n for n in order if n not in incoming] or order[:1]
    level, queue = {n: 0 for n in entries}, list(entries)
    while queue:
        a = queue.pop(0)
        for (x, b) in edges:
            if x == a and b not in level: level[b] = level[a] + 1; queue.append(b)
    nxt = max(level.values(), default=-1) + 1
    for n in order:
        if n not in level: level[n] = nxt
    cols = {}
    for n in order: cols.setdefault(level[n], []).append(n)
    pos = {}
    for k in sorted(cols):
        if k:
            def bary(n):
                ps = [pos[a] for (a, b) in edges if b == n and a in pos and level[a] < k]
                return sum(ps) / len(ps) if ps else 1e9
            cols[k].sort(key=lambda n: (bary(n), order.index(n)))
        for i, n in enumerate(cols[k]): pos[n] = i

    # khe giữa các cột đủ rộng cho nhãn
    def wrap(lab): return textwrap.wrap(lab, 26) or [""]
    lab_w = max([fonts.width(line, 9) for labs in edges.values() for lab in labs for line in wrap(lab)] + [60])
    gap_x = min(max(110, lab_w + 50), 260)
    node_h = HEAD_H + PAD + THUMB_H + PAD + FOOT_H
    col_h = {k: len(v) * node_h + (len(v) - 1) * GAP_Y for k, v in cols.items()}
    H0 = max(col_h.values(), default=0)
    start_w = 60
    box = {}
    for k in sorted(cols):
        x = MARGIN + start_w + k * (NODE_W + gap_x)
        y = MARGIN + 30 + (H0 - col_h[k]) / 2
        for n in cols[k]:
            box[n] = {"x": x, "y": y, "w": NODE_W, "h": node_h}; y += node_h + GAP_Y
    groups = list(dict.fromkeys(s(nodes[n].get("group")) for n in order if nodes[n].get("group")))
    gcolor = {g: PALETTE[i % len(PALETTE)] for i, g in enumerate(groups)}

    cv = D.Canvas(); line = D.C["line"]
    bottom = max((b["y"] + b["h"] for b in box.values()), default=MARGIN)
    back_lanes, fwd_slots, label_ops = 0, {}, []

    def arrow(x, y, dx, dy):                                  # mũi tên tam giác chạm (x, y), hướng (dx, dy)
        px, py = -dy, dx
        cv.poly([(x, y), (x - dx * 9 + px * 4.5, y - dy * 9 + py * 4.5), (x - dx * 9 - px * 4.5, y - dy * 9 - py * 4.5)], line)

    def label(x, y, labs, anchor="l"):
        lines = [l for lab in labs for l in wrap(lab)]
        w = max(fonts.width(l, 9) for l in lines) + 8; h = 13 * len(lines) + 4
        x0 = x - w / 2 if anchor == "c" else (x - w if anchor == "r" else x)
        label_ops.append((x0, y - h / 2, w, h, lines))

    cy = lambda n: box[n]["y"] + box[n]["h"] / 2
    fwd = [(a, b) for (a, b) in edges if a != b and level[b] > level[a]]
    back = [(a, b) for (a, b) in edges if a != b and level[b] <= level[a]]
    # cổng ra/vào ở nửa trên khung (đi tới) theo thứ tự cao-thấp của đầu bên kia → các đường không cắt nhau
    out_i, in_i = {}, {}
    for n in order:
        for i, e in enumerate(sorted([e for e in fwd if e[0] == n], key=lambda e: cy(e[1])) ): out_i[e] = i
        for i, e in enumerate(sorted([e for e in fwd if e[1] == n], key=lambda e: cy(e[0])) ): in_i[e] = i
    lane_fwd, lane_gap = {}, {}

    for (a, b) in [e for e in edges if e[0] == e[1]]:          # tự chuyển về chính nó: vòng trên đỉnh
        A, labs = box[a], edges[(a, b)]
        x0, x1, yt = A["x"] + A["w"] - 60, A["x"] + A["w"] - 20, A["y"] - 22
        cv.line([(x0, A["y"]), (x0, yt), (x1, yt), (x1, A["y"])], line); arrow(x1, A["y"], 0, 1)
        label(x1 + 6, yt, labs)

    for e in sorted(fwd, key=lambda e: (level[e[0]], box[e[0]]["y"] + out_i[e] * 16)):   # đi tới: sang phải
        (a, b), labs = e, edges[e]
        A, B = box[a], box[b]
        ya = A["y"] + HEAD_H + 26 + out_i[e] * 16
        yb = B["y"] + HEAD_H + 26 + in_i[e] * 16
        k = level[a]; j = lane_fwd.get(k, 0); lane_fwd[k] = j + 1
        mx = A["x"] + A["w"] + 20 + j * 8
        cv.line([(A["x"] + A["w"], ya), (mx, ya), (mx, yb), (B["x"], yb)], line); arrow(B["x"], yb, 1, 0)
        label(mx + 8, yb - 14 - 6.5 * (len(labs) - 1), labs)

    # quay lại / cùng cột: ra cạnh trái (nửa dưới khung), đi dọc trong khe, vào cạnh phải (hoặc trái nếu cùng cột)
    for e in back:
        (a, b), labs = e, edges[e]
        A, B = box[a], box[b]
        g = lane_gap.get(("L", level[a]), 0); lane_gap[("L", level[a])] = g + 1
        ya = A["y"] + A["h"] - 18 - g * 12
        x1 = A["x"] - 14 - g * 8
        if level[b] == level[a]:                              # cùng cột: vòng qua khe bên trái
            yb = B["y"] + B["h"] - 18 - g * 12
            cv.line([(A["x"], ya), (x1, ya), (x1, yb), (B["x"], yb)], line); arrow(B["x"], yb, 1, 0)
            label(x1 - 8, (ya + yb) / 2, labs, "r")
            continue
        h = lane_gap.get(("R", level[b]), 0); lane_gap[("R", level[b])] = h + 1
        yb = B["y"] + B["h"] - 18 - h * 12
        if level[a] - level[b] == 1:                          # cột liền kề: đi dọc trong khe giữa hai cột
            cv.line([(A["x"], ya), (x1, ya), (x1, yb), (B["x"] + B["w"], yb)], line); arrow(B["x"] + B["w"], yb, -1, 0)
            label(B["x"] + B["w"] + 8, yb + 12 + 6.5 * (len(labs) - 1), labs)
            continue
        back_lanes += 1                                       # xa hơn: đi dưới đáy sơ đồ
        yl = bottom + 22 + back_lanes * (LANE + 14)
        x2 = B["x"] + B["w"] + 30 + h * 8
        cv.line([(A["x"], ya), (x1, ya), (x1, yl), (x2, yl), (x2, yb), (B["x"] + B["w"], yb)], line)
        arrow(B["x"] + B["w"], yb, -1, 0)
        label((x1 + x2) / 2, yl, labs, "c")

    for n in order:
        X, x = box[n], nodes[n]
        missing = x.get("_missing")
        color = "#8C8C8C" if missing else gcolor.get(s(x.get("group")), D.C["head"])
        cv.rect(X["x"], X["y"], X["w"], X["h"], fill=D.C["bg"], outline=color, width=1.4, dash=bool(missing))
        if not missing: cv.rect(X["x"], X["y"], X["w"], HEAD_H, fill=color)
        tc = color if missing else "#FFFFFF"
        cv.text(X["x"] + X["w"] / 2, X["y"] + 14, n, 12, True, tc, "c")
        cv.text(X["x"] + X["w"] / 2, X["y"] + 30, s(x.get("name"))[:34], 10, False, tc if missing else "#EAF1F8", "c")
        tx, ty, tw = X["x"] + PAD, X["y"] + HEAD_H + PAD, X["w"] - 2 * PAD
        shot = None if missing else screenshot(n)
        if shot: cv.rect(tx, ty, tw, THUMB_H, fill="#FAFAFA", outline="#D0D7E1", width=1); cv.image(shot, tx + 1, ty + 1, tw - 2, THUMB_H - 2)
        else:
            cv.rect(tx, ty, tw, THUMB_H, fill="#F2F4F7", outline="#D0D7E1", width=1, dash=True)
            cv.text(tx + tw / 2, ty + THUMB_H / 2, "(chưa có ảnh)" if not missing else "", 9, False, D.C["muted"], "c")
        cv.text(X["x"] + X["w"] / 2, ty + THUMB_H + PAD + FOOT_H / 2 - 2, s(x.get("role"))[:40], 9, False, D.C["muted"], "c")
        if n in entries:
            cx, cy = X["x"] - 38, X["y"] + HEAD_H / 2
            cv.circle(cx, cy, 7, line, line); cv.line([(cx + 7, cy), (X["x"], cy)], line); arrow(X["x"], cy, 1, 0)
            cv.text(cx, cy - 16, "Bắt đầu", 8, False, D.C["muted"], "c")

    placed = []                                               # nhãn chồng nhau → đẩy xuống dưới
    for k, (x0, y0, w, h, lines) in enumerate(label_ops):
        for _ in range(20):
            hit = [(px, py, pw, ph) for px, py, pw, ph in placed if x0 < px + pw and px < x0 + w and y0 < py + ph + 2 and py < y0 + h + 2]
            if not hit: break
            y0 = max(py + ph for _, py, _, ph in hit) + 3
        placed.append((x0, y0, w, h)); label_ops[k] = (x0, y0, w, h, lines)
    for x0, y0, w, h, lines in label_ops:                     # nhãn vẽ sau cùng, nền trắng
        cv.rect(x0, y0, w, h, fill="#FFFFFF", outline="#D0D7E1", width=0.8)
        for i, l in enumerate(lines): cv.text(x0 + 4, y0 + 2 + 6.5 + i * 13, l, 9, False, D.C["text"])

    # chú giải
    ly = bottom + 22 + back_lanes * (LANE + 14) + 34
    lx = MARGIN
    for g in groups:
        cv.rect(lx, ly - 6, 14, 12, fill=gcolor[g]); cv.text(lx + 20, ly, g, 9, False, D.C["muted"]); lx += 40 + fonts.width(g, 9)
    cv.text(lx, ly, "Khung nét đứt: màn hình chưa định nghĩa · Mũi tên dưới đáy: quay lại màn hình trước", 9, False, D.C["muted"])
    W = max([b["x"] + b["w"] for b in box.values()] + [lx + fonts.width("Khung nét đứt: màn hình chưa định nghĩa · Mũi tên dưới đáy: quay lại màn hình trước", 9)]) + MARGIN + gap_x / 2
    if not nodes: cv.text(MARGIN, MARGIN, "(chưa có màn hình)", 11, False, D.C["muted"])
    Ht = ly + 24
    if png:
        if fonts.pil: D.to_png(cv, W, Ht, fonts, png)
        else: notes.append("thiếu Pillow nên không xuất được PNG (pip install pillow); SVG vẫn xuất được")
    if svg: D.to_svg(cv, W, Ht, svg)
    if fonts.warn: notes.append(fonts.warn)
    return notes

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", nargs="?", default=str(ROOT / "docs" / "specs" / "basic-design.yml"))
    ap.add_argument("-o", "--png"); ap.add_argument("--svg"); ap.add_argument("--group")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--shots", help="thư mục ảnh chụp màn hình (mặc định design/screenshots)")
    a = ap.parse_args()
    global SHOTS
    if a.shots: SHOTS = Path(a.shots)
    if not (a.png or a.svg): ap.error("cần -o file.png và/hoặc --svg file.svg")
    screens, transitions = load(a.source)
    for n in draw(screens, transitions, a.png, a.svg, a.scale, a.group): print(f"! {n}", file=sys.stderr)
    for f in (a.png, a.svg):
        if f and Path(f).exists(): print(f"Đã ghi {f}")

if __name__ == "__main__":
    main()
