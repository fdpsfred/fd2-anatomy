"""Printable strings of an executable that could tell the source language: source file names,
Watcom C++ mangled names, C++ run-time symbols and messages, compiler banners.

Scans the raw bytes of the file (every run of at least 4 printable ASCII bytes), so strings
Ghidra has not defined are seen too. Only reports; reading the hits is the judge's work.

CLI:  python strings_scan.py                 the original FD2.LE and FD2.EXE (tools/shared_cache game_dir)
      python strings_scan.py FILE [FILE...]  other executables (they may live outside the repo)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import cid

RUN = re.compile(rb"[\x20-\x7e]{4,}")
PATTERNS = [
    ("source file name", re.compile(r"(?i)(?<![a-z0-9])[a-z0-9_\\/:.-]*[a-z0-9_]\.(cpp|cxx|cc|hpp|hxx|c|h|asm|inc)(?![a-z0-9_.])")),
    ("Watcom C++ mangled name", re.compile(r"W\?[A-Za-z_$]")),
    ("C++ run-time symbol", re.compile(r"(?i)__wcpp|__compiled_under|\bplib|pure virtual|\bvirtual\b|\bdtor\b|\bctor\b|operator (new|delete)|bad_alloc|xalloc|typeid|iostream|\bcout\b|\bcerr\b")),
    ("scope operator", re.compile(r"\w::\w")),
    ("assertion text", re.compile(r"(?i)assert|, line %|file %s")),
    ("compiler or run-time banner", re.compile(r"(?i)watcom|wpp386|wcc386|c\+\+|borland|microsoft c|dos/4g|rational systems|miles|\bAIL\b")),
]


def strings(blob: bytes):
    for m in RUN.finditer(blob):
        yield m.start(), m.group().decode("ascii")


def scan(blob: bytes):
    """[(category, file offset, string)] for every string that matches a pattern."""
    out = []
    for off, s in strings(blob):
        for cat, rx in PATTERNS:
            if rx.search(s):
                out.append((cat, off, s))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="strings of an executable that could tell the source language")
    ap.add_argument("files", nargs="*", type=Path, help="default: the original FD2.LE and FD2.EXE")
    paths = ap.parse_args().files or [cid.shared_cache.game_dir() / "FD2.LE",
                                      cid.shared_cache.game_dir() / "FD2.EXE"]
    for p in paths:
        blob = p.read_bytes()
        hits = scan(blob)
        print("== %s (%d bytes, %d strings, %d hits)" % (p.name, len(blob), sum(1 for _ in strings(blob)), len(hits)))
        for cat in [c for c, _ in PATTERNS]:
            sel = [(o, s) for c, o, s in hits if c == cat]
            print("-- %s: %d" % (cat, len(sel)))
            for o, s in sel:
                print("   %08x  %s" % (o, s[:150]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
