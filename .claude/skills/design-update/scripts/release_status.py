#!/usr/bin/env python3
"""Show where the design docs stand: design version (tag design-v*), pending changes, uncommitted files.

Usage: python3 release_status.py [project_dir]
"""
import re
import subprocess
import sys
from pathlib import Path

PLACEHOLDER = "(ghi các thay đổi đang làm ở đây"


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def unreleased_lines(changelog):
    text = changelog.read_text(encoding="utf-8")
    m = re.search(r"^## \[Chưa phát hành\]\s*$(.*?)(?=^## \[|\Z)", text, re.M | re.S)
    if not m:
        return None
    return [l for l in m.group(1).splitlines() if l.strip() and PLACEHOLDER not in l]


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(f"Dự án: {root}")

    req = root / "docs" / "requirement.md"
    if req.exists():
        for line in req.read_text(encoding="utf-8").splitlines()[:6]:
            if "Phiên bản" in line or "Version" in line:
                print(f"Dòng phiên bản trong requirement.md: {line.strip()}")
                break
    else:
        print("! Không thấy docs/requirement.md")

    code, _ = git(root, "rev-parse", "--is-inside-work-tree")
    if code != 0:
        print("! Chưa có Git — xem references/bootstrap.md để khởi tạo.")
    else:
        _, branch = git(root, "branch", "--show-current")
        print(f"Nhánh: {branch}")
        code, tag = git(root, "describe", "--tags", "--abbrev=0", "--match", "design-v*")
        if code == 0:
            _, n = git(root, "rev-list", "--count", f"{tag}..HEAD")
            print(f"Version thiết kế gần nhất: {tag} ({n} commit sau tag)")
        else:
            print("Chưa có tag design-v* nào.")
        _, dirty = git(root, "status", "--short")
        if dirty:
            lines = dirty.splitlines()
            print(f"File chưa commit: {len(lines)}")
            for l in lines[:15]:
                print("   " + l)
            if len(lines) > 15:
                print("   …")
        else:
            print("Không có file chưa commit.")
        _, remotes = git(root, "remote")
        if remotes:
            print(f"Remote: {remotes} — không push nếu người dùng chưa bảo.")

    cl = root / "docs" / "DESIGN-CHANGELOG.md"
    if cl.exists():
        items = unreleased_lines(cl)
        if items is None:
            print("! CHANGELOG không có mục [Chưa phát hành].")
        elif items:
            print(f"[Chưa phát hành] có {len([i for i in items if i.lstrip().startswith('-')])} dòng thay đổi:")
            for l in items:
                print("   " + l)
        else:
            print("[Chưa phát hành] đang trống.")
    else:
        print("! Không thấy docs/DESIGN-CHANGELOG.md — xem references/bootstrap.md")

    rel = root / "releases"
    if rel.is_dir():
        dirs = sorted(d.name for d in rel.iterdir() if d.is_dir() and d.name.startswith("design-v"))
        print(f"Bản chốt thiết kế trong releases/: {', '.join(dirs) if dirs else '(trống)'}")
    else:
        print("! Chưa có thư mục releases/")


if __name__ == "__main__":
    main()
