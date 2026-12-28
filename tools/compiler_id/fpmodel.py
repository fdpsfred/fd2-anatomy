"""Which floating-point option (-fpi or -fpi87) the original's game code was compiled with: what
brings the 387 emulator into an executable, and which object did it in the original.

    options    micro/fpcode.c (floating-point arithmetic), micro/fpdata.c (a floating-point
               variable only) and micro/fpnone.c (neither) compiled with both compilers under each floating-point option: whether the object names
               __init_387_emulator, and the default libraries it asks for.
    order      the library modules in the order wlink pulls them in, each with the symbol and the
               object that asked for it, up to the first modules only library modules ask for.
               Computed from the objects and libraries of the production build
               (tools/fd2_build/build_fd2.py) and checked against its wlink map; next to it the
               original's order at the same place, from the addresses of its CRT functions
               (rebuild_info/crt/lookup_9.5a.json).

Conclusions: rebuild_info/original_compiler.md.

CLI:  python fpmodel.py options      (DOSBox-X)
      python fpmodel.py order
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import cid
import compile as cc
import micro
import omf
from cid import build_fd2  # puts tools/fd2_build on sys.path
import crt_modules

BUILD = build_fd2.EXE_DIR
EMULATOR = "__init_387_emulator"
OPTIONS = ["", "-fpi", "-fpi87", "-fpc"]
SOURCES = ["fpcode", "fpdata", "fpnone"]    # arithmetic, a variable only, no floating point
_FILE = re.compile(r"^file E:\\out\\obj\\(\S+)\.obj$", re.M | re.I)
_LIBRARY = re.compile(r"^library (\S+)$", re.M)
_REFERENCE = re.compile(r"^reference (\S+)$", re.M)


@dataclass
class Pulled:
    module: str         # library module
    symbol: str         # the undefined symbol it was pulled in for
    by: str             # the object or library module that names that symbol first


def module_name(text: str) -> str:
    """The name wlink's map prints for a library module, without path and extension."""
    return re.split(r"[\\/]", text)[-1].lower().rsplit(".", 1)[0]


def _link_file(build) -> str:
    path = Path(build) / "fd2.lnk"
    if not path.is_file() or not (Path(build) / "out" / "fd2.map").is_file():
        raise SystemExit("no build in %s: run tools/fd2_build/build_fd2.py" % build)
    return path.read_text(encoding="latin-1")


def library_order(build) -> list:
    """[Pulled] in the order wlink pulls the library modules in: the undefined symbols are
    resolved in the order they are named: the `reference` directives of the directive file, then
    the objects, and those of a pulled module come last."""
    text = _link_file(build)
    drives = {"D:": build_fd2.WATCOM, "F:": build_fd2.LIBS}
    where = []
    for lib in _LIBRARY.findall(text):
        names = {}
        for m in omf.library(drives[lib[:2].upper()] / lib[3:].replace("\\", "/")):
            for s in m.publics:
                names.setdefault(s, (module_name(m.name), m))
        where.append(names)
    objs = [(o.lower(), omf.parse(Path(build) / "out" / "obj" / (o + ".obj"))) for o in _FILE.findall(text)]
    defined = {s for _, o in objs for _, _, s in o.publics}
    waiting = deque((s, "fd2.lnk") for s in _REFERENCE.findall(text))
    waiting.extend((s, name) for name, o in objs for s in o.externs[1:])
    out = []
    while waiting:
        s, by = waiting.popleft()
        found = next((names[s] for names in where if s in names), None)
        if s in defined or found is None:
            continue
        name, m = found
        defined.update(m.publics)
        out.append(Pulled(name, s, by))
        waiting.extend((e, name) for e in m.externs)
    return out


def map_modules(build) -> list:
    """The library modules of a build's wlink map, in its order."""
    text = (Path(build) / "out" / "fd2.map").read_text(encoding="latin-1")
    return [module_name(m) for _, m in crt_modules.modules(text)]


def original_modules() -> list:
    """The library modules of the original's CRT functions, in address order. An object that is
    in several libraries has the same module name in each."""
    by_address = json.loads(crt_modules.LOOKUP.read_text(encoding="utf-8"))["by_address"]
    out = []
    for _, e in sorted(by_address.items()):
        m = module_name(e["source_libs"][0]["module"])
        if m not in out:
            out.append(m)
    return out


@dataclass
class Compiled:
    emulator: bool      # the object names __init_387_emulator
    libs: list          # default libraries it asks for
    code: list          # normalized instructions of its function


def options() -> dict:
    """{(compiler, micro file, option): Compiled}. The other flags are those of the game's
    files, without their floating-point model."""
    out = cid.WORK / "micro" / "fpmodel"
    cf = " ".join(f for f in micro.base_flags().split() if not f.startswith("-fpi"))
    jobs = {("%s%d" % (c[1], k), src): (c, src, opt) for c in build_fd2.COMPILERS
            for k, opt in enumerate(OPTIONS) for src in SOURCES}
    if not cc.run([(t, c, src + ".c", src, opt.split()) for (t, _), (c, src, opt) in jobs.items()],
                  cc.BUILD_VERSION, micro.MICRO, out, cf=cf):
        raise SystemExit("the batch did not finish")
    got = {}
    for (t, _), (c, src, opt) in jobs.items():
        obj, text = cc.result(out, t, src)
        if obj is None:
            raise SystemExit("%s %s.c %s did not compile: %s" % (c, src, opt, cc.errors(text)[:2]))
        o = omf.parse(obj)
        code, = cid.object_functions(obj).values()
        got[c, src, opt] = Compiled(EMULATOR in o.externs, o.libs, code.norm())
    return got


def cmd_options() -> int:
    for (c, src, opt), r in options().items():
        print("%s  %s.c  %-10s %s  libraries %s"
              % (c, src, opt or "(no option)", "names " + EMULATOR if r.emulator else "does not     ", " ".join(r.libs)))
    return 0


def cmd_order() -> int:
    ours = library_order(BUILD)
    if [m.module for m in ours] != map_modules(BUILD):
        raise SystemExit("the computed order is not the order of the build's map")
    print("%d library modules, in the order of the build's map" % len(ours))
    objects = {o.lower() for o in _FILE.findall(_link_file(BUILD))}
    for m in ours:
        if m.by not in objects:                         # from here on only library modules ask
            break
        print("  %-12s %-24s asked for by %s" % (m.module, m.symbol, m.by))
    original = original_modules()
    at = original.index("386inite")
    print("the original: %s" % " ".join(original[:at + 12]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["options", "order"])
    return cmd_options() if ap.parse_args().what == "options" else cmd_order()


if __name__ == "__main__":
    sys.exit(main())
