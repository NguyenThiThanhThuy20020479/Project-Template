#!/usr/bin/env python3
"""PreToolUse hook: chặn `git commit -m "..."` thiếu mã REQ/BUG (trừ chore/docs/ci/build/style).
Nhận JSON của Claude Code qua stdin. Exit 2 = chặn, nội dung stderr được gửi lại cho Claude."""
import json, re, shlex, sys

ALLOWED_NO_REQ = ("chore", "docs", "ci", "build", "style", "test", "Merge", "Revert")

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

subject = msgs[0].strip().splitlines()[0] if msgs[0].strip() else ""
if re.search(r"(REQ|BUG)-\d{3,}", " ".join(msgs)) or subject.startswith(ALLOWED_NO_REQ):
    sys.exit(0)
print(f"Commit bị chặn: tiêu đề '{subject}' thiếu mã REQ-NNN/BUG-NNN. "
      "Thêm [REQ-NNN] hoặc [BUG-NNN], hoặc dùng kiểu chore/docs/ci/build/style/test. Xem docs/conventions.md.",
      file=sys.stderr)
sys.exit(2)
