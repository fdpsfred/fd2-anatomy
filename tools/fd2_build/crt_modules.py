#!/usr/bin/env python3
"""The Watcom library modules of the original's CRT functions that a build does not link.

The original's modules come from rebuild_info/crt/lookup_9.5a.json, which matches each CRT
function of FD2.LE to the library object it was linked from; the build's come from the Module
lines of its wlink map. A module that holds only data has no function in the lookup and is not
seen here. The production build should miss none; which modules only the compiler's own
references bring in: rebuild_info/crt/symbol_inventory.md.

    python tools/fd2_build/crt_modules.py [MAP]      # default: the production build's map
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import wlink_map

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOOKUP = ROOT / "rebuild_info" / "crt" / "lookup_9.5a.json"
BUILD_MAP = ROOT / "workspace" / "fd2_build" / "exe" / "out" / "fd2.map"
_LIBRARY = re.compile(r"([^\\/]+)\.LIB\((.+)\)$", re.I)


def modules(map_text: str) -> list:
    """[(library, module)] in the order of the map, upper and lower case as in the lookup."""
    lines = filter(None, map(wlink_map.MODULE.match, map_text.splitlines()))
    found = filter(None, (_LIBRARY.search(m.group(1)) for m in lines))
    return [(m.group(1).upper(), m.group(2).lower()) for m in found]


def linked(map_text: str) -> set:
    return set(modules(map_text))


def unlinked(by_address: dict, map_text: str) -> dict:
    """{module: [(address, function)]} for the functions whose object is in none of the modules
    the map lists. The same object is in several libraries (register and stack versions)."""
    have, out = linked(map_text), {}
    for addr, e in sorted(by_address.items()):
        where = {(s["lib"].upper(), s["module"].lower()) for s in e["source_libs"]}
        if not where & have:
            for mod in sorted({m for _, m in where}):
                out.setdefault(mod, []).append((addr, e["name"]))
    return out


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    map_text = Path(args[0] if args else BUILD_MAP).read_text(encoding="latin-1")
    lookup = json.loads(LOOKUP.read_text(encoding="utf-8"))["by_address"]
    for mod, functions in sorted(unlinked(lookup, map_text).items()):
        print("%-10s %s" % (mod, ", ".join("0x%s %s" % (a.lstrip("0"), n) for a, n in functions)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
