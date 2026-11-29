#!/usr/bin/env python3
"""covbuild.py -- the coverage build: the production rebuild of src/ compiled with wcc386 -ep and
linked with fd2cov.obj, plus a link map. src/ is not changed.

-ep makes wcc386 call __PRO from every function it compiles; fd2cov.obj
(tools/fd2_diff/make_pro_obj.py) defines __PRO, which sets bit (return address >> 2) in the
64 KB fd2cov_bitmap. The bitmap lives in the running image, so every snapshot holds the coverage
of the run so far; covread.py reads it.

Output: workspace/wgd/covexe/out/FD2.EXE and fd2.map.

Usage:
  python tools/wgd/covbuild.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
sys.path.insert(0, str(REPO / "tools" / "fd2_diff"))
import build_fd2  # noqa: E402
import make_pro_obj  # noqa: E402

COV_DIR = REPO / "workspace" / "wgd" / "covexe"
EXE = COV_DIR / "out" / "FD2.EXE"
MAP = COV_DIR / "out" / "fd2.map"
OBJ_NAME = "fd2cov.obj"


def build(timeout: int = 300) -> int:
    COV_DIR.mkdir(parents=True, exist_ok=True)
    (COV_DIR / OBJ_NAME).write_bytes(make_pro_obj.build())
    # No asm_align gate: -ep puts CALL __PRO at the entry of every function, the hand-assembly
    # ones included, so this build's code is by design not the program compared with the
    # original; the uninstrumented build of the same src/ is the gated one.
    # FD2_PORTABLE_C: the default build writes fd2_save_compute_checksum, fd2_save_crypt_buffer
    # and fd2_apply_palette_remap_run as a frameless C wrapper around #pragma aux assembly that
    # sets up its own frame and reads its arguments at [ebp+8]. -ep gives every wrapper a frame
    # of its own (push ebp / mov ebp,esp / call __PRO), so the assembly would read the return
    # address as its first argument (and the save-load cipher run over all memory). Their
    # portable C versions are the same functions, checked against the assembly ones by
    # input/output differential (tools/func_io).
    return build_fd2.build(COV_DIR, extra_cf="-ep -DFD2_PORTABLE_C", extra_objs=[OBJ_NAME],
                           with_map=True, timeout=timeout, gate=False)


if __name__ == "__main__":
    sys.exit(build())
