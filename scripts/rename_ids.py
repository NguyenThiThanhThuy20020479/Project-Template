#!/usr/bin/env python3
"""Đổi mã định danh hàng loạt trên toàn repo: tài liệu, nguồn Excel, API, code, test, tên file.
Mặc định CHẠY THỬ (chỉ in ra sẽ đổi gì); thêm --write mới ghi.

  # 1. Lập bảng ánh xạ từ mọi mã đang có của một loại (theo pattern hiện tại trong docs/id-scheme.yml)
  python3 scripts/rename_ids.py plan --kind REQ --to 'FR-{n:04d}' -o docs/id-renames/2026-12-13-req.yml
      # {n} = số cuối của mã cũ; các nhóm có tên trong pattern cũng dùng được, vd. MSG: '{type}-{n:04d}'
      # Sửa tay file ánh xạ nếu cần (vd. đánh số lại theo nhóm), rồi:
  # 2. Chạy thử, rồi áp dụng
  python3 scripts/rename_ids.py apply docs/id-renames/2026-12-13-req.yml
  python3 scripts/rename_ids.py apply docs/id-renames/2026-12-13-req.yml --write
  # Đổi lẻ vài mã, không cần file ánh xạ:
  python3 scripts/rename_ids.py apply --map MSG-E101=MSG-E201 --map MSG-E102=MSG-E202 [--write]

Đổi được:
  - mã đứng riêng (REQ-001, không đụng REQ-0010 hay XREQ-001), cả dạng viết liền trong tên test (test_REQ001_…)
  - tên file / thư mục chứa mã (REQ-001-dang-nhap.md, design/screenshots/SCR-001-*.png) — dùng git mv
  - đổi chéo (A→B, B→A) trong một lần
Không đụng: các đường dẫn trong rename.exclude của docs/id-scheme.yml (releases/, CHANGELOG, ADR…) và --exclude;
mã cũ còn ở đó được liệt kê ra. Lịch sử Git không bị sửa.
"""
import argparse, fnmatch, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids

ROOT = ids.ROOT
SKIP_DIRS = {".git", "node_modules", "build", "target", "__pycache__", ".idea", ".vscode"}
MAX_SIZE = 2_000_000


# ------------------------------------------------------------ danh sách file

def repo_files():
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
        files = sorted({f for f in out.split("\0") if f and (ROOT / f).is_file()})
        tracked = set(subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                                     check=True).stdout.decode("utf-8").split("\0"))
        return files, tracked
    except Exception:
        files = []
        for d, dirs, names in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            files += [Path(d, n).relative_to(ROOT).as_posix() for n in names]
        return sorted(files), set()

def excluded(path, excl):
    """e là thư mục ('releases/'), file, hoặc mẫu glob ('*_TEMPLATE.md' khớp ở mọi thư mục)."""
    return any(fnmatch.fnmatch(path, e) or fnmatch.fnmatch(path.rsplit("/", 1)[-1], e) if any(c in e for c in "*?[")
               else path == e.rstrip("/") or path.startswith(e.rstrip("/") + "/") for e in excl)

def read_text(path):
    p = ROOT / path
    if p.stat().st_size > MAX_SIZE: return None
    try: return p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError): return None


# ------------------------------------------------------------ ánh xạ

def boundary_rx(old_ids, loose=False):
    """Một regex khớp mọi mã cũ, có ranh giới. Mã chứa '_' (biến môi trường) thì '_' cũng là ranh giới."""
    alts = sorted(old_ids, key=len, reverse=True)
    if not alts: return None
    ch = "A-Za-z0-9" + ("_" if any("_" in o for o in alts) else "")
    before = "A-Z0-9" if loose else ch
    return re.compile(rf"(?<![{before}])(?:{'|'.join(map(re.escape, alts))})(?![{ch}])")

def build_mapping(pairs):
    """pairs: {cũ: mới} → (strict {cũ: mới}, loose {CŨVIẾTLIỀN: MỚIVIẾTLIỀN})"""
    S = ids.load()
    loose = {}
    for o, n in pairs.items():
        # xét cả mã cũ lẫn mã mới: khi đã sửa pattern sang dạng mới, mã cũ không còn khớp loại nào
        kinds = [k for k in (S.kind_of(o), S.kind_of(n)) if k]
        if any(S.kinds[k].get("loose") for k in kinds):
            co, cn = re.sub(r"[-_]", "", o), re.sub(r"[-_]", "", n)
            if co != o: loose[co] = cn
    return pairs, loose

def substitute(text, strict, loose, srx, lrx, counts):
    def f(m, table):
        counts[m.group(0)] = counts.get(m.group(0), 0) + 1
        return table[m.group(0)]
    if srx: text = srx.sub(lambda m: f(m, strict), text)
    if lrx: text = lrx.sub(lambda m: f(m, loose), text)
    return text

def read_map_file(path):
    d = ids.load_yaml(path)
    m = d.get("renames") if isinstance(d, dict) and "renames" in d else d
    if not isinstance(m, dict): sys.exit(f"{path}: cần dạng 'renames:' rồi từng dòng 'MÃ-CŨ: MÃ-MỚI'")
    return {str(k): str(v) for k, v in m.items()}


# ------------------------------------------------------------ plan

def cmd_plan(a):
    S = ids.load()
    if a.kind not in S.kinds: sys.exit(f"Không có loại mã {a.kind} trong docs/id-scheme.yml ({', '.join(S.kinds)})")
    files, _ = repo_files()
    excl = S.exclude + (a.exclude or [])
    found = set()
    for f in files:
        if excluded(f, excl): continue
        found.update(x for part in f.split("/") for x in S.find(a.kind, part))
        t = read_text(f)
        if t: found.update(S.find(a.kind, t))
    if a.kind == "ENV":  # mọi chữ hoa đều "khớp" biến môi trường → chỉ lấy biến đã khai báo
        cfg = ROOT / "docs/specs/config.yml"
        keys = {str(p.get("key")) for g in (ids.load_yaml(cfg).get("groups") or []) for p in (g.get("params") or [])} if cfg.exists() else set()
        found &= keys
    def num_key(x):
        m = re.findall(r"\d+", x); return (int(m[-1]) if m else -1, x)
    lines, news = [], {}
    for old in sorted(found, key=num_key):
        m = S.match(a.kind, old); nums = re.findall(r"\d+", old)
        fields = {**(m.groupdict() if m else {}), "n": int(nums[-1]) if nums else 0, "id": old}
        try: new = a.to.format(**fields)
        except (KeyError, ValueError) as e: sys.exit(f"--to '{a.to}': {e} (dùng được: {', '.join(fields)})")
        news.setdefault(new, []).append(old)
        lines.append(f"  {old}: {new}")
    dup = {n: o for n, o in news.items() if len(o) > 1}
    head = [f"# Bảng ánh xạ mã {a.kind} — tạo bởi: rename_ids.py plan --kind {a.kind} --to '{a.to}'",
            "# Sửa tay nếu cần, rồi: python3 scripts/rename_ids.py apply <file này> [--write]",
            "# Giữ file này trong Git (và nêu trong ADR) để tra mã cũ ↔ mã mới về sau.", "renames:"]
    out = "\n".join(head + lines) + "\n"
    if a.output:
        Path(a.output).parent.mkdir(parents=True, exist_ok=True); Path(a.output).write_text(out, encoding="utf-8")
        print(f"Đã ghi {a.output}: {len(lines)} mã {a.kind}")
    else:
        print(out, end="")
    for n, o in dup.items(): print(f"✗ {', '.join(o)} cùng đổi thành {n}", file=sys.stderr)
    return 1 if dup else 0


# ------------------------------------------------------------ apply

def cmd_apply(a):
    S = ids.load()
    pairs = read_map_file(a.mapfile) if a.mapfile else {}
    for m in a.map or []:
        if "=" not in m: sys.exit(f"--map cần dạng CŨ=MỚI: {m}")
        o, n = m.split("=", 1); pairs[o.strip()] = n.strip()
    pairs = {o: n for o, n in pairs.items() if o != n}
    if not pairs: sys.exit("Không có mã nào cần đổi (cho file ánh xạ hoặc --map CŨ=MỚI)")

    strict, loose = build_mapping(pairs)
    srx, lrx = boundary_rx(strict), boundary_rx(loose, loose=True)
    files, tracked = repo_files()
    excl = S.exclude + (a.exclude or []) + ([Path(a.mapfile).resolve().relative_to(ROOT).as_posix()]
                                           if a.mapfile and Path(a.mapfile).resolve().is_relative_to(ROOT) else [])

    errors, notes = [], []
    # kiểm tra bảng ánh xạ
    rev = {}
    for o, n in pairs.items(): rev.setdefault(n, []).append(o)
    errors += [f"{', '.join(o)} cùng đổi thành {n}" for n, o in rev.items() if len(o) > 1]
    for o, n in pairs.items():
        ko, kn = S.kind_of(o), S.kind_of(n)
        if not kn: notes.append(f"mã mới {n} chưa khớp loại nào trong docs/id-scheme.yml — nhớ sửa pattern")
        elif ko and kn != ko: notes.append(f"{o} ({ko}) → {n} được nhận là loại {kn}")
    # quét
    counts, changes, renames, leftover = {}, {}, [], {}
    existing_ids = set()
    for f in files:
        if excluded(f, excl):
            t = read_text(f) if not f.startswith("releases/") else None
            if t and srx and (hits := srx.findall(t)): leftover[f] = len(hits)
            continue
        t = read_text(f)
        if t is not None:
            c = {}
            new = substitute(t, strict, loose, srx, lrx, c)
            if new != t: changes[f] = (new, sum(c.values()))
            for k, v in c.items(): counts[k] = counts.get(k, 0) + v
            existing_ids.update(x for x in rev if re.search(rf"(?<![A-Za-z0-9]){re.escape(x)}(?![A-Za-z0-9])", t))
        newpath = "/".join(substitute(p, strict, loose, srx, lrx, {}) for p in f.split("/"))
        if newpath != f: renames.append((f, newpath))
    # mã mới đã có sẵn mà không phải là mã đang được đổi đi → trùng
    for n in sorted(existing_ids):
        if n not in pairs: errors.append(f"mã mới {n} đã có trong repo (trùng)")
    targets = {n for _, n in renames}
    errors += [f"tên file mới đã tồn tại: {n}" for n in sorted(targets) if (ROOT / n).exists() and n not in {o for o, _ in renames}]
    missing = [o for o in pairs if not counts.get(o) and not counts.get(loose.get(o, o)) and not any(o in r[0] for r in renames)]

    # báo cáo
    print(f"{'ÁP DỤNG' if a.write else 'CHẠY THỬ (thêm --write để ghi)'} — {len(pairs)} mã")
    for o, n in pairs.items():
        co = re.sub(r"[-_]", "", o)
        k = counts.get(o, 0) + (counts.get(co, 0) if co in loose else 0)
        print(f"  {o:>16} → {n:<16} {k} chỗ")
    if changes:
        print(f"\nSửa nội dung {len(changes)} file:")
        for f, (_, k) in changes.items(): print(f"  {k:4}  {f}")
    if renames:
        print(f"\nĐổi tên {len(renames)} file:")
        for o, n in renames: print(f"  {o}\n    → {n}")
    if leftover:
        print("\nKhông sửa (rename.exclude / --exclude), còn nhắc mã cũ:")
        for f, k in leftover.items(): print(f"  {k:4}  {f}")
    for m in missing: notes.append(f"không thấy {m} ở đâu")
    for n in notes: print(f"! {n}")
    for e in errors: print(f"✗ {e}", file=sys.stderr)
    if errors: print("Dừng: sửa bảng ánh xạ rồi chạy lại.", file=sys.stderr); return 1
    if not a.write: return 0

    for f, (new, _) in changes.items(): (ROOT / f).write_text(new, encoding="utf-8")
    for o, n in renames:
        (ROOT / n).parent.mkdir(parents=True, exist_ok=True)
        if o in tracked: subprocess.run(["git", "mv", o, n], cwd=ROOT, check=True)
        else: (ROOT / o).rename(ROOT / n)
        d = (ROOT / o).parent  # xoá thư mục cũ đã rỗng
        while d != ROOT and d.exists() and not any(d.iterdir()): d.rmdir(); d = d.parent
    print(f"\nĐã sửa {len(changes)} file, đổi tên {len(renames)} file.")
    print("Tiếp theo: python3 scripts/trace.py --check && python3 scripts/office/build_xlsx.py all --check")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="lập bảng ánh xạ từ các mã đang có")
    p.add_argument("--kind", required=True); p.add_argument("--to", required=True, help="mẫu mã mới, vd. 'FR-{n:04d}'")
    p.add_argument("-o", "--output"); p.add_argument("--exclude", action="append")
    q = sub.add_parser("apply", help="đổi mã theo bảng ánh xạ (mặc định chạy thử)")
    q.add_argument("mapfile", nargs="?"); q.add_argument("--map", action="append", help="CŨ=MỚI, lặp được")
    q.add_argument("--write", action="store_true"); q.add_argument("--exclude", action="append")
    a = ap.parse_args()
    return cmd_plan(a) if a.cmd == "plan" else cmd_apply(a)


if __name__ == "__main__":
    sys.exit(main())
