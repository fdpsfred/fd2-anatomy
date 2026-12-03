"""The copy of src/ that WPP386 accepts: src/ with the recorded edits of data/cpp_fixes.json.

Each edit is {"file", "old", "new", "count", "code", "why"}: `old` must occur exactly `count` times
in the file and every occurrence is replaced by `new`; `code` is the WPP386 diagnostic the edit removes (E###), `why` says what was
changed. The edits touch declarations and types only, never statements; survey.py checks that by
compiling the copy with WCC386 too and comparing every function with the unedited build.

CLI:  python fixes.py            write workspace/compiler_id/src_fixed/ and list the edits per file
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import cid
from cid import build_fd2

DATA = cid.HERE / "data" / "cpp_fixes.json"


def load(path: Path = DATA):
    edits = json.loads(path.read_text(encoding="utf-8"))
    for e in edits:
        if set(e) != {"file", "old", "new", "count", "code", "why"}:
            raise SystemExit("cpp_fixes.json: an edit of %s has the wrong keys" % e.get("file"))
    return edits


def apply(text: str, edits, name: str) -> str:
    for e in edits:
        if text.count(e["old"]) != e["count"]:
            raise SystemExit("%s: the text to replace occurs %d times, not %d:\n%s"
                             % (name, text.count(e["old"]), e["count"], e["old"]))
        text = text.replace(e["old"], e["new"])
    return text


def make(dest: Path, src: Path = None, edits=None) -> dict:
    """Copy src to dest and apply the edits. -> {file: number of edits}."""
    src = build_fd2.SRC if src is None else src
    edits = load() if edits is None else edits
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    by_file = {}
    for e in edits:
        by_file.setdefault(e["file"], []).append(e)
    for rel, es in by_file.items():
        p = dest / rel
        if not p.is_file():
            raise SystemExit("cpp_fixes.json names %s, which src/ does not have" % rel)
        raw = p.read_bytes()
        nl = b"\r\n" if b"\r\n" in raw else b"\n"
        text = apply(raw.decode("latin-1").replace("\r\n", "\n"), es, rel)
        p.write_bytes(text.encode("latin-1").replace(b"\n", nl))
    return {rel: sum(e["count"] for e in es) for rel, es in by_file.items()}


def main() -> int:
    n = make(cid.WORK / "src_fixed")
    for rel in sorted(n):
        print("%-28s %d" % (rel, n[rel]))
    print("%d edits in %d files" % (sum(n.values()), len(n)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
