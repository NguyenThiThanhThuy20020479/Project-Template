#!/usr/bin/env python3
"""Tạo ma trận truy vết docs/traceability.md từ mã ID trong repo.

  python3 scripts/trace.py              # cập nhật docs/traceability.md
  python3 scripts/trace.py --check      # thêm kiểm tra, lỗi → exit 1:
                                        #  - REQ approved/in-progress/done phải có test
                                        #  - BUG fixed phải có test hồi quy
                                        #  - SCR/ADR/REQ được tham chiếu phải tồn tại
  python3 scripts/trace.py --req REQ-001   # mọi thứ liên quan một REQ (kèm các BUG của nó)
  python3 scripts/trace.py --req BUG-001   # mọi thứ liên quan một BUG
"""
import argparse, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids  # quy ước mã: docs/id-scheme.yml

ROOT = Path(__file__).resolve().parent.parent
S = ids.load()
OUT = ROOT / "docs" / "traceability.md"
TEST_DIRS = ["tests", "src/test", "test", "__tests__"]
CODE_EXT = {".java", ".kt", ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".cs", ".rb", ".php", ".md", ".feature"}
REQ_NEED_TEST = {"approved", "in-progress", "done"}
BUG_NEED_TEST = {"fixed"}
KNOWN = set()  # mã REQ/BUG đã có file — để quy REQ001 trong tên test về REQ-001


def ids_in(text):
    """Mã REQ/BUG trong text; nhận cả dạng viết liền trong tên test (test_REQ001_…)."""
    return {S.canon(k, raw, KNOWN) for k in ("REQ", "BUG") for raw in S.find(k, text, loose=True)}


def parse_front_matter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    meta = {}
    if not m:
        return meta
    for line in m.group(1).splitlines():
        line = line.split("#", 1)[0].rstrip()
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        meta[k.strip()] = v
    return meta


def load(kind):
    items = {}
    for fid, f in S.files(kind).items():
        if f.suffix != ".md":
            continue
        meta = parse_front_matter(f.read_text(encoding="utf-8"))
        rid = meta.get("id") or fid
        meta["file"] = f.relative_to(ROOT).as_posix()
        items[rid] = meta
    return items


def scan_tests():
    hits = {}
    for d in TEST_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for f in base.rglob("*"):
            if not f.is_file() or f.suffix not in CODE_EXT or f.name.lower() == "readme.md":
                continue
            for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                for i in ids_in(line):
                    hits.setdefault(i, []).append((f.relative_to(ROOT).as_posix(), line.strip()))
    return hits


def scan_commits():
    try:
        out = subprocess.run(["git", "log", "--all", "--format=%h%x09%ad%x09%s", "--date=short"],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except Exception:
        return {}
    hits = {}
    for line in out.splitlines():
        for i in ids_in(line):
            hits.setdefault(i, []).append(line)
    return hits


def exists(kind, ident):
    """Có file mang mã này trong thư mục `files` của loại mã (SCR: design/**, ADR: docs/adr)."""
    return ident in S.files(kind)


def as_list(v): return v if isinstance(v, list) else ([v] if v else [])
def link(meta): return Path(meta["file"]).relative_to("docs").as_posix()


def show(ident, reqs, bugs, tests, commits):
    item = reqs.get(ident) or bugs.get(ident)
    if not item:
        sys.exit(f"Không tìm thấy {ident}")
    print(f"{ident}: {item.get('title','')}  [{item.get('status','?')}]  ({item['file']})")
    is_req = ident in reqs
    keys = ("screens", "apis", "adrs") if is_req else ("severity", "req", "found_in", "fixed_in")
    for k in keys:
        print(f"  {k}: {', '.join(as_list(item.get(k))) or '—'}")
    if is_req:
        related = [b for b, m in bugs.items() if ident in as_list(m.get("req"))]
        print(f"  bugs ({len(related)}): " + (", ".join(f"{b} [{bugs[b].get('status')}]" for b in related) or "—"))
    print(f"  tests ({len(tests.get(ident, []))}):")
    for f, l in tests.get(ident, []):
        print(f"    {f}: {l}")
    print(f"  commits ({len(commits.get(ident, []))}):")
    for c in commits.get(ident, []):
        print(f"    {c}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--req", help=f"mã yêu cầu hoặc lỗi, vd. {S.label('REQ')} / {S.label('BUG')}")
    a = ap.parse_args()

    reqs, bugs = load("REQ"), load("BUG")
    KNOWN.update(reqs, bugs)
    tests, commits = scan_tests(), scan_commits()

    if a.req:
        show(a.req.upper(), reqs, bugs, tests, commits)
        return

    errors = list(S.problems())
    errors += [f"{r} (file {m['file']}) sai quy ước mã {S.label('REQ')}" for r, m in reqs.items() if not S.valid("REQ", r)]
    errors += [f"{b} (file {m['file']}) sai quy ước mã {S.label('BUG')}" for b, m in bugs.items() if not S.valid("BUG", b)]
    bugs_of = {}
    for bid, b in bugs.items():
        for r in as_list(b.get("req")):
            bugs_of.setdefault(r, []).append(bid)

    req_rows = []
    for rid, r in reqs.items():
        status = r.get("status", "?")
        scr, adr = as_list(r.get("screens")), as_list(r.get("adrs"))
        nt, nc = len(tests.get(rid, [])), len(commits.get(rid, []))
        if status in REQ_NEED_TEST and nt == 0:
            errors.append(f"{rid} ({status}) chưa có test nào nhắc tới mã của nó")
        errors += [f"{rid} tham chiếu {s} nhưng không có file design/**/{s}*" for s in scr if not exists("SCR", s)]
        errors += [f"{rid} tham chiếu {d} nhưng không có file docs/adr/{d}*" for d in adr if not exists("ADR", d)]
        open_bugs = [b for b in bugs_of.get(rid, []) if bugs[b].get("status") not in ("fixed", "wontfix", "duplicate")]
        flag = "⚠️" if status in REQ_NEED_TEST and nt == 0 else ("✅" if nt else "—")
        req_rows.append(f"| [{rid}]({link(r)}) | {r.get('title','')} | {status} | {', '.join(scr) or '—'} | "
                        f"{', '.join(as_list(r.get('apis'))) or '—'} | {', '.join(adr) or '—'} | {flag} {nt} | "
                        f"{len(bugs_of.get(rid, []))} ({len(open_bugs)} mở) | {nc} |")

    bug_rows = []
    for bid, b in bugs.items():
        status = b.get("status", "?")
        nt, nc = len(tests.get(bid, [])), len(commits.get(bid, []))
        if status in BUG_NEED_TEST and nt == 0:
            errors.append(f"{bid} ({status}) chưa có test hồi quy nhắc tới mã của nó")
        errors += [f"{bid} tham chiếu {r} nhưng không có file REQ" for r in as_list(b.get("req")) if r not in reqs]
        flag = "⚠️" if status in BUG_NEED_TEST and nt == 0 else ("✅" if nt else "—")
        bug_rows.append(f"| [{bid}]({link(b)}) | {b.get('title','')} | {b.get('severity','?')} | {status} | "
                        f"{', '.join(as_list(b.get('req'))) or '—'} | {b.get('found_in','—')} | "
                        f"{b.get('fixed_in','—') if status == 'fixed' else '—'} | {flag} {nt} | {nc} |")

    known = set(reqs) | set(bugs)
    errors += [f"Test nhắc tới {o} nhưng không có file tương ứng" for o in sorted(set(tests) - known)]

    open_count = sum(1 for b in bugs.values() if b.get("status") in ("open", "confirmed", "fixing"))
    md = ["# Ma trận truy vết", "",
          "> File được tạo tự động bởi `python3 scripts/trace.py` — **không sửa tay**.",
          "> Chi tiết một mục: `python3 scripts/trace.py --req REQ-001` hoặc `--req BUG-001`.", "",
          f"Tổng: {len(reqs)} REQ ({sum(1 for r in reqs.values() if r.get('status') == 'done')} done) · "
          f"{len(bugs)} BUG ({open_count} đang mở) · {len(errors)} vấn đề", "",
          "## Yêu cầu", "",
          "| REQ | Tên | Trạng thái | Màn hình | API | ADR | Test | Bug | Commit |",
          "|---|---|---|---|---|---|---|---|---|", *req_rows, "",
          "## Lỗi", "",
          "| BUG | Tên | Mức độ | Trạng thái | REQ | Phát hiện ở | Sửa ở | Test hồi quy | Commit |",
          "|---|---|---|---|---|---|---|---|---|", *(bug_rows or ["| — | | | | | | | | |"]), ""]
    if errors:
        md += ["## Vấn đề", "", *[f"- {e}" for e in errors], ""]
    OUT.write_text("\n".join(md), encoding="utf-8")
    print(f"Đã ghi {OUT.relative_to(ROOT)} ({len(reqs)} REQ, {len(bugs)} BUG, {len(errors)} vấn đề)")

    if a.check and errors:
        print("\n".join(f"✗ {e}" for e in errors), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
