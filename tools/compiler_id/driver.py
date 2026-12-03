"""Which compiler does the compile-and-link driver WCL386 run for a source file, by extension?

The same C-style source is written as PROBE.C, PROBE.CPP, PROBE.CC and PROBE.CXX and each is
compiled with `wcl386 -c` (compile only) inside DOSBox-X. For each: the compiler banner in the
driver's output and whether the object's public names are C names or C++ mangled names
(W?name$...). Also the libraries each object asks the linker for.

CLI:  python driver.py [--versions 0ABC]
"""
from __future__ import annotations

import argparse
import shutil
import sys

import cid
import compile as cc
import omf

SOURCE = """extern void g(int);
extern int n;
void probe_loop(void) { int i; for (i = 0; i < n; i++) { if (i == 3) continue; g(i); } }
"""
EXTS = ["C", "CPP", "CC", "CXX"]


def probe(version: str):
    """[(extension, banner line or None, 'C'|'C++'|None, public names, libraries, error lines)]"""
    work = cid.WORK / "driver" / version
    src = work / "src"
    out = work / "out"
    for d in (src, out):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    lines = []
    for e in EXTS:
        (src / ("PROBE." + e)).write_text(SOURCE, encoding="ascii", newline="\r\n")
        # one object name per extension so the objects do not overwrite each other
        lines.append(r"D:\BINB\WCL386.EXE -c -fo=E:\P%s.OBJ PROBE.%s > E:\P%s.TXT" % (e, e, e))
    if not cc.batch(lines, version, src, out, cf=""):
        raise SystemExit("the batch did not finish")
    rows = []
    for e in EXTS:
        log = out / ("P%s.TXT" % e)
        text = log.read_text(encoding="latin-1", errors="replace") if log.exists() else ""
        banner = next((ln.strip() for ln in text.splitlines() if "Compiler" in ln), None)
        obj = out / ("P%s.OBJ" % e)
        if not obj.exists():
            rows.append((e, banner, None, [], [], cc.errors(text)[:2] or text.strip().splitlines()[-2:]))
            continue
        o = omf.parse(obj)
        names = [n for _, _, n in o.publics]
        lang = "C++" if any(n.startswith("W?") for n in names) else "C"
        rows.append((e, banner, lang, names, o.libs, []))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--versions", default=cc.BUILD_VERSION)
    a = ap.parse_args()
    for v in a.versions:
        print("== %s" % cc.VERSIONS[v])
        for e, banner, lang, names, libs, err in probe(v):
            print("  PROBE.%-4s banner: %s\n             public names: %s -> %s; default libraries: %s%s"
                  % (e, banner, names, lang, libs, ("\n             " + "; ".join(err)) if err else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
