#!/usr/bin/env python3
"""Đọc quy ước mã định danh từ docs/id-scheme.yml — dùng chung cho hook, CI, trace.py, build_xlsx.py, rename_ids.py.
Chỉ cần Python 3.8+ (dùng PyYAML nếu có, không có thì tự đọc dạng YAML đơn giản của file quy ước).

  python3 scripts/ids.py show                 # in bảng quy ước
  python3 scripts/ids.py check REQ-012 ...    # mã thuộc loại nào, có đúng quy ước không
  python3 scripts/ids.py commit-msg FILE      # kiểm commit message (dùng trong .githooks/commit-msg, CI)
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEME_FILE = ROOT / "docs" / "id-scheme.yml"
ALWAYS_FREE = ("Merge", "Revert", "fixup!", "squash!")
DEFAULT = {  # dùng khi thiếu file quy ước
    "ids": {"REQ": {"name": "Yêu cầu", "pattern": r"REQ-\d{3,}", "files": "docs/requirements", "loose": True},
            "BUG": {"name": "Lỗi", "pattern": r"BUG-\d{3,}", "files": "docs/bugs", "loose": True}},
    "commit": {"require": ["REQ", "BUG"], "free_types": ["chore", "docs", "ci", "build", "style", "test"]},
    "rename": {"exclude": ["releases/"]},
}


# ------------------------------------------------------------ đọc YAML đơn giản (không cần PyYAML)

def _scalar(v):
    v = v.strip()
    if not v: return None
    if v[0] in "'\"" and v[-1] == v[0] and len(v) > 1:
        return v[1:-1].replace("''", "'") if v[0] == "'" else v[1:-1]
    if v.startswith("[") and v.endswith("]"):
        return [_scalar(x) for x in _split(v[1:-1]) if x.strip()]
    if v.startswith("{") and v.endswith("}"):
        return {k.strip(): _scalar(x) for k, x in (p.split(":", 1) for p in _split(v[1:-1]) if p.strip())}
    if v in ("true", "True"): return True
    if v in ("false", "False"): return False
    if re.fullmatch(r"-?\d+", v): return int(v)
    return v

def _split(s):
    out, cur, q = [], "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q: q = None
        elif ch in "'\"": q = ch; cur += ch
        elif ch == ",": out.append(cur); cur = ""
        else: cur += ch
    return out + [cur]

def _strip_comment(line):
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q: q = None
        elif ch in "'\"": q = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"): return line[:i]
    return line

def mini_yaml(text):
    """Mapping lồng nhau theo thụt lề + giá trị vô hướng / [list] / {map} trên một dòng."""
    root, stack = {}, [(-1, None)]
    stack[0] = (-1, root)
    for raw in text.splitlines():
        line = _strip_comment(raw).rstrip()
        if not line.strip(): continue
        ind = len(line) - len(line.lstrip())
        key, _, val = line.strip().partition(":")
        while stack[-1][0] >= ind: stack.pop()
        parent = stack[-1][1]
        key = _scalar(key) if key[:1] in "'\"" else key.strip()
        if val.strip():
            parent[key] = _scalar(val)
        else:
            parent[key] = {}; stack.append((ind, parent[key]))
    return root

def load_yaml(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        import yaml
        return yaml.safe_load(text) or {}
    except ImportError:
        return mini_yaml(text)


# ------------------------------------------------------------ quy ước

def _loosen(pattern):
    """Dấu '-' ngoài [...] → '[-_]?' để nhận cả REQ-001, REQ_001, REQ001 trong tên test."""
    out, i, br = "", 0, False
    while i < len(pattern):
        ch = pattern[i]
        if ch == "\\": out += pattern[i:i + 2]; i += 2; continue
        if ch == "[": br = True
        elif ch == "]": br = False
        out += "[-_]?" if ch == "-" and not br else ch
        i += 1
    return out

def compact(v): return re.sub(r"[^A-Za-z0-9]", "", v).upper()


class Scheme:
    def __init__(self, data):
        self.data = data
        self.kinds = data.get("ids") or {}
        self.commit = data.get("commit") or {}
        rn = data.get("rename") or {}
        self.exclude = (rn.get("exclude") or []) + (rn.get("examples") or [])
        self._full, self._find, self._loose = {}, {}, {}
        for k, d in self.kinds.items():
            p = d["pattern"]
            self._full[k] = re.compile(p)
            # ranh giới: không dính chữ/số (và không dính '_' nếu bản thân mã có '_', như biến môi trường)
            self._find[k] = re.compile(rf"(?<![A-Za-z0-9])(?:{p})(?![A-Za-z0-9])")
            if d.get("loose"):
                self._loose[k] = re.compile(rf"(?<![A-Z0-9])(?:{_loosen(p)})(?![A-Za-z0-9])")

    def problems(self):
        """Lỗi trong chính file quy ước (ví dụ không khớp pattern…)."""
        out = []
        for k, d in self.kinds.items():
            if d.get("example") and not self.valid(k, str(d["example"])):
                out.append(f"id-scheme: ví dụ {d['example']} không khớp pattern của {k}")
        for k in self.commit.get("require") or []:
            if k not in self.kinds: out.append(f"id-scheme: commit.require có {k} nhưng ids không định nghĩa")
        return out

    def valid(self, kind, value):
        return kind in self._full and bool(self._full[kind].fullmatch(str(value)))

    def kind_of(self, value):
        return next((k for k in self.kinds if self.valid(k, value)), None)

    def match(self, kind, value):
        return self._full[kind].fullmatch(str(value))

    def find(self, kind, text, loose=False):
        """Các mã loại `kind` trong text. loose=True nhận cả dạng viết liền (trả về như trong text)."""
        rx = self._loose.get(kind) if loose else None
        return [m.group(0) for m in (rx or self._find[kind]).finditer(text)]

    def canon(self, kind, raw, known=()):
        """Dạng chuẩn của mã tìm được: REQ001 → REQ-001 (nếu có trong `known`)."""
        if self.valid(kind, raw): return raw
        c = compact(raw)
        for k in known:
            if compact(k) == c: return k
        return raw

    def id_from_filename(self, kind, name):
        """'REQ-001-dang-nhap.md' → 'REQ-001'; file không bắt đầu bằng mã → None."""
        m = re.match(rf"(?:{self.kinds[kind]['pattern']})(?![A-Za-z0-9])", name)
        return m.group(0) if m else None

    def files(self, kind):
        """{mã: Path} các file trong thư mục `files` của loại mã (bỏ _TEMPLATE, README)."""
        folder = self.kinds.get(kind, {}).get("files")
        if not folder or not (ROOT / folder).exists(): return {}
        out = {}
        for f in sorted((ROOT / folder).rglob("*")):
            if f.is_file() and (i := self.id_from_filename(kind, f.name)): out.setdefault(i, f)
        return out

    def label(self, kind):
        d = self.kinds.get(kind, {})
        return d.get("example") or d.get("pattern") or kind

    def commit_check(self, message):
        """(True, '') nếu commit message hợp lệ; (False, lý do) nếu không."""
        lines = message.strip().splitlines()
        subject = lines[0].strip() if lines else ""
        body = "\n".join(l for l in lines if not l.startswith("#"))
        free = tuple(self.commit.get("free_types") or ()) + ALWAYS_FREE
        req = self.commit.get("require") or []
        if not req or subject.startswith(free): return True, ""
        if any(self.find(k, body) for k in req if k in self.kinds): return True, ""
        need = " hoặc ".join(f"[{self.label(k)}]" for k in req)
        return False, (f"Commit message thiếu mã {need}: \"{subject}\". "
                       f"Thêm mã, hoặc dùng kiểu {'/'.join(self.commit.get('free_types') or [])}. "
                       "Quy ước: docs/id-scheme.yml, docs/conventions.md.")


_cache = None
def load(path=None):
    global _cache
    if path is None and _cache: return _cache
    p = Path(path or SCHEME_FILE)
    s = Scheme(load_yaml(p) if p.exists() else DEFAULT)
    if path is None: _cache = s
    return s


def main(argv):
    if not argv or argv[0] in ("-h", "--help"): print(__doc__); return 0
    S = load()
    if argv[0] == "show":
        for k, d in S.kinds.items():
            print(f"{k:5} {d.get('name',''):38} {d.get('pattern',''):34} vd. {d.get('example','')}")
        print(f"commit: cần {', '.join(S.commit.get('require') or [])}; miễn: {', '.join(S.commit.get('free_types') or [])}")
        for p in S.problems(): print(f"! {p}")
        return 1 if S.problems() else 0
    if argv[0] == "check":
        bad = 0
        for v in argv[1:]:
            k = S.kind_of(v); print(f"{v}: {k or 'KHÔNG khớp loại mã nào'}"); bad += not k
        return 1 if bad else 0
    if argv[0] == "commit-msg" and len(argv) == 2:
        ok, why = S.commit_check(Path(argv[1]).read_text(encoding="utf-8", errors="ignore"))
        if not ok: print(f"✗ {why}", file=sys.stderr)
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
