#!/usr/bin/env python3
"""build_replay.py -- build the FD2 replay/capture EXE (FD2RP.EXE).

Same toolchain + ABI flags as the production build (tools/fd2_build/build_fd2.py).
The differences:
  - adds -DFD2_REPLAY, which turns on the gated hooks in src/ (life/main.c,
    input/input.c, anim/aniend.c, save/save.c) and makes BIOS_TICK_WORD
    (src/include/common.h) read the harness's virtual clock. The functions with a hook
    and those that read BIOS_TICK_WORD therefore have other machine code than in FD2.EXE.
  - also compiles + links tests/play/*.c (replay.c, capture.c), the deterministic
    input driver + checkpoint dumper. These never enter the production EXE.
  - keeps the real `main` entry (no -Dmain): the replay EXE has no testmain.c, so
    src/life/main.c is the C entry just like production.
  - the link directive has no `reference` lines (build_fd2.REFERENCES), so the library
    modules may be placed in another order.

After a clean link it checks that no public symbol of the map has a C++ name and that no
module compiled from src/ has a data symbol in the code object (as the production build
does), then (not --cov) it runs the hand-assembly instruction gate
(tools/asm_align/asm_align.py) on FD2RP.EXE + FD2RP.MAP with the judge's records in
tests/asm_align/; a gate failure fails the build. The --cov build is not gated: it compiles
the portable C versions, so it has no hand-assembly function to compare.

Output: workspace/fd2_play/exe/out/FD2RP.EXE (+ FD2RP.MAP, obj/*.obj, build.out).
Isolated dir -- never touches tests/OUT or the production FD2.EXE.

Usage: python tools/fd2_play/build_replay.py [--timeout 300] [--cov]
Exit : 0 iff FD2RP.EXE produced with 0 undefined symbols, 0 compile errors, no public symbol of
       the map has a C++ name, src/ has no data symbol in the code object, and (not --cov) the gate passed, else 1.
"""
import argparse
import io
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PLAY = ROOT / "tests" / "play"
LIBS = ROOT / "libs"
# Watcom install (external to repo): honour %WATCOM%, else the home-dir default.
WATCOM = Path(os.environ.get("WATCOM") or Path.home() / "Documents" / "WATCOM_9.5_series" / "WATCOM_9.5a")
EXE_DIR = ROOT / "workspace" / "fd2_play" / "exe"      # isolated; NOT tests/OUT
OUT = EXE_DIR / "out"
OBJ = OUT / "obj"
sys.path.insert(0, str(ROOT / "tools" / "dosbox_slots"))
import dosbox_slots  # noqa: E402  (the shared cap on DOSBox-X processes)
sys.path.insert(0, str(ROOT / "tools" / "fd2_diff"))
import make_pro_obj  # noqa: E402  (__PRO of the coverage build)
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
import build_fd2  # noqa: E402  (file_cc, file_cf: the compiler and the options of single source files)

# ABI-identical to production: each compiler's flags are the production build's
# (build_fd2.CC_CF) PLUS REPLAY_CF = -DFD2_REPLAY and -i=G:, tests/play (for playharn.h).
# The src files are compiled with the production build's compiler for each
# (build_fd2.file_cc), the harness files with build_fd2.DEFAULT_CC.
# Delivered via the compilers' env vars (the Watcom-native default-options channel),
# NOT expanded inline with %CF% in build.bat: a program gets at most 126 chars of
# command tail after %VAR% expansion, which silently drops the trailing -fo=
# object path (observed: lifemain->MAIN.OBJ etc., then wlink file-not-found).
# FD2_PORTABLE_C not defined, matching build_fd2.py: the hand-assembly functions
# compile as their whole-body #pragma aux versions (ADR 0001); the two scripts
# define it together or not at all.
REPLAY_CF = "-DFD2_REPLAY -i=G:"

AIL_LIB = r"F:\ailv3\ailv3.lib"
CRT_LIBS = [r"D:\LIB386\DOS\CLIB3S.LIB",
            r"D:\LIB386\MATH387S.LIB",
            r"D:\LIB386\DOS\EMU387.LIB"]

# main first, as in build_fd2.py. main.c -> lifemain (avoids `main` obj stem
# clash with the C entry symbol), matching build_fd2.py.
OBJ_OVERRIDE = {"life/main.c": "lifemain"}
MAIN_OBJ = "lifemain"
EXE_NAME = "FD2RP.EXE"


def _obj_for(stem, reserved):
    base = stem.replace("_", "")[:8]
    obj, i = base, 0
    while obj in reserved or not obj:
        i += 1
        obj = base[:8 - len(str(i))] + str(i)
    return obj


def src_obj_list():
    """[(drive_rel, obj)] for every src/*.c then every tests/play/*.c.
    drive_rel is the path as the compile line will reference it: src files are
    'life\\main.c' (cwd = C: = src); play files are 'G:\\replay.c'."""
    items, reserved = [], set()
    for p in sorted(SRC.rglob("*.c")):
        rel = p.relative_to(SRC).as_posix()
        if rel in OBJ_OVERRIDE:
            obj = OBJ_OVERRIDE[rel]
        else:
            obj = _obj_for(rel.rsplit("/", 1)[-1][:-2], reserved)
        if obj in reserved:
            raise SystemExit("obj stem collision: %s -> %s" % (rel, obj))
        reserved.add(obj)
        items.append((rel.replace("/", "\\"), obj, False))
    for p in sorted(PLAY.glob("*.c")):
        obj = _obj_for(p.stem, reserved)
        if obj in reserved:
            raise SystemExit("play obj stem collision: %s -> %s" % (p.name, obj))
        reserved.add(obj)
        items.append(("G:\\" + p.name, obj, True))
    return items


def gen_lnk(items, cov=False):
    ordered = sorted(items, key=lambda t: t[1] != MAIN_OBJ)   # main first
    L = ["system dos4g", r"name E:\out\%s" % EXE_NAME]
    L += [r"file E:\out\obj\%s.obj" % obj for _, obj, _ in ordered]
    if cov:
        L.append(r"file E:\fd2cov.obj")
    L.append(r"option map=E:\out\FD2RP.MAP")
    L.append("option statics")      # static symbols in the map too (tools/asm_align)
    L.append("library %s" % AIL_LIB)
    L += ["library %s" % lib for lib in CRT_LIBS]
    return "\n".join(L) + "\n"


def gen_build_bat(items):
    ordered = sorted(items, key=lambda t: t[1] != MAIN_OBJ)
    L = [r"echo === compile (FD2RP.EXE, replay) === > E:\out\build.out"]
    for path, obj, is_play in ordered:
        cc = build_fd2.DEFAULT_CC if is_play else build_fd2.file_cc(path)
        own = "" if is_play else build_fd2.file_cf(path)
        L.append(build_fd2.compile_line(path, r"E:\out\obj\%s.obj" % obj, cc, own,
                                        r">> E:\out\build.out"))
    L.append(r"echo === link === >> E:\out\build.out")
    L.append(r"D:\BIN\WLINK.EXE @E:\fd2rp.lnk >> E:\out\build.out")
    L.append(r"echo done > E:\out\build.done")
    L.append("exit")
    return "\n".join(L) + "\n"


def gen_conf(extra_cf=REPLAY_CF):
    """extra_cf: what is appended to each compiler's production flags."""
    lines = [
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        # DOSBox-X 2026.08.02 (Win32 build) routes INT 21h/3Eh on the inherited AUX
        # handle (3) into its network-redirector close path, which fails; WLINK
        # closes stdaux at startup and aborts with Error 2010. Turning the redirector
        # off restores normal DOS close semantics.
        "[dos]", "network redirector=false",
        "[autoexec]",
        'mount C "%s"' % str(SRC),
        'mount E "%s"' % str(EXE_DIR),
        'mount D "%s"' % str(WATCOM),
        'mount F "%s"' % str(LIBS),
        'mount G "%s"' % str(PLAY),
        "C:",
        r"if not exist E:\out md E:\out",
        r"if not exist E:\out\obj md E:\out\obj",
        "set WATCOM=D:\\",
        "set PATH=Z:\\;D:\\BIN;D:\\BINB",
        "set INCLUDE=D:\\H",
        *build_fd2.cc_env_lines(build_fd2.cc_cf(extra_cf)),
        r"E:\build.bat",
    ]
    return "\n".join(lines) + "\n"


def parse_undefined(txt):
    syms = set()
    for line in txt.splitlines():
        m = re.search(r"undefined symbol\s+(\S+)", line) \
            or re.search(r"(\S+)\s+is an undefined reference", line)
        if m:
            syms.add(m.group(1).strip())
    return sorted(syms)


# The coverage build: -ep makes every function call __PRO from its prologue. FD2_PORTABLE_C: the
# hand-assembly functions (fd2_save_compute_checksum, fd2_save_crypt_buffer and the others with
# two versions in src/) are a frameless C wrapper around #pragma aux assembly that builds
# its own frame and reads its arguments at [ebp+8]; -ep gives the wrapper a frame of its own, so
# the assembly would read the return address as its first argument. Their portable C versions
# are used instead.
COV_CF = " -ep -DFD2_COV -DFD2_PORTABLE_C"


def build(cov=False, timeout=300, gate=True, extra_cf=""):
    """Build FD2RP.EXE from SRC into EXE_DIR. gate: True = the asm_align gate with the judge's
    files in tests/asm_align/; a (functions, records) pair = the gate with those files; False =
    no gate (a modified src copy). The cov build is never gated. extra_cf is appended to both
    compilers' flags (a variant build)."""
    if not (LIBS / "ailv3" / "ailv3.lib").is_file():
        raise SystemExit("missing libs/ailv3/ailv3.lib")
    if not PLAY.is_dir():
        raise SystemExit("missing tests/play guest harness dir")
    OBJ.mkdir(parents=True, exist_ok=True)
    items = src_obj_list()
    if cov:
        (EXE_DIR / "fd2cov.obj").write_bytes(make_pro_obj.build())

    io.open(EXE_DIR / "fd2rp.lnk", "w", encoding="latin-1", newline="\n").write(gen_lnk(items, cov))
    io.open(EXE_DIR / "build.bat", "w", encoding="latin-1", newline="\r\n").write(gen_build_bat(items))
    conf = EXE_DIR / "fd2rp.conf"
    cf = REPLAY_CF + (COV_CF if cov else "") + (" " + extra_cf if extra_cf else "")
    io.open(conf, "w", encoding="latin-1", newline="\n").write(gen_conf(cf))

    exe, done, bout = OUT / EXE_NAME, OUT / "build.done", OUT / "build.out"
    for f in (exe, done, bout, OUT / "FD2RP.MAP"):
        if f.exists():
            f.unlink()
    if OBJ.is_dir():
        for p in OBJ.iterdir():
            if p.is_file() and p.suffix.lower() == ".obj":
                p.unlink()

    n_play = sum(1 for _, _, is_play in items if is_play)
    print("[build_replay] compiling %d src + %d play .obj -> %s"
          % (len(items) - n_play, n_play, OUT))
    # the timeout starts once the slot is held; leaving the slot kills a DOSBox-X still up
    with dosbox_slots.slot("build_replay") as slot:
        proc = slot.popen(["-silent", "-conf", str(conf)])
        t0 = time.time()
        while time.time() - t0 < timeout:
            if done.exists() or proc.poll() is not None:
                break
            time.sleep(1)
        time.sleep(1)

    txt = bout.read_text(encoding="latin-1", errors="replace") if bout.exists() else ""
    syms = parse_undefined(txt)
    errs = build_fd2.parse_errors(txt)
    exe_ok = exe.exists()
    print("\n===== wlink / build tail =====")
    print("\n".join(txt.splitlines()[-15:]) if txt else "(no build.out)")
    print("\n===== %s: %s ====="
          % (EXE_NAME, "OK (%d bytes)" % exe.stat().st_size if exe_ok else "NOT PRODUCED"))
    if errs:
        print("===== %d compile errors =====" % len(errs))
        for e in errs[:20]:
            print("  ", e)
    print("===== %d undefined symbols =====" % len(syms))
    for s in syms[:40]:
        print("  ", s)
    warnings = build_fd2.parse_warnings(txt)
    print("===== %d warnings =====" % len(warnings))
    for w in warnings:
        print("  ", w)
    if not (exe_ok and not syms and not errs and not warnings):
        return 1
    if build_fd2.report_cxx_public(OUT / "FD2RP.MAP") + build_fd2.report_code_object_data(OUT / "FD2RP.MAP"):
        return 1
    if gate and not cov:
        sys.path.insert(0, str(ROOT / "tools" / "asm_align"))
        import asm_align
        return asm_align.build_gate(OUT / EXE_NAME, OUT / "FD2RP.MAP", EXE_DIR, gate)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=300,
                    help="backstop seconds to wait for build.done, counted from when the "
                         "DOSBox-X slot is held (tools/dosbox_slots/)")
    ap.add_argument("--cov", action="store_true",
                    help="coverage build: -ep + tools/fd2_diff/make_pro_obj.py __PRO, "
                         "COV.BIN dumped at END (not gated)")
    args = ap.parse_args()
    return build(cov=args.cov, timeout=args.timeout)


if __name__ == "__main__":
    sys.exit(main())
