#!/usr/bin/env python3
"""build_fd2.py -- build the production FD2.EXE from src/ ONLY.

Self-contained: compiling and linking depend on NOTHING under tests/. The test build
(tools/code_emit/build_test.py) compiles src/ + tests/, links TEST.EXE, runs the
suite, and wipes tests/OUT each run. This tool instead:
  - scans src/ for *.c and compiles each (no tests/, no testmain/testglob)
  - compiles life/main.c WITHOUT -Dmain so the entry stays `main` (the Watcom
    CRT cmain386 contract). The test build aliases that one file to fd2_main to
    coexist with testmain.c's own main(); the production EXE must NOT.
  - links a src-only directive (ailv3.lib via F: + CRT)
  - writes everything to its OWN dir (workspace/fd2_build/exe), so a test build
    can never clobber FD2.EXE and vice versa.
  - after a clean link, checks that no public symbol of the map has a C++ name
    (wlink_map.cxx_public_problems: a global that no header declares inside extern "C") and
    that the code object holds no data symbol of a module compiled from src/
    (wlink_map.code_object_data_problems: a const object that is not an array),
    then runs the hand-assembly instruction gate
    (tools/asm_align/asm_align.py) on FD2.EXE + its map, with the judge's records
    in tests/asm_align/ -- the only thing it reads under tests/. A gate failure
    fails the build.

Everything the build needs (compiler flags, mount paths, obj naming, the link
directive) is defined HERE, not borrowed from tests/. The flags below MUST stay
ABI-identical to the test build's FD2 settings (-3s stack-call, flat model, -zp4, 387)
so the two executables are binary-compatible -- the ONLY intentional difference
is that production drops `-i=E:\\include` (that path is tests/include, a
test-fixture override dir the production build must not see) and drops -Dmain.

Output: workspace/fd2_build/exe/out/FD2.EXE  (+ obj/*.obj, build.out, fd2.map)
Usage : python tools/fd2_build/build_fd2.py [--timeout 300]
        (--map is still accepted: the map is always written, the gate reads it)
        python tools/fd2_build/build_fd2.py --src DIR --libs DIR --out DIR --no-gate
        builds another source tree (the src/ and libs/ of an exported commit) into DIR/out/,
        with the map and without the gate; tools/shared_cache/ runs an exported commit's own
        copy of this script that way, so these four options are a contract across commits.
Exit  : 0 iff FD2.EXE was produced with 0 undefined symbols, 0 compiler or linker errors and warnings,
        no public symbol of the map has a C++ name, the game has no data symbol in the code
        object, and the gate passed, else 1.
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
LIBS = ROOT / "libs"
# Watcom install (external to repo): honour %WATCOM%, else the home-dir default.
WATCOM = Path(os.environ.get("WATCOM") or Path.home() / "Documents" / "WATCOM_9.5_series" / "WATCOM_9.5a")
EXE_DIR = ROOT / "workspace" / "fd2_build" / "exe"   # isolated; NOT tests/OUT
# the shared cap on DOSBox-X processes. When tools/shared_cache/ runs an exported commit's copy
# of this script, the export has no tools/dosbox_slots/: the caller puts its own on PYTHONPATH
# and holds the slot this run uses
sys.path.insert(0, str(ROOT / "tools" / "dosbox_slots"))
import dosbox_slots  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wlink_map  # noqa: E402  (next to this script, also in an exported commit)

# Compile flags -- ABI-identical to the original FD2 settings. -3s = 386
# stack-call cdecl (matches CLIB3S + the extracted AIL lib); -zp4 pack.
# No -m option: the flat memory model (-mf, the compilers' default), which the
# original's game functions and its DLLLOAD.C module were compiled for
# (rebuild_info/original_compiler.md). -i=include is C:\include = src/include
# (the project headers); -i=F:\ailv3 is the vendor header.
# -fp5 -fpi: original FD2 FP model, inline 387 instructions (-fpi is also the compilers'
# default). -fpi87 gives the same code, but only under -fpi does an object with floating-point
# code refer to __init_387_emulator, which brings the 387 emulator into the EXE as in the original
# (rebuild_info/original_compiler.md). Neither option decides how sqrt(), sin() and cos() are
# called; the compiler does. WPP386 calls the library functions by name, as the original's game
# code does. WCC386 calls the IF@D* helpers math.h's intrinsic pragma stands for, unless
# __NO_MATH_OPS is defined before <math.h>; no file it compiles here uses <math.h>.
# NO -s: the original binary carries a stack probe (PUSH n / CALL __CHK) in
# the prologue of every complete game function its compiler generated (the hand-assembly
# functions have none); -s would strip them from the rebuild. With a 4KB
# DGROUP stack whose bottom sits right above game globals, an unprobed
# overflow silently corrupts state instead of halting cleanly like the
# original, so stack checking stays ON to match vendor behavior.
# FD2_PORTABLE_C deliberately NOT defined: a hand-assembly function with two
# versions in src/ compiles as its whole-body #pragma aux version, which executes
# the original's instructions one for one (ADR 0001; checked by the asm_align
# gate below). -DFD2_PORTABLE_C selects the portable C versions instead (the
# C-version build of tools/timing and tools/func_io, never gated); this script
# and tools/fd2_play/build_replay.py must define it together or not at all.
# Delivered via each compiler's own env var, WCC386 / WPP386 (the Watcom-native
# default-options channel), NOT expanded inline with %CF% in build.bat: a program gets
# at most 126 chars of command tail after %VAR% expansion, which silently drops the trailing
# -fo= object path (this is what broke the replay build once its CF grew to 97 chars).
CF = r"-bt=dos4g -fp5 -fpi -3s -zp4 -i=include -i=F:\ailv3"

# The two compilers of the build: the C compiler WCC386 and the C++ compiler WPP386 (a .c file
# named on WPP386's command line is compiled as C++). Each takes its flags from the environment
# variable of its own name, so the two sets may differ.
CC_CF = {"WCC386": CF, "WPP386": CF}
COMPILERS = tuple(CC_CF)
# The compiler of a source file: DEFAULT_CC, unless FILE_CC names another. A file that is not
# under src/ (the unit tests, the replay harness) is compiled with DEFAULT_CC. Every tool that
# compiles src/ takes it from file_cc(), like file_cf() below.
#   DEFAULT_CC     WPP386: the original's game functions are the C++ compiler's output, from
#                C-style source (rebuild_info/original_compiler.md).
#   ail/dllload.c  WCC386: the sound library's support module DLLLOAD.C is the C compiler's
#                output (rebuild_info/original_compiler.md), whatever DEFAULT_CC is.
DEFAULT_CC = "WPP386"
FILE_CC = {"ail/dllload.c": "WCC386"}


def file_cc(rel):
    """The compiler of one source file, 'WCC386' or 'WPP386': rel is its path under src/, with
    either kind of slash."""
    return FILE_CC.get(rel.replace("\\", "/"), DEFAULT_CC)


def cc_cf(extra_cf=""):
    """{compiler: its flags}, each with extra_cf appended: what the environment variables of a
    build hold."""
    return {cc: cf + " " + extra_cf if extra_cf else cf for cc, cf in CC_CF.items()}


def cc_env_lines(flags=None, suffix=""):
    """The `set WCC386=...` / `set WPP386=...` lines of a DOSBox-X autoexec; flags is
    {compiler: flags} (None = cc_cf()), suffix is appended to each."""
    flags = cc_cf() if flags is None else flags
    return ["set %s=%s%s" % (cc, flags[cc], suffix) for cc in COMPILERS]


def compile_line(source, obj_path, cc=None, own="", redirect=""):
    """One DOS command line that compiles `source` (as the batch names it) to obj_path with the
    compiler cc (None = DEFAULT_CC) and the options `own`; redirect is the output redirection."""
    words = [r"D:\BIN\%s.EXE" % (cc or DEFAULT_CC), source, own, "-fo=" + obj_path, redirect]
    return " ".join(w for w in words if w)


# Options of single source files, put on that file's command line (they come after the
# environment variable's options, so they win). Every tool that compiles src/ takes them from
# file_cf(): this build, tools/fd2_play/build_replay.py, tools/compiler_id/compile.py,
# tools/ail_extract/src_pool.py; the
# committed tests/build.bat is checked against it by tools/code_emit/build_test.py.
#   ail/dllload.c  -4s: the sound library's support module DLLLOAD.C, which the vendor
#                compiled apart from the game. With 486 instruction selection its 18 functions
#                are the C compiler's output instruction for instruction (with -3s 13 of them
#                differ; -4s and -5s give the same code for this file). Like the game's files
#                it gets no -m option: under the flat model WCC386 puts the initial values of
#                its two local arrays into the code segment, in front of the first function, as
#                in the original. Evidence: rebuild_info/original_compiler.md.
FILE_CF = {"ail/dllload.c": "-4s"}


def file_cf(rel):
    """The extra options of one source file ('' for most): rel is its path under src/, with
    either kind of slash."""
    return FILE_CF.get(rel.replace("\\", "/"), "")

# Link directive pieces. ailv3.lib from libs/ (mounted F:); CRT by full Watcom
# path (D:). What ailv3.lib needs from outside itself and the CRT -- the DLLLOAD.C module's
# functions and its two hooks -- is defined by src/ail/dllload.c.
AIL_LIB = r"F:\ailv3\ailv3.lib"
CRT_LIBS = [r"D:\LIB386\DOS\CLIB3S.LIB",
            r"D:\LIB386\MATH387S.LIB",
            r"D:\LIB386\DOS\EMU387.LIB"]

# Symbols the linker looks up first, in this order. wlink takes the library modules in the order in
# which their symbols became undefined, and a module's data follows that of the module taken before
# it. The memory AIL_internal_register_mix_globals locks ends one byte behind the sound library's
# last variable, so that byte is the original's only when the same module comes next as there: the
# C library's math2err module, which sqrt brings in. Without the first name that module comes before
# the mixer, without the second others come in between.
# tools/ail_extract/verify_lib.py --exe checks the result.
REFERENCES = ("AIL_startup", "sqrt")

# Object-stem naming = leaf filename stem minus underscores, first 8 chars,
# collision -> trailing digit. One curated exception: life/main.c -> lifemain
# (the rule would give `main`; lifemain is domain-qualified and avoids confusion
# with the C entry symbol). The main module is compiled and linked first; the module name in
# the LE header comes from the output file's name, not from it.
OBJ_OVERRIDE = {"life/main.c": "lifemain"}
MAIN_OBJ = "lifemain"


def src_obj_list(src=None):
    """[(rel, obj)] for every src/*.c (src None = the module's SRC at the call), obj stems
    unique <=8 chars. No tests/ dep."""
    src = SRC if src is None else src
    items, reserved = [], set()
    for p in sorted(src.rglob("*.c")):
        rel = p.relative_to(src).as_posix()
        if rel in OBJ_OVERRIDE:
            obj = OBJ_OVERRIDE[rel]
        else:
            stem = rel.rsplit("/", 1)[-1][:-2]      # leaf, drop '.c'
            base = stem.replace("_", "")[:8]
            obj, i = base, 0
            while obj in reserved or not obj:
                i += 1
                obj = base[:8 - len(str(i))] + str(i)
        if obj in reserved:
            raise SystemExit("obj stem collision: %s -> %s" % (rel, obj))
        reserved.add(obj)
        items.append((rel, obj))
    return items


def gen_lnk(src_list, with_map=False, extra_objs=()):
    """src-only wlink directive: every src .obj (main first) + ailv3.lib + CRT.
    with_map appends `option map` so wlink also emits a symbol map (where every
    symbol was placed), `option statics` so the map
    also lists static symbols (the asm_align gate names fixup targets by them) and
    `option verbose` so it lists every module's part of every segment;
    the EXE is the same with or without any of them. extra_objs are file names in the
    root of the output directory (drive E:), linked after the src objects."""
    ordered = sorted(src_list, key=lambda t: t[1] != MAIN_OBJ)
    L = ["system dos4g", r"name E:\out\FD2.EXE"]
    L += [r"file E:\out\obj\%s.obj" % obj for _, obj in ordered]
    L += [r"file E:\%s" % name for name in extra_objs]
    L += ["reference %s" % name for name in REFERENCES]
    L.append("library %s" % AIL_LIB)
    L += ["library %s" % lib for lib in CRT_LIBS]
    if with_map:
        L.append(r"option map=E:\out\fd2.map")
        L.append("option statics")  # static symbols in the map too (tools/asm_align)
        # the map's "Module Segments" section: where each module's part of each segment lies
        # (tools/code_compare cuts the data at them); the EXE is the same with or without it
        L.append("option verbose")
    return "\n".join(L) + "\n"


def gen_build_bat(src_list):
    """Compile every src .c with its compiler file_cc() -- whose flags are in the environment
    variable of the compiler's name -- plus its own file_cf() (main.c WITHOUT -Dmain), then
    link."""
    ordered = sorted(src_list, key=lambda t: t[1] != MAIN_OBJ)   # main first
    L = [r"echo === compile src (FD2.EXE, no tests) === > E:\out\build.out"]
    for rel, obj in ordered:
        L.append(compile_line(rel.replace("/", "\\"), r"E:\out\obj\%s.obj" % obj, file_cc(rel),
                              file_cf(rel), r">> E:\out\build.out"))
    L.append(r"echo === link FD2.EXE === >> E:\out\build.out")
    L.append(r"D:\BIN\WLINK.EXE @E:\fd2.lnk >> E:\out\build.out")
    L.append(r"echo done > E:\out\build.done")
    L.append("exit")
    return "\n".join(L) + "\n"


def gen_conf(exe_dir=EXE_DIR, cf=None, src=None, libs=None):
    """Independent DOSBox conf: C:=src, D:=Watcom, E:=our isolated exe_dir,
    F:=libs (None = the module's SRC / LIBS at the call). Autoexec sets the env + the two
    compilers' flags (cf: {compiler: flags}, None = cc_cf()) and runs our src-only build.bat."""
    src = SRC if src is None else src
    libs = LIBS if libs is None else libs
    lines = [
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        # DOSBox-X 2026.08.02 (Win32 build) routes INT 21h/3Eh on the inherited AUX
        # handle (3) into its network-redirector close path, which fails; WLINK
        # closes stdaux at startup and aborts with Error 2010. Turning the redirector
        # off restores normal DOS close semantics.
        "[dos]", "network redirector=false",
        "[autoexec]",
        'mount C "%s"' % str(src),
        'mount E "%s"' % str(exe_dir),
        'mount D "%s"' % str(WATCOM),
        'mount F "%s"' % str(libs),
        "C:",
        r"if not exist E:\out md E:\out",
        r"if not exist E:\out\obj md E:\out\obj",
        "set WATCOM=D:\\",
        "set PATH=Z:\\;D:\\BIN;D:\\BINB",
        "set INCLUDE=D:\\H",
        *cc_env_lines(cf),
        r"E:\build.bat",
    ]
    return "\n".join(lines) + "\n"


UNDEFINED_RE = re.compile(r"^(?:file\s+(?P<obj>[^\s(]+)[^:]*(?::[^:]*?)??:\s+)?undefined symbol\s+(?P<sym>.+?)\s*$"
                          r"|^(?:Warning\(\d+\):\s+)?(?P<ref>.+?)\s+is an undefined reference")


def undefined_refs(txt):
    """{undefined symbol: the objects whose lines name it} from the linker's lines of build.out.
    A symbol written the C++ way is reduced to its identifier (wlink_map.identifier)."""
    refs = {}
    for line in txt.splitlines():
        m = UNDEFINED_RE.search(line.strip())
        if m:
            text = m.group("sym") or m.group("ref")
            objs = refs.setdefault(wlink_map.identifier(text) or text, set())
            if m.group("obj"):
                objs.add(re.split(r"[\\/]", m.group("obj"))[-1])
    return refs


def parse_undefined(txt):
    return sorted(undefined_refs(txt))


# a compiler warning is `file(line): Warning! W106: ...`, a linker warning `Warning(1028): ...`
WARNING_RE = re.compile(r"Warning[!(]")


def parse_warnings(txt):
    """Every compiler or linker warning line of build.out."""
    return [line.strip() for line in txt.splitlines() if WARNING_RE.search(line)]


ERROR_RE = re.compile(r"Error!|\b[1-9]\d* errors?\b")


def parse_errors(txt):
    """Every compiler or linker error line of build.out, and every per-file summary line that
    counts errors. A compiler that reports an error may still write the object, so the link can
    succeed: build.out is the only place that tells."""
    return [line.strip() for line in txt.splitlines() if ERROR_RE.search(line)]


def report_cxx_public(mp):
    """Print the public symbols of the map mp that have a C++ name (wlink_map); -> how many.
    A map that cannot be read counts as one."""
    try:
        bad = wlink_map.cxx_public_problems(Path(mp).read_text(encoding="latin-1"))
    except (OSError, wlink_map.MapError) as e:
        bad = ["map %s: %s" % (mp, e)]
    print("===== %d public symbols with a C++ name =====" % len(bad))
    for b in bad:
        print("  ", b)
    return len(bad)


def report_code_object_data(mp):
    """Print the symbols of the map mp that are in the code object, belong to a module compiled
    from src/ and are not functions (wlink_map.code_object_data_problems); -> how many.
    A map that cannot be read counts as one."""
    try:
        bad = wlink_map.code_object_data_problems(Path(mp).read_text(encoding="latin-1"), vendor=FILE_CC)
    except (OSError, wlink_map.MapError) as e:
        bad = ["map %s: %s" % (mp, e)]
    print("===== %d data symbols of the game in the code object =====" % len(bad))
    for b in bad:
        print("  ", b)
    return len(bad)


def build(exe_dir=EXE_DIR, extra_cf="", extra_objs=(), with_map=False, timeout=300,
          gate=True, src=None, libs=None):
    """Compile src/ and link exe_dir/out/FD2.EXE; 0 iff it was produced with 0 undefined
    symbols, 0 errors and 0 warnings, no public symbol of the map (when there is one) has a C++ name, no
    module compiled from src/ has a data symbol in the code object, and the asm_align gate passed. The production build is build(EXE_DIR). A variant
    gets its own exe_dir, extra_cf appended to both compilers' flags (tools/timing/'s portable C build), and
    extra_objs: .obj files it already placed in the root of exe_dir, linked after the src objects
    (tools/wgd/blockcov.py's block-coverage build).
    gate: True = the asm_align gate with the judge's files in tests/asm_align/ (forces the map);
    a (functions, records) or (functions, records, no-return list) tuple = the gate with those
    files; False = no gate, only for a build
    whose code is by design not the program compared (-ep instrumentation, a modified src copy,
    a mainline commit rebuilt for the shared cache: it passed the gate when it was merged).
    src, libs: the source tree and the vendor library tree; None = the module's SRC / LIBS as
    they are at the call (callers that build a patched copy of src/ set build_fd2.SRC)."""
    src = SRC if src is None else src
    libs = LIBS if libs is None else libs
    if gate:
        with_map = True
    out = exe_dir / "out"
    obj_dir = out / "obj"
    cf = cc_cf(extra_cf)
    if not (libs / "ailv3" / "ailv3.lib").is_file():
        raise SystemExit("missing %s" % (libs / "ailv3" / "ailv3.lib"))
    obj_dir.mkdir(parents=True, exist_ok=True)
    src_list = src_obj_list(src)

    conf = exe_dir / "fd2build.conf"
    for path, newline, text in ((exe_dir / "fd2.lnk", "\n", gen_lnk(src_list, with_map, extra_objs)),
                                (exe_dir / "build.bat", "\r\n", gen_build_bat(src_list)),
                                (conf, "\n", gen_conf(exe_dir, cf, src, libs))):
        with io.open(path, "w", encoding="latin-1", newline=newline) as f:
            f.write(text)

    exe, done, bout, mp = out / "FD2.EXE", out / "build.done", out / "build.out", out / "fd2.map"
    for f in (exe, done, bout, mp):
        if f.exists():
            f.unlink()
    if obj_dir.is_dir():
        # case-insensitive FS: a single .obj suffix check (globbing *.obj AND
        # *.OBJ would list each file twice on Windows -> double-unlink crash).
        for p in obj_dir.iterdir():
            if p.is_file() and p.suffix.lower() == ".obj":
                p.unlink()

    print("[build_fd2] compiling %d src .obj + linking -> %s" % (len(src_list), out))
    # the timeout starts once the slot is held; leaving the slot kills a DOSBox-X still up
    with dosbox_slots.slot("build_fd2") as slot:
        proc = slot.popen(["-silent", "-conf", str(conf)])
        t0 = time.time()
        while time.time() - t0 < timeout:
            if done.exists() or proc.poll() is not None:
                break
            time.sleep(1)
        time.sleep(1)

    txt = bout.read_text(encoding="latin-1", errors="replace") if bout.exists() else ""
    syms = parse_undefined(txt)
    exe_ok = exe.exists()
    print("\n===== wlink / build tail =====")
    print("\n".join(txt.splitlines()[-15:]) if txt else "(no build.out)")
    print("\n===== FD2.EXE: %s ====="
          % ("OK (%d bytes) -> %s" % (exe.stat().st_size, exe) if exe_ok
             else "NOT PRODUCED"))
    print("===== %d undefined symbols =====" % len(syms))
    for s in syms[:40]:
        print("  ", s)
    if len(syms) > 40:
        print("  ... (%d more)" % (len(syms) - 40))
    if with_map:
        print("===== map: %s =====" % (mp if mp.exists() else "NOT PRODUCED"))
    errs = parse_errors(txt)
    print("===== %d errors =====" % len(errs))
    for e in errs[:40]:
        print("  ", e)
    warnings = parse_warnings(txt)
    print("===== %d warnings =====" % len(warnings))
    for w in warnings:
        print("  ", w)
    if not (exe_ok and not syms and not errs and not warnings):
        return 1
    if with_map and (report_cxx_public(mp) + report_code_object_data(mp)):
        return 1
    if gate:
        sys.path.insert(0, str(ROOT / "tools" / "asm_align"))
        import asm_align
        return asm_align.build_gate(exe, mp, exe_dir, gate)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=300,
                    help="backstop seconds to wait for build.done, counted from when the "
                         "DOSBox-X slot is held (tools/dosbox_slots/)")
    ap.add_argument("--map", action="store_true",
                    help="accepted for older callers; the map (out/fd2.map) is always written "
                         "because the asm_align gate reads it")
    ap.add_argument("--src", type=Path, default=SRC, help="source tree (default: this checkout's src/)")
    ap.add_argument("--libs", type=Path, default=LIBS,
                    help="vendor library tree (default: this checkout's libs/)")
    ap.add_argument("--out", type=Path, default=EXE_DIR,
                    help="build directory; FD2.EXE and fd2.map go to its out/ (default: %s)" % EXE_DIR)
    ap.add_argument("--no-gate", action="store_true",
                    help="skip the asm_align gate (only for rebuilding a commit that already passed it)")
    args = ap.parse_args()
    return build(args.out.resolve(), with_map=True, timeout=args.timeout, gate=not args.no_gate,
                 src=args.src.resolve(), libs=args.libs.resolve())


if __name__ == "__main__":
    sys.exit(main())
