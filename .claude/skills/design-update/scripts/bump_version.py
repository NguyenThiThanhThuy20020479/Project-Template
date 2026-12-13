#!/usr/bin/env python3
"""Prepare design release X.Y (tag design-vX.Y) of this project (no git commit/tag — those come after export).
Project version: CHANGELOG at docs/DESIGN-CHANGELOG.md, tag design-vX.Y, folder releases/design-vX.Y_<date>/.

Usage: python3 bump_version.py <project_dir> <X.Y[.Z]> [--date YYYY-MM-DD] [--dry-run] [--allow-empty]

Does:
  1. Checks: version format, tag design-vX.Y and releases/design-vX.Y_* not existing, [Chưa phát hành] not empty.
  2. docs/requirement.md: rewrites "Phiên bản <old>" -> "Phiên bản X.Y" and the first dd/mm/yyyy on that line.
  3. docs/DESIGN-CHANGELOG.md: "## [Chưa phát hành]" -> new empty section + "## [X.Y] — YYYY-MM-DD".
  4. releases/design-vX.Y_YYYY-MM-DD/: <Name>_vX.Y.md (name taken from the previous release) + screenshots/.
  5. Prints the export / commit / tag commands to run next.
"""
import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

PLACEHOLDER = "- (ghi các thay đổi đang làm ở đây; khi chốt version thì đổi tiêu đề thành số version và ngày)"
UNREL = "## [Chưa phát hành]"
TAG = "design-v"  # tag phần mềm vX.Y.Z do release-handover quản lý


def fail(msg):
    print(f"LỖI: {msg}")
    sys.exit(1)


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def doc_name(root, req):
    rel = root / "releases"
    if rel.is_dir():
        for d in sorted((d for d in rel.iterdir() if d.is_dir() and d.name.startswith(TAG)), reverse=True):
            for f in d.glob("*_v*.md"):
                return re.sub(r"_v[\d.]+$", "", f.stem)
    title = next((l[2:].strip() for l in req.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), "Requirement")
    title = re.split(r"\s[—–-]\s", title)[0]
    return re.sub(r"[^\w]+", "-", title).strip("-") + "-Requirement"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("version")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--allow-empty", action="store_true", help="chốt dù [Chưa phát hành] trống")
    a = ap.parse_args()

    root = Path(a.project).resolve()
    v = a.version.lstrip("vV")
    if not re.fullmatch(r"\d+\.\d+(\.\d+)?", v):
        fail(f"số version '{a.version}' không đúng dạng X.Y hoặc X.Y.Z")
    try:
        date = dt.date.fromisoformat(a.date)
    except ValueError:
        fail(f"ngày '{a.date}' không đúng dạng YYYY-MM-DD")
    iso, vn = date.isoformat(), date.strftime("%d/%m/%Y")

    req = root / "docs" / "requirement.md"
    cl = root / "docs" / "DESIGN-CHANGELOG.md"
    for f in (req, cl):
        if not f.exists():
            fail(f"không thấy {f.relative_to(root)}")

    code, _ = git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{TAG}{v}")
    if code == 0:
        fail(f"tag {TAG}{v} đã có")
    rel_root = root / "releases"
    if rel_root.is_dir() and any(d.name.startswith(f"{TAG}{v}_") for d in rel_root.iterdir()):
        fail(f"releases/ đã có thư mục cho {TAG}{v}")

    # CHANGELOG
    text = cl.read_text(encoding="utf-8")
    if text.count(UNREL) != 1:
        fail("CHANGELOG phải có đúng một mục '## [Chưa phát hành]'")
    m = re.search(r"^## \[Chưa phát hành\]\s*$(.*?)(?=^## \[|\Z)", text, re.M | re.S)
    body = "\n".join(l for l in m.group(1).splitlines() if PLACEHOLDER not in l).strip()
    if not body and not a.allow_empty:
        fail("[Chưa phát hành] trống — ghi thay đổi trước, hoặc dùng --allow-empty")
    new_section = f"{UNREL}\n\n{PLACEHOLDER}\n\n## [{v}] — {iso}\n\n{body}\n\n"
    new_cl = text[: m.start()] + new_section + text[m.end():]

    # requirement.md version line
    lines = req.read_text(encoding="utf-8").splitlines(keepends=True)
    idx = next((i for i, l in enumerate(lines[:10]) if re.search(r"Phiên bản|Version", l)), None)
    if idx is None:
        fail("không tìm thấy dòng 'Phiên bản …' trong 10 dòng đầu requirement.md")
    old_line = lines[idx]
    new_line = re.sub(r"(Phiên bản|Version)\s+v?[\d.]+", lambda mm: f"{mm.group(1)} {v}", old_line, count=1)
    new_line = re.sub(r"\d{2}/\d{2}/\d{4}", vn, new_line, count=1)
    if new_line == old_line and f" {v}" not in old_line:
        fail(f"không đổi được dòng phiên bản: {old_line.strip()}")
    lines[idx] = new_line

    name = doc_name(root, req)
    rel_dir = rel_root / f"{TAG}{v}_{iso}"

    print(f"Version thiết kế: {TAG}{v} — {iso}")
    print(f"requirement.md:\n   - {old_line.strip()}\n   + {new_line.strip()}")
    print(f"CHANGELOG: [Chưa phát hành] → [{v}] — {iso} ({len([l for l in body.splitlines() if l.lstrip().startswith('-')])} dòng)")
    print(f"Bản chốt: {rel_dir.relative_to(root)}/{name}_v{v}.md + screenshots/")

    if a.dry_run:
        print("(dry-run: chưa ghi gì)")
        return

    req.write_text("".join(lines), encoding="utf-8")
    cl.write_text(new_cl, encoding="utf-8")
    rel_dir.mkdir(parents=True)
    shutil.copy2(req, rel_dir / f"{name}_v{v}.md")
    shots = root / "design" / "screenshots"
    if shots.is_dir():
        shutil.copytree(shots, rel_dir / "screenshots")

    sk = Path(__file__).resolve().parent
    r = rel_dir.relative_to(root)
    print("\nĐã ghi. Việc tiếp theo (chạy trong thư mục dự án):")
    print(f"  node {sk}/md2docx.js docs/requirement.md {r}/{name}_v{v}.docx")
    print(f"  node {sk}/build_deck.js docs/deck.json {r}/{name}_v{v}.pptx   # sửa deck.json trước")
    print(f"  python3 scripts/office/build_xlsx.py basic-design --version {v} --outdir {r}")
    print(f"  python3 scripts/office/build_xlsx.py common-message --version {v} --outdir {r}")
    print(f"  python3 scripts/office/build_xlsx.py screen-flow --version {v} --outdir {r}")
    print("  # render PDF/ảnh và xem lại từng trang")
    print(f"  git add -A && git commit -m 'docs(design): chốt {TAG}{v} — <tóm tắt>' && git tag -a {TAG}{v} -m 'Thiết kế {v} — {iso}'")
    print("  # không push nếu người dùng chưa bảo")


if __name__ == "__main__":
    main()
