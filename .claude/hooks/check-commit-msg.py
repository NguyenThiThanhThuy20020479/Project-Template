#!/usr/bin/env python3
"""PreToolUse hook: chặn `git commit -m "..."` thiếu mã định danh theo docs/id-scheme.yml (mục commit).
Nhận JSON của Claude Code qua stdin. Exit 2 = chặn, nội dung stderr được gửi lại cho Claude."""
import json, re, shlex, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
try:
    import ids
    check = ids.load().commit_check
except Exception:  # thiếu/ hỏng scripts/ids.py → quy tắc mặc định REQ/BUG
    def check(msg):
        subject = msg.strip().splitlines()[0] if msg.strip() else ""
        if re.search(r"(REQ|BUG)-\d{3,}", msg) or subject.startswith(
                ("chore", "docs", "ci", "build", "style", "test", "Merge", "Revert")):
            return True, ""
        return False, f"Commit message thiếu mã REQ-NNN/BUG-NNN: \"{subject}\". Xem docs/conventions.md."

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
cmd = (data.get("tool_input") or {}).get("command", "")
if not re.search(r"\bgit\s+commit\b", cmd):
    sys.exit(0)

msgs = []
try:
    tokens = shlex.split(cmd)
except ValueError:
    tokens = []
for i, t in enumerate(tokens):
    if t in ("-m", "--message") and i + 1 < len(tokens):
        msgs.append(tokens[i + 1])
    elif t.startswith("--message="):
        msgs.append(t.split("=", 1)[1])
if not msgs:  # commit -F file / heredoc: để git commit-msg hook kiểm tra
    sys.exit(0)

ok, why = check("\n\n".join(msgs))
if ok:
    sys.exit(0)
print(f"Commit bị chặn. {why}", file=sys.stderr)
sys.exit(2)
