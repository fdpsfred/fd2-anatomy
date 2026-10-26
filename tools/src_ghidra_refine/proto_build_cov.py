#!/usr/bin/env python3
"""proto_build_cov.py -- PROTOTYPE (src-ghidra-refine 04): coverage variant of the
production rebuild, for the symmetric differential (both sides run plain FD2.EXE under the
key injector, so the replay harness and its RNG warm-up hook are not involved).

Build: tools/fd2_build/build_fd2.py's own pipeline, redirected to
workspace/src_ghidra_refine/covexe/, with wcc386 -ep (call __PRO after every prologue) and
tools/fd2_diff/make_pro_obj.py's fd2cov.obj linked in, plus a link map. No src/ change.

Read: fd2cov_bitmap lives in the running image, so any save-state holds the coverage so
far. Code object 1 is located in guest RAM by 64-byte signatures of its own bytes (from the
EXE's LE image); bit i of the bitmap = some function returned-to address in [4i, 4i+3],
return address = linear entry + 8 (make_pro_obj.py). Linear = RAM offset - page offset of
DGROUP's physical base (extract_state.py heap_blocks: the image runs flat).

Usage:
  python tools/src_ghidra_refine/proto_build_cov.py build
  python tools/src_ghidra_refine/proto_build_cov.py read --tag s2_c [--tag ...]
"""
import argparse
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
DIR = ROOT / "workspace" / "src_ghidra_refine" / "covexe"
STALL = ROOT / "workspace" / "src_ghidra_refine" / "stall"


def build():
    import build_fd2 as bf
    subprocess.run([sys.executable, str(ROOT / "tools" / "fd2_diff" / "make_pro_obj.py")],
                   check=True)
    bf.EXE_DIR, bf.OUT, bf.OBJ = DIR, DIR / "out", DIR / "out" / "obj"
    bf.CF = bf.CF + " -ep"
    base_lnk = bf.gen_lnk
    bf.gen_lnk = lambda src_list, with_map=False: base_lnk(src_list, True) + \
        "file E:\\fd2cov.obj\n"
    DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "workspace" / "fd2_diff" / "fd2cov.obj", DIR / "fd2cov.obj")
    sys.argv = [sys.argv[0], "--map"]
    return bf.main()


def code_syms(text):
    out = {}
    for m in re.finditer(r"^0001:([0-9a-f]{8})[+* ]\s*(\w+)", text, re.M):
        out[m.group(2)] = int(m.group(1), 16)
    return out


def read(tags):
    import proto_wgd_sym as ws            # also puts tools/fd2_play on sys.path
    from expect import LEImage
    exe, mp = DIR / "out" / "FD2.EXE", DIR / "out" / "fd2.map"
    le = LEImage(exe)
    text = mp.read_text(encoding="latin-1")
    syms2, ro = ws.read_map(mp)
    csyms = code_syms(text)
    game = {n: o for n, o in csyms.items() if n.startswith("fd2_") or n == "main"}
    union = set()
    for tag in tags:
        last = sorted((STALL / tag / "snap").glob("*.sav"))[-1]
        mem = zipfile.ZipFile(last).read("Memory")
        db = ws.dgroup_base(mem, le, ro)
        hdr = db & 0xFFF
        vb1, size1, _ = le.objs[0]
        votes = {}
        for off in range(0x200, size1 - 64, 0x400):
            sig = le.read(vb1 + off, 64)
            if len(set(sig)) < 12:
                continue
            i = mem.find(sig)
            if i >= 0 and mem.find(sig, i + 1) < 0:
                votes[i - off] = votes.get(i - off, 0) + 1
        c1 = max(votes, key=votes.get)          # RAM offset of object 1 start
        assert votes[c1] * 4 > sum(votes.values()) * 3, votes
        lin1 = c1 - hdr
        bm = db + syms2["fd2cov_bitmap"]
        bitmap = mem[bm:bm + 0x10000]
        by_off = {}
        for n, o in csyms.items():
            by_off.setdefault(o, n)
        hit, unmapped = set(), 0
        for i, byte in enumerate(bitmap):     # as proto_cov_map.py; low 2 bits lost
            for k in range(8):
                if byte >> k & 1:
                    ret = (i * 8 + k) * 4
                    names = [by_off[o] for o in range(ret - 8 - lin1, ret - 4 - lin1)
                             if o in by_off]
                    if names:
                        hit.update(n for n in names if n in game)
                    else:
                        unmapped += 1
        if unmapped:
            print("%s: %d bitmap bits map to no symbol (object 1 misplaced?)" % (tag, unmapped))
        print("%s (%s): %d / %d game functions entered" % (tag, last.name, len(hit),
                                                           len(game)))
        (STALL / tag / "cov_funcs.txt").write_text("".join(n + "\n" for n in sorted(hit)),
                                                   encoding="utf-8")
        union |= hit
    if len(tags) > 1:
        print("union: %d / %d" % (len(union), len(game)))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "read"])
    ap.add_argument("--tag", action="append", default=[])
    args = ap.parse_args()
    return build() if args.cmd == "build" else read(args.tag)


if __name__ == "__main__":
    sys.exit(main())
