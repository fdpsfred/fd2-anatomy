"""Cut a Watcom library (.LIB) into its modules (.obj), byte for byte.

Usage:
    python tools/program_analysis/crt_fid_match/omf_lib_extract.py --lib path/to/CLIB3S.LIB \
        --out workspace/crt_fid_match/extracted/9.5a/CLIB3S

Only reads the library; no Watcom program runs. The library is a header page, the modules, each
starting on a page boundary, and a 0xF1 record. A file is named after the module's THEADR record,
which is a name or a source path: only its base name is used, in lower case.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def modules(path) -> list[bytes]:
    """The modules of an OMF library, in file order."""
    b = Path(path).read_bytes()
    if b[:1] != b"\xf0":
        raise ValueError(f"not an OMF library: {path}")
    page = int.from_bytes(b[1:3], "little") + 3
    out, start = [], page
    while b[start] != 0xF1:
        i = start
        while b[i] not in (0x8A, 0x8B):  # MODEND
            i += 3 + int.from_bytes(b[i + 1:i + 3], "little")
        i += 3 + int.from_bytes(b[i + 1:i + 3], "little")
        out.append(b[start:i])
        start = -(-i // page) * page
    return out


def module_name(module: bytes) -> str:
    name = module[4:4 + module[3]].decode("latin-1")
    return name.replace("/", "\\").split("\\")[-1].split(".")[0].lower()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    if not args.lib.is_file():
        print(f"ERROR: lib not found: {args.lib}", file=sys.stderr)
        return 2
    try:
        found = modules(args.lib)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    names = [module_name(m) for m in found]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        print(f"ERROR: several modules with one name: {', '.join(twice)}", file=sys.stderr)
        return 3

    args.out.mkdir(parents=True, exist_ok=True)
    for name, module in zip(names, found):
        (args.out / f"{name}.obj").write_bytes(module)
        if not args.quiet:
            print(f"  {name:24s}  {len(module):7d}  {name}.obj")
    print(f"Extracted {len(found)} modules from {args.lib.name} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
