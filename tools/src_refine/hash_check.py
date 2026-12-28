#!/usr/bin/env python3
"""hash_check.py -- gate a freshly built FD2.EXE against the committed baseline.

A change to comments or layout only must leave the production FD2.EXE byte-identical to the
baseline: the first token of data/baseline_hash.txt, the sha256 of the mainline's current
build. Which changes this gate is for, and when the baseline is updated:
rebuild_info/verification.md. Renames and moved declarations go through eqcheck.py instead.

Worktree-safe: ROOT is derived from this script's own location, so running the copy
inside a worktree compares that worktree's build against the tracked baseline.

Usage : python tools/src_refine/hash_check.py [path-to-FD2.EXE]
Default exe: <root>/workspace/fd2_build/exe/out/FD2.EXE
Exit  : 0 + PASS iff sha256 == baseline_hash.txt, else 1 + FAIL.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "tools" / "src_refine" / "data" / "baseline_hash.txt"
DEFAULT_EXE = ROOT / "workspace" / "fd2_build" / "exe" / "out" / "FD2.EXE"


def sha256(path):
    h = hashlib.sha256()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def main():
    exe = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_EXE
    base = BASELINE.read_text(encoding="utf-8").split()[0].strip()
    if not exe.is_file():
        print("FAIL: exe not found: %s" % exe)
        return 1
    got = sha256(exe)
    ok = (got == base)
    print(("PASS" if ok else "FAIL") + " byte-identical-to-baseline")
    print("  exe : %s (%d bytes)" % (exe, exe.stat().st_size))
    print("  got : %s" % got)
    print("  base: %s" % base)
    if not ok:
        print("  -> the build differs from the baseline: not a comment-only change. For renames")
        print("     and moved declarations use eqcheck.py (rebuild_info/verification.md).")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
