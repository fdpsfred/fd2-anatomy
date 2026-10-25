#!/usr/bin/env python3
"""proto_build_with_map.py -- PROTOTYPE (src-ghidra-refine 05): build FD2.EXE + wlink map
into workspace/src_ghidra_refine/build/ instead of workspace/fd2_build/exe/, so a
concurrent session using the production build output is never clobbered.

Reuses tools/fd2_build/build_fd2.py unchanged; only its module-level output paths
are redirected. Then strips the MZ bind stub (the LE header offset is read from the
MZ header field e_lfanew at 0x3C) to produce FD2.LE for Ghidra import.

Usage: python tools/src_ghidra_refine/proto_build_with_map.py
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
import build_fd2 as b  # noqa: E402

b.EXE_DIR = ROOT / "workspace" / "src_ghidra_refine" / "build"
b.OUT = b.EXE_DIR / "out"
b.OBJ = b.OUT / "obj"
b.EXE_DIR.mkdir(parents=True, exist_ok=True)

sys.argv = [sys.argv[0], "--map"]
rc = b.main()
if rc != 0:
    sys.exit(rc)

exe = (b.OUT / "FD2.EXE").read_bytes()
assert exe[:2] == b"MZ"
le_off = struct.unpack_from("<I", exe, 0x3C)[0]   # e_lfanew (MZ new-header offset)
assert exe[le_off:le_off + 2] == b"LE", hex(le_off)
(b.OUT / "FD2.LE").write_bytes(exe[le_off:])
print("[proto] FD2.LE = FD2.EXE[0x%X:] (%d bytes)" % (le_off, len(exe) - le_off))
