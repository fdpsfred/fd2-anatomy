#!/usr/bin/env python3
"""proto_watcom_probe.py -- one-off probe (試做): what does wcc386 9.5a actually do
with enum sizes, enum-typed fields, bitfields, odd-offset words, offsetof,
anonymous union/struct and const/enum switch cases under the production flags.

The probe sources live in tools/src_ghidra_refine/proto_watcom_cases/ and are
copied at run time to workspace/src_ghidra_refine/watcom_probe/src/. Each case
is compiled inside DOSBox-X (-silent) with the production flag set imported
from tools/fd2_build/build_fd2.py (CF, delivered via the WCC386 env var) plus
per-variant -d macros; every .obj is then disassembled with host WDISASM. It
also captures `wcc386` with no argument (its option list) for the enum-size option question.

For the paired variants it prints a function-by-function instruction diff
(code bytes of each function body compared after stripping addresses), so
"identical instructions" is checked per instruction, not sampled.

Output (workspace/src_ghidra_refine/watcom_probe/):
  src/       copied case sources
  obj/       <variant>.obj
  out/       <variant>.txt wcc386 console output, help.txt (option list)
  dis/       <variant>.asm WDISASM listing
Usage : python tools/src_ghidra_refine/proto_watcom_probe.py
"""
import difflib
import io
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
import build_fd2  # noqa: E402  (CF, WATCOM, SRC, LIBS, DOSBOX)

CASES_DIR = Path(__file__).resolve().parent / "proto_watcom_cases"
WS = ROOT / "workspace" / "src_ghidra_refine" / "watcom_probe"
WDISASM = build_fd2.WATCOM / "BINNT" / "WDISASM.EXE"

# variant -> (source file, extra wcc386 options)
VARIANTS = {
    "t1enum":  ("T1ENUM.C", ""),
    "t1ei":    ("T1ENUM.C", "-ei"),         # force enums to int
    "t2enum":  ("T2FIELD.C", "-dV_ENUM"),   # enum field, enum constants
    "t2u8e":   ("T2FIELD.C", ""),           # uint8 field, enum constants
    "t2u8d":   ("T2FIELD.C", "-dV_DEF"),    # uint8 field, #define constants
    "t3bf":    ("T3BITF.C", "-dV_BF"),      # bitfields
    "t3mask":  ("T3BITF.C", ""),            # uint8 + masks
    "t4odd":   ("T4ODD.C", ""),
    "t5offs":  ("T5OFFS.C", ""),
    "t6anon":  ("T6ANON.C", ""),
    "t6union": ("T6UNION.C", ""),
    "t6struc": ("T6STRUC.C", ""),
    "t7const": ("T7CONST.C", ""),
}
PAIRS = [("t2enum", "t2u8e"), ("t2u8e", "t2u8d"), ("t3bf", "t3mask")]


def run_dosbox():
    for d in ("src", "obj", "out", "dis"):
        p = WS / d
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)
    for f in CASES_DIR.iterdir():
        if f.suffix.upper() == ".C":
            shutil.copyfile(f, WS / "src" / f.name.upper())
    done = WS / "out" / "probeok.txt"
    # 9.5a rejects -? (E1073); with no argument it prints the option list.
    bat = [r"D:\BIN\WCC386.EXE > E:\out\help.txt"]
    for v, (src, extra) in VARIANTS.items():
        bat.append(r"D:\BIN\WCC386.EXE E:\src\%s %s -fo=E:\obj\%s.obj > E:\out\%s.txt"
                   % (src, extra, v, v))
    bat += [r"echo done > E:\out\probeok.txt", "exit"]
    io.open(WS / "probe.bat", "w", encoding="latin-1", newline="\r\n").write("\n".join(bat) + "\n")
    conf = "\n".join([
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        "[dos]", "network redirector=false",
        "[autoexec]",
        'mount C "%s"' % build_fd2.SRC,
        'mount D "%s"' % build_fd2.WATCOM,
        'mount E "%s"' % WS,
        'mount F "%s"' % build_fd2.LIBS,
        "C:",
        "set WATCOM=D:\\",
        "set PATH=Z:\\;D:\\BIN;D:\\BINB",
        "set INCLUDE=D:\\H",
        "set WCC386=" + build_fd2.CF,
        r"E:\probe.bat",
    ]) + "\n"
    io.open(WS / "probe.conf", "w", encoding="latin-1", newline="\n").write(conf)
    proc = subprocess.Popen([build_fd2.DOSBOX, "-silent", "-conf", str(WS / "probe.conf")])
    t0 = time.time()
    while time.time() - t0 < 180 and not done.exists() and proc.poll() is None:
        time.sleep(0.5)
    time.sleep(1)
    if proc.poll() is None:
        proc.terminate()
    if not done.exists():
        raise SystemExit("DOSBox-X probe run did not finish")


def disasm(v):
    obj = WS / "obj" / (v + ".obj")
    if not obj.exists():
        return None
    # WDISASM parses '-' in a path as an option: bare name, cwd = obj dir.
    r = subprocess.run([str(WDISASM), obj.name], cwd=str(obj.parent),
                       capture_output=True, text=True, encoding="latin-1")
    txt = r.stdout + r.stderr
    io.open(WS / "dis" / (v + ".asm"), "w", encoding="latin-1").write(txt)
    return txt


def functions(txt):
    """{func: [instruction text]} from the _TEXT segment of a WDISASM listing.
    Fixed columns: addr(0-6) bytes(7-24) label(25-40) instruction(41-);
    continuation lines carry only bytes. Public labels start a function;
    local labels (L<n>) are kept as a marker line and their numbers dropped."""
    funcs, cur, in_text = {}, None, False
    for ln in txt.splitlines():
        if ln.startswith("Segment:"):
            in_text = "_TEXT" in ln
            continue
        if not in_text or not re.match(r"^ [0-9a-f]{4}  ", ln):
            continue
        label, ins = ln[25:41].strip(), re.sub(r"\s+", " ", ln[41:].strip())
        if label and not re.match(r"^L\d+$", label):
            cur = label
            funcs[cur] = []
        elif label:
            funcs.setdefault(cur, []).append("L$:")
        if cur and ins:
            funcs[cur].append(re.sub(r"L\d+", "L$", ins))
    return funcs


def main():
    run_dosbox()
    print("===== wcc386 option list =====")
    help_txt = (WS / "out" / "help.txt").read_text(encoding="latin-1", errors="replace")
    for ln in help_txt.splitlines():
        if re.search(r"enum|-e[ i]|\bei\b", ln, re.I):
            print("  " + ln.rstrip())
    dis = {}
    for v in VARIANTS:
        out = (WS / "out" / (v + ".txt")).read_text(encoding="latin-1", errors="replace").strip()
        dis[v] = disasm(v)
        print("===== %s (%s %s) obj=%s =====" % (v, VARIANTS[v][0], VARIANTS[v][1],
                                               "yes" if dis[v] is not None else "NO"))
        print(out)
    for a, b in PAIRS:
        if dis[a] is None or dis[b] is None:
            print("===== pair %s vs %s: missing obj =====" % (a, b))
            continue
        fa, fb = functions(dis[a]), functions(dis[b])
        print("===== pair %s vs %s =====" % (a, b))
        for fn in sorted(set(fa) | set(fb)):
            ia, ib = fa.get(fn), fb.get(fn)
            if ia == ib:
                print("  %-10s identical (%d instr)" % (fn, len(ia)))
            else:
                print("  %-10s DIFFERENT" % fn)
                for d in difflib.unified_diff(ia or [], ib or [], a, b, lineterm="", n=99):
                    print("      " + d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
