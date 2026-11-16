#!/usr/bin/env python3
"""assert_probe.py -- check that the layout assertions in src/include/ really
stop the compile when a struct drifts from the original layout.

Every case gets its own copy of src/include/ and a one-line translation unit
CASE.C that includes fd2.h; all cases are compiled in one DOSBox-X (-silent)
session by wcc386 9.5a with the production flag set imported from
tools/fd2_build/build_fd2.py (gen_conf, CF; -i=include resolves to the case's copy):

  probe    reads the compiler's own offsetof(runtime_char, hp_current) and
           sizeof(runtime_char) back from the WDISASM listing, so no layout value
           is hardcoded here
  ok       the headers unchanged             -> must compile; the .obj must hold
                                                no segment at all (no code, no data)
  badoff   the copy's ASSERT_OFFSET(runtime_char, hp_current, ...) line changed to
           the real offset + 1                -> must fail with E1020, no .obj
  badsize  the copy's ASSERT_SIZE(runtime_char, ...) line changed to the real
           size + 1                           -> must fail with E1020, no .obj

Output (workspace/header_split/assert_probe/<case>/): include/ copy, CASE.C,
CASE.OBJ, out.txt (wcc386 console), case.asm (WDISASM listing).
Usage : python tools/header_split/assert_probe.py      (exit 0 = all expectations met)
"""
import io
import re
import shutil
import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
import build_fd2  # noqa: E402  (CF, WATCOM, SRC, LIBS, DOSBOX)

WS = ROOT / "workspace" / "header_split" / "assert_probe"
WDISASM = build_fd2.WATCOM / "BINNT" / "WDISASM.EXE"

PROBE_SRC = """#include "fd2.h"
int probe_off(void) { return offsetof(runtime_char, hp_current); }
int probe_size(void) { return sizeof(runtime_char); }
"""
OFF_LINE = re.compile(r"ASSERT_OFFSET\(runtime_char,\s*hp_current,\s*[^)]+\)")
SIZE_LINE = re.compile(r"ASSERT_SIZE\(runtime_char,\s*[^)]+\)")


def run_cases(cases):
    """cases: {name: (source, [(regex, replacement)] applied to include/common.h)}.
    Compile every case in one DOSBox-X session."""
    if WS.exists():
        shutil.rmtree(WS)
    WS.mkdir(parents=True)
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
    # build_fd2.gen_conf mounts WS as E: and runs E:\build.bat with the production
    # environment; each case compiles from its own directory, where CF's -i=include
    # (relative to the current directory) is the case's header copy.
    done = WS / "probeok.txt"
    bat = ["E:"]
    for n in cases:
        bat += [r"cd \%s" % n, r"D:\BIN\WCC386.EXE CASE.C -fo=CASE.OBJ > out.txt"]
    bat += [r"echo done > E:\probeok.txt", "exit"]
    io.open(WS / "build.bat", "w", encoding="latin-1", newline="\r\n").write("\n".join(bat) + "\n")
    io.open(WS / "probe.conf", "w", encoding="latin-1", newline="\n").write(build_fd2.gen_conf(exe_dir=WS))
    proc = subprocess.Popen([build_fd2.DOSBOX, "-silent", "-conf", str(WS / "probe.conf")])
    try:
        proc.wait(timeout=180)          # build.bat ends with "exit", which closes DOSBox-X
    except subprocess.TimeoutExpired:
        proc.terminate()
        raise SystemExit("DOSBox-X probe run did not exit within 180 s")
    if not done.exists():
        raise SystemExit("DOSBox-X exited before the probe batch finished")


def console(name):
    return (WS / name / "out.txt").read_text(encoding="latin-1", errors="replace")


def disasm(name):
    obj = WS / name / "CASE.OBJ"
    if not obj.exists():
        return None
    # WDISASM parses '-' in a path as an option: bare name, cwd = obj dir.
    r = subprocess.run([str(WDISASM), obj.name], cwd=str(obj.parent),
                       capture_output=True, text=True, encoding="latin-1")
    txt = r.stdout + r.stderr
    io.open(WS / name / "case.asm", "w", encoding="latin-1").write(txt)
    return txt


def probe_values(txt):
    """{function: first EAX immediate} for the probe_* functions of a WDISASM listing."""
    vals, cur = {}, None
    for ln in txt.splitlines():
        m = re.search(r"\b(probe_\w+)\b", ln)
        if m and not re.search(r"\bmov\b", ln, re.I):
            cur = m.group(1)
        m = re.search(r"\bmov\s+eax,(0x[0-9a-f]+|[0-9a-f]+H|\d+)\s*$", ln, re.I)
        if cur and m and cur not in vals:
            v = m.group(1)
            vals[cur] = int(v[:-1], 16) if v.upper().endswith("H") else int(v, 0)
    return vals


def main():
    # Pass 1: read the real layout values from the compiler itself.
    run_cases({"probe": (PROBE_SRC, [])})
    ptxt = disasm("probe")
    if ptxt is None:
        print(console("probe"))
        raise SystemExit("probe case did not compile")
    vals = probe_values(ptxt)
    if set(vals) != {"probe_off", "probe_size"}:
        print(ptxt)
        raise SystemExit("could not read offsetof/sizeof immediates: %r" % vals)
    off, size = vals["probe_off"], vals["probe_size"]
    print("runtime_char: offsetof(hp_current)=0x%X sizeof=0x%X" % (off, size))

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
        txt = disasm(name)
        print("===== %s: obj=%s =====" % (name, "yes" if txt is not None else "NO"))
        print(out)
        if name == "ok":
            lines = [ln for ln in (txt or "").splitlines() if ln.strip()]
            extra = [ln for ln in lines if not ln.startswith(("Module:", "Group:"))]
            if txt is None or not lines or extra:
                print("  -> FAIL: expected an object with no segments")
                for ln in extra:
                    print("     " + ln)
                fails += 1
            else:
                print("  -> OK: compiles; the object has no segment (no code, no data)")
        else:
            errs = re.findall(r"Error! (E\d+)", out)
            if txt is not None or errs != ["E1020"]:
                print("  -> FAIL: expected exactly one E1020 and no object, got %s" % errs)
                fails += 1
            else:
                print("  -> OK: compile failed with E1020 (negative array size)")
    print("RESULT: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
