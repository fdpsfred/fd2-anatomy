"""Compile source files with WCC386 / WPP386 INSIDE DOSBox-X (-silent). No Watcom tool runs on
the host; the host only writes the batch file and reads the objects and logs afterwards.

A build is named by a tag of letters and digits, at most 8 (DOSBox-X shows host directories by
their 8.3 names); the whole-source builds use the 3-character tags where() knows. run() compiles a list of jobs in one DOSBox-X session:
    <out>/obj/<tag>/<stem>.obj      the object (absent when the compiler stopped on an error)
    <out>/log/<tag>/<stem>.txt      what the compiler printed

CLI:  python compile.py src            both compilers of 9.5a on this checkout's src/ under the small
                                       memory model (tags KAS, QAS);
                                       --versions 0ABC: of each named version (tags K?S, Q?S);
                                       --compilers CP: both under the build's flags (C?S, P?S)
      python compile.py build          src/ as the build compiles it: each file with the build's
                                       compiler for it, build_fd2.file_cc (tag BAS)
      python compile.py options        both compilers of 9.5a on src/ under each option set of
                                       OPTSETS (tags K01.., Q01.., in workspace/compiler_id/opt/);
                                       --compilers as for src
      python compile.py status         per tag: objects, files with errors
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

import cid
from cid import build_fd2

import dosbox_slots  # noqa: E402  (cid put tools/dosbox_slots on sys.path)

# installed versions: letter used in tags -> directory next to the build's Watcom directory
VERSIONS = {"0": "WATCOM_9.5", "A": "WATCOM_9.5a", "B": "WATCOM_9.5b", "C": "WATCOM_9.5c"}
# K and Q are the two compilers under the small memory model: the build's flags give the flat
# model, under which WCC386 puts const data and the initial values of local arrays at the start
# of _TEXT and refers to them by address, so that omf.functions cannot tell those bytes are data
# and refuses the object. Whole-source comparisons of the two compilers therefore use K and Q; the two models
# differ only in the ES loads in front of string instructions (memmodel.py).
COMPILERS = {"C": "WCC386", "P": "WPP386", "K": "WCC386", "Q": "WPP386"}
MODEL = {"K": ["-ms"], "Q": ["-ms"]}
# tag letter of "each file with the build's compiler for it" (build_fd2.file_cc)
BUILD_CC = "B"
BUILD_VERSION = "A"

OUT = cid.WORK / "build"
OPT = cid.WORK / "opt"
# option sets for whole-source builds, appended to the build's flags; index 0 is unused so that
# tag C01 is OPTSETS[1]
OPTSETS = [None, ["-od"], ["-d1"], ["-d2"], ["-ox"], ["-os"], ["-ot"], ["-oneatx"], ["-otexan"],
           ["-oa"], ["-oi"], ["-ol"], ["-or"], ["-on"], ["-oe"], ["-s"],
           # the hand-assembly functions' portable C versions, with and without the stack probe
           ["-DFD2_PORTABLE_C"], ["-s", "-DFD2_PORTABLE_C"], ["-s", "-os", "-DFD2_PORTABLE_C"],
           ["-s", "-ot", "-DFD2_PORTABLE_C"], ["-s", "-ox", "-DFD2_PORTABLE_C"],
           ["-s", "-of", "-DFD2_PORTABLE_C"], ["-s", "-of+", "-DFD2_PORTABLE_C"],
           ["-oneatx", "-DFD2_PORTABLE_C"], ["-s", "-oneatx", "-DFD2_PORTABLE_C"]]


def watcom_dir(version: str) -> Path:
    """The install of one version. The build's own directory (%WATCOM% or the default) is version
    A; the others are its siblings."""
    if version == BUILD_VERSION:
        return build_fd2.WATCOM
    return build_fd2.WATCOM.parent / VERSIONS[version]


def installed_versions():
    return [v for v in VERSIONS if (watcom_dir(v) / "BIN" / "WPP386.EXE").is_file()
            and (watcom_dir(v) / "BIN" / "WCC386.EXE").is_file()]


def tag(compiler: str, version: str) -> str:
    """compiler 'C'|'P'|'K'|'Q'|'B' (BUILD_CC), version '0'|'A'|'B'|'C', then 'S' for src/."""
    return compiler + version + "S"


def where(t: str):
    """(directory the tag was built in, source tree it was built from)."""
    if len(t) == 3 and t[0] in COMPILERS and t[1:].isdigit():
        return OPT, build_fd2.SRC
    if len(t) == 3 and t[0] in (*COMPILERS, BUILD_CC) and t[1] in VERSIONS and t[2] == "S":
        return OUT, build_fd2.SRC
    raise SystemExit("unknown tag %r" % t)


def batch(lines, version: str, src: Path, out: Path, timeout: int = 2400, cf: str = None,
          include: str = None, redirector: bool = False) -> bool:
    """Run DOS command lines in one DOSBox-X session: C: = src (the current directory), D: = the
    Watcom install of `version`, E: = out, F: = libs/. The build's flags of each compiler
    (build_fd2.CC_CF) reach it through its environment variable, as in the real build; cf, one
    string, replaces them for both. redirector: DOSBox-X's network redirector, off in every
    build because WLINK does not start with it on (quirks.py measures that).
    True when the batch ran to its end."""
    out.mkdir(parents=True, exist_ok=True)
    for line in lines:
        if len(line) > 120:
            raise SystemExit("batch line too long for COMMAND.COM: %s" % line)
    done = out / "batch.end"
    if done.exists():
        done.unlink()
    bat = list(lines) + [r"echo done > E:\batch.end", "exit"]
    (out / "batch.bat").write_bytes(("\r\n".join(bat) + "\r\n").encode("latin-1"))
    flags = build_fd2.cc_cf() if cf is None else {c: cf for c in build_fd2.COMPILERS}
    conf = "\n".join([
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        "[dos]", "network redirector=%s" % ("true" if redirector else "false"),
        "[autoexec]",
        'mount C "%s"' % src, 'mount D "%s"' % watcom_dir(version), 'mount E "%s"' % out,
        'mount F "%s"' % build_fd2.LIBS,
        "C:", "set WATCOM=D:\\", r"set PATH=Z:\;D:\BIN;D:\BINB",
        "set INCLUDE=" + (include or r"D:\H"),
        *build_fd2.cc_env_lines(flags),
        r"E:\batch.bat",
    ]) + "\n"
    (out / "batch.conf").write_bytes(conf.encode("latin-1"))
    with dosbox_slots.slot("compiler_id") as slot:
        proc = slot.popen(["-silent", "-conf", str(out / "batch.conf")])
        t0 = time.time()
        while time.time() - t0 < timeout and not done.exists() and proc.poll() is None:
            time.sleep(1)
        time.sleep(1)
    return done.exists()


def run(jobs, version: str, src: Path, out: Path, timeout: int = 2400, cf: str = None,
        include: str = None) -> bool:
    """jobs: [(tag, 'WCC386'|'WPP386', path relative to src, object stem, [extra options])].
    True when the batch ran to its end."""
    out.mkdir(parents=True, exist_ok=True)
    for t in sorted({j[0] for j in jobs}):
        if len(t) > 8 or not t.isalnum():
            raise SystemExit("tag %r: at most 8 letters and digits" % t)
        for d in ("obj", "log"):
            p = out / d / t
            if p.exists():
                shutil.rmtree(p)
            p.mkdir(parents=True)
    lines = [r"D:\BIN\%s.EXE %s %s -fo=E:\obj\%s\%s.obj > E:\log\%s\%s.txt"
             % (cc, rel.replace("/", "\\"), " ".join(extra), t, stem, t, stem)
             for t, cc, rel, stem, extra in jobs]
    t0 = time.time()
    ok = batch(lines, version, src, out, timeout, cf, include)
    print("[compile] %d jobs with %s: finished %s, %.0f s" % (len(jobs), VERSIONS[version], ok, time.time() - t0))
    return ok


def file_opts(rel: str):
    """The build's own options of one source file (build_fd2.FILE_CF), as a list."""
    return build_fd2.file_cf(rel).split()


def letter_opts(c: str, rel: str):
    """The options on the command line of one source file under the compiler letter c: the
    file's own, then the letter's memory model option (MODEL)."""
    return file_opts(rel) + MODEL.get(c, [])


def not_its_compiler(c: str, rel: str) -> bool:
    """True when the build gives this source file to another compiler than the letter c's (a
    vendor module of build_fd2.FILE_CC): such a file may fail to compile under c, and it holds
    no game function."""
    return build_fd2.FILE_CC.get(rel.replace("\\", "/"), COMPILERS[c]) != COMPILERS[c]


def src_jobs(version: str, src: Path, compilers="CP"):
    """The jobs that compile every file of src once per letter of compilers: a letter of
    COMPILERS with that compiler (K and Q with the small model's option), BUILD_CC with the
    build's compiler for the file."""
    return [(tag(c, version), build_fd2.file_cc(rel) if c == BUILD_CC else COMPILERS[c], rel, stem,
             letter_opts(c, rel))
            for c in compilers for rel, stem in build_fd2.src_obj_list(src)]


def copy_src(dest: Path, src: Path = None):
    """A fresh copy of src/ for an experiment that edits it."""
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(build_fd2.SRC if src is None else src, dest)


def result(out: Path, t: str, stem: str):
    """(object path or None, the compiler's output). None when the compiler reported an error."""
    log = out / "log" / t / (stem + ".txt")
    if not log.exists():
        raise SystemExit("no compiler log %s: run compile.py first" % log)
    text = log.read_text(encoding="latin-1", errors="replace")
    obj = out / "obj" / t / (stem + ".obj")
    if not obj.exists() or "Error!" in text:
        return None, text
    return obj, text


def errors(text: str):
    return [ln.strip() for ln in text.splitlines() if "Error!" in ln]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["src", "build", "options", "status"])
    ap.add_argument("--versions", default=BUILD_VERSION,
                    help="src: letters of %s (default: %s)" % ("".join(VERSIONS), BUILD_VERSION))
    ap.add_argument("--compilers", default="KQ", help="src, options: letters of %s (default: KQ)" % "".join(COMPILERS))
    ap.add_argument("--sets", default=None, help="options: comma-separated indices of OPTSETS (default: all)")
    a = ap.parse_args()
    if not a.compilers or set(a.compilers) - set(COMPILERS):
        raise SystemExit("--compilers: letters of %s" % "".join(COMPILERS))
    if a.what == "src":
        missing = [v for v in a.versions if v not in installed_versions()]
        if missing:
            raise SystemExit("not installed: %s" % " ".join(VERSIONS.get(v, v) for v in missing))
        ok = True
        for v in a.versions:
            ok &= run(src_jobs(v, build_fd2.SRC, a.compilers), v, build_fd2.SRC, OUT)
        return 0 if ok else 1
    if a.what == "build":
        return 0 if run(src_jobs(BUILD_VERSION, build_fd2.SRC, BUILD_CC), BUILD_VERSION,
                        build_fd2.SRC, OUT) else 1
    if a.what == "options":
        ok = True
        for k in ([int(x) for x in a.sets.split(",")] if a.sets else range(1, len(OPTSETS))):
            jobs = [("%s%02d" % (c, k), COMPILERS[c], rel, stem, letter_opts(c, rel) + OPTSETS[k])
                    for c in a.compilers for rel, stem in build_fd2.src_obj_list()]
            ok &= run(jobs, BUILD_VERSION, build_fd2.SRC, OPT)
        return 0 if ok else 1
    for base in (OUT, OPT):
        for d in sorted((base / "log").iterdir()) if (base / "log").is_dir() else []:
            bad = [p.stem for p in sorted(d.glob("*.txt")) if errors(p.read_text(encoding="latin-1"))]
            n = len(list((base / "obj" / d.name).glob("*.obj")))
            print("%-8s objects %3d, files with errors %2d %s" % (d.name, n, len(bad), " ".join(bad)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
