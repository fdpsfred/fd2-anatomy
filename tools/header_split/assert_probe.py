#!/usr/bin/env python3
"""assert_probe.py -- check that the layout assertions in src/include/ really
stop the compile when a struct drifts from the original layout.

Every case gets its own copy of src/include/ and a small translation unit CASE.C
that includes fd2.h (in probe it also defines two functions). The cases are
compiled by the build's compiler for the game's files (build_fd2.DEFAULT_CC) with
its production flags (tools/compiler_id/compile.py batch(); -i=include resolves
to the case's copy), in two DOSBox-X (-silent) sessions: probe first, then the
other three, whose edits need the values probe reads:

  probe    reads the compiler's own offsetof(runtime_char, hp_current) and
           sizeof(runtime_char) back from the object's code, so no layout value
           is hardcoded here
  ok       the headers unchanged             -> must compile without an error or a
                                                warning; the .obj must hold no byte in any
                                                segment and define no symbol
  badoff   the copy's ASSERT_OFFSET(runtime_char, hp_current, ...) line changed to
           the real offset + 1                -> must fail with one error, the one of a
                                                negative array size, and no .obj
  badsize  the copy's ASSERT_SIZE(runtime_char, ...) line changed to the real
           size + 1                           -> the same

Output (workspace/header_split/assert_probe/<case>/): include/ copy, CASE.C,
CASE.OBJ, out.txt (the compiler's console); session/ holds the batch file and the
DOSBox-X configuration. Each session empties the directory first, so after a full
run only the last three cases are left.
Usage : python tools/header_split/assert_probe.py      (exit 0 = all expectations met)
"""
import io
import re
import shutil
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "compiler_id"))
import cid  # noqa: E402  (object_functions: the code of an object's functions)
import compile as cc  # noqa: E402  (batch: one DOSBox-X session)
import omf  # noqa: E402
from cid import build_fd2  # noqa: E402  (DEFAULT_CC, SRC)

WS = ROOT / "workspace" / "header_split" / "assert_probe"
CC = build_fd2.DEFAULT_CC
# the message each compiler gives for an array of negative size
NEGATIVE_SIZE = {"WCC386": "E1020", "WPP386": "E035"}

PROBE_SRC = """#include "fd2.h"
FD2_EXTERN_C_BEGIN
int fd2_probe_off(void) { return offsetof(runtime_char, hp_current); }
int fd2_probe_size(void) { return sizeof(runtime_char); }
FD2_EXTERN_C_END
"""
OFF_LINE = re.compile(r"ASSERT_OFFSET\(runtime_char,\s*hp_current,\s*[^)]+\)")
SIZE_LINE = re.compile(r"ASSERT_SIZE\(runtime_char,\s*[^)]+\)")


def run_cases(cases):
    """cases: {name: (source, [(regex, replacement)] applied to include/common.h)}.
    Compile every case in one DOSBox-X session."""
    if WS.exists():
        shutil.rmtree(WS)
    WS.mkdir(parents=True)
    lines = []
    for name, (text, edits) in cases.items():
        d = WS / name
        shutil.copytree(build_fd2.SRC / "include", d / "include")
        common = d / "include" / "common.h"
        h = common.read_text(encoding="latin-1")
        for rx, new in edits:
            h, n = rx.subn(new, h)
            if n != 1:
                raise SystemExit("%s: expected one match of %s in common.h, got %d"
                                 % (name, rx.pattern, n))
        common.write_text(h, encoding="latin-1")
        io.open(d / "CASE.C", "w", encoding="latin-1", newline="\r\n").write(text)
        # each case compiles from its own directory, where the flags' -i=include
        # (relative to the current directory) is the case's header copy
        lines += [r"cd \%s" % name, r"D:\BIN\%s.EXE CASE.C -fo=CASE.OBJ > out.txt" % CC]
    if not cc.batch(lines, cc.BUILD_VERSION, WS, WS / "session", timeout=300):
        raise SystemExit("the DOSBox-X session did not finish")


def console(name):
    return (WS / name / "out.txt").read_text(encoding="latin-1", errors="replace")


def obj_path(name):
    p = WS / name / "CASE.OBJ"
    return p if p.exists() else None


def probe_values(obj):
    """{function: the immediate it loads into EAX} for the probe functions of an object."""
    vals = {}
    for fn, code in cid.object_functions(obj).items():
        for ins in code.norm():
            m = re.fullmatch(r"mov eax, (0x[0-9a-f]+|\d+)", ins)
            if m:
                vals[fn] = int(m.group(1), 0)
                break
    return vals


def content(obj):
    """What an object holds: [(segment, its length)] for the segments that are not empty, and
    its public symbols."""
    o = omf.parse(obj)
    return [(s.name, s.length) for s in o.segs if s and s.length], [n for _, _, n in o.publics]


def main():
    # Pass 1: read the real layout values from the compiler itself.
    run_cases({"probe": (PROBE_SRC, [])})
    pobj = obj_path("probe")
    if pobj is None:
        print(console("probe"))
        raise SystemExit("probe case did not compile")
    vals = probe_values(pobj)
    if set(vals) != {"fd2_probe_off", "fd2_probe_size"}:
        raise SystemExit("could not read offsetof/sizeof immediates: %r" % vals)
    off, size = vals["fd2_probe_off"], vals["fd2_probe_size"]
    print("%s runtime_char: offsetof(hp_current)=0x%X sizeof=0x%X" % (CC, off, size))

    # Pass 2: the real headers, and two copies with one assertion made wrong.
    inc = '#include "fd2.h"\n'
    cases = {
        "ok": (inc, []),
        "badoff": (inc, [(OFF_LINE, "ASSERT_OFFSET(runtime_char, hp_current, 0x%X)" % (off + 1))]),
        "badsize": (inc, [(SIZE_LINE, "ASSERT_SIZE(runtime_char, 0x%X)" % (size + 1))]),
    }
    run_cases(cases)
    fails = 0
    for name in cases:
        out = console(name).strip()
        obj = obj_path(name)
        print("===== %s: obj=%s =====" % (name, "yes" if obj is not None else "NO"))
        print(out)
        if name == "ok":
            segs, publics = content(obj) if obj is not None else (None, None)
            if obj is None or segs or publics or re.search(r"Error!|Warning!", out):
                print("  -> FAIL: expected an object with nothing in it and no message: %s %s" % (segs, publics))
                fails += 1
            else:
                print("  -> OK: compiles; the object has no byte in any segment and no symbol")
        else:
            errs = re.findall(r"Error! (E\d+)", out)
            if obj is not None or errs != [NEGATIVE_SIZE[CC]]:
                print("  -> FAIL: expected exactly one %s and no object, got %s" % (NEGATIVE_SIZE[CC], errs))
                fails += 1
            else:
                print("  -> OK: compile failed with %s (negative array size)" % NEGATIVE_SIZE[CC])
    print("RESULT: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
