"""symbols.py -- the symbol table of one side of the function-level emulation differential, in
static (link) addresses: function entries, and data items with an extent, so that a byte can be
named NAME+offset and a name can be resolved to an address.

The original has no link map: its table comes from Ghidra (EmuSymbols.java). A defined data item
names every byte inside it (inner labels lose: the containing data wins); a label outside any
defined data names the bytes up to the next item. A rebuild's table comes from its wlink map
(segment number = LE object number): code-object symbols are functions, the others data items,
each extending to the next symbol of its object but never past the length the original's defined
data of the same name has (the map also lists file-level statics, marked `s`; MAP_SYM leaves them
out, and constants the compiler generated are in no map, so the gap after a symbol may hold a table
this table does not name).
"""
from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Item:
    start: int
    name: str
    length: int


class Symbols:
    def __init__(self, functions: dict, items: list):
        """functions: name -> entry; items: data Items of the data objects, non-overlapping."""
        self.functions = dict(functions)
        self.items = sorted(items, key=lambda i: i.start)
        self.by_name = {}
        for i in self.items:
            self.by_name.setdefault(i.name, i)
        self._starts = [i.start for i in self.items]
        self._fn = sorted((a, n) for n, a in self.functions.items())
        self._fn_starts = [a for a, _ in self._fn]

    def addr(self, name: str) -> int:
        """Static address of a function or data name."""
        if name in self.functions:
            return self.functions[name]
        if name in self.by_name:
            return self.by_name[name].start
        raise KeyError("symbol not found: %s" % name)

    def name(self, a: int):
        """(name, offset) of the data item holding static address a, or None."""
        k = bisect.bisect_right(self._starts, a) - 1
        if k < 0:
            return None
        it = self.items[k]
        return (it.name, a - it.start) if a < it.start + it.length else None

    def function(self, a: int):
        """(name, offset) of the function whose entry is the nearest at or below a, or None."""
        k = bisect.bisect_right(self._fn_starts, a) - 1
        return None if k < 0 else (self._fn[k][1], a - self._fn[k][0])


def _close_extents(entries: list, ends: dict) -> list:
    """entries: (start, name, length or None), sorted; a None length runs to the next start, and
    to the end of the object (ends: object end per start) for the last one."""
    out = []
    for k, (s, n, ln) in enumerate(entries):
        nxt = entries[k + 1][0] if k + 1 < len(entries) else ends[s]
        out.append(Item(s, n, min(ln, nxt - s) if ln is not None else nxt - s))
    return out


def from_ghidra(dump: str, objects) -> Symbols:
    """EmuSymbols.java output -> Symbols. objects: the LE objects (snapshot.LEObject) of the EXE;
    object 1 is the code object."""
    data_objs = [o for o in objects if o.number != 1]
    fns, data, labels = {}, [], []
    for line in dump.splitlines():
        f = line.split("\t")
        if f[0] == "F":
            fns.setdefault(f[1], int(f[2], 16))
        elif f[0] == "D":
            data.append((int(f[2], 16), f[1], int(f[3], 16)))
        elif f[0] == "L":
            labels.append((int(f[2], 16), f[1]))
        elif line:
            raise ValueError("bad symbol dump line: %r" % line)

    def obj_end(a):
        for o in data_objs:
            if o.base <= a < o.base + o.size:
                return o.base + o.size
        return None
    data = sorted(d for d in data if obj_end(d[0]) is not None)
    starts = [d[0] for d in data]

    def inside_data(a):
        k = bisect.bisect_right(starts, a) - 1
        return k >= 0 and a < data[k][0] + data[k][2]
    entries = [(s, n, ln) for s, n, ln in data]
    taken = set(starts)
    for a, n in sorted(labels):
        if obj_end(a) is not None and not inside_data(a) and a not in taken:
            entries.append((a, n, None))
            taken.add(a)
    entries.sort()
    return Symbols(fns, _close_extents(entries, {s: obj_end(s) for s, _, _ in entries}))


MAP_SYM = re.compile(r"^([0-9a-f]{4}):([0-9a-f]{8})[+* ]\s*(\S+)\s*$", re.M | re.I)


def from_map(map_text: str, objects, original: Symbols) -> Symbols:
    """A wlink map -> Symbols. A data symbol extends to the next map symbol of its object, and no
    further than the original's data item of the same name when it has one."""
    by_obj = {o.number: o for o in objects}
    fns, entries = {}, []
    for m in MAP_SYM.finditer(map_text):
        seg, off, name = int(m.group(1), 16), int(m.group(2), 16), m.group(3)
        o = by_obj.get(seg)
        if o is None or off >= o.size:
            continue                    # absolute symbols (_fltused_, __DOSseg__)
        if seg == 1:
            fns.setdefault(name, o.base + off)
        else:
            orig = original.by_name.get(name)
            entries.append((o.base + off, name, orig.length if orig else None))
    # two names at one address: the one the original also has, else the first in map order
    entries.sort(key=lambda e: (e[0], e[1] not in original.by_name))
    dedup = []
    for e in entries:
        if dedup and dedup[-1][0] == e[0]:
            continue
        dedup.append(e)
    ends = {}
    for s, _, _ in dedup:
        o = next(o for o in objects if o.base <= s < o.base + o.size)
        ends[s] = o.base + o.size
    return Symbols(fns, _close_extents(dedup, ends))


def load_map(path: Path, objects, original: Symbols) -> Symbols:
    return from_map(path.read_text(encoding="latin-1"), objects, original)
