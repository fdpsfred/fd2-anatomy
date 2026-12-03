"""Traces a C++ source could leave in the original, as countable facts. The script lists; whether
a fact means C++ is the judge's reading.

runtime    Functions of the Ghidra snapshot and entries of the CRT lookup whose name is a C++
           run-time or mangled name (wcpp, W?..., operator new/delete, pure virtual ...).
init       The initialiser / finaliser tables the start-up code walks: every entry's priority
           and the function it points to (a C++ static constructor would be an entry pointing
           into game code).
tables     Runs of two or more consecutive code pointers in the data objects (LE fixups whose
           source is data and whose target is code), with the label at the run's start, and the
           instructions of game functions that store the address of such a run through a
           register (the shape of a constructor storing a virtual table pointer).
repeats    Normalised instruction sequences of a given length that occur in several game
           functions (what an inline function, a macro or pasted code all produce).

CLI:  python traces.py runtime | init | tables | repeats [--length 16] [--min 3]
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import defaultdict

from capstone import x86

import cid

CPP_NAME = re.compile(r"(?i)wcpp|^W\?|__vf|__vt|pure_?virt|^__pure|__[dc]tor|operator|^__(nw|dl|na|da)$|^(new|delete)$")


def cmd_runtime(a) -> int:
    orig = cid.Original()
    hits = sorted(n for n in orig.funcs if CPP_NAME.search(n))
    print("functions in the snapshot: %d; with a C++ run-time or mangled name: %d %s"
          % (len(orig.funcs), len(hits), hits))
    look = json.loads((cid.REPO / "rebuild_info" / "crt" / "lookup_9.5a.json").read_text(encoding="utf-8"))
    names = set()

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("name", "symbol", "module", "source_obj", "lib") and isinstance(v, str):
                    names.add(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(look)
    hits = sorted(n for n in names if CPP_NAME.search(n) or "plib" in n.lower())
    print("names, modules and libraries in the CRT lookup: %d; C++ ones: %d %s" % (len(names), len(hits), hits))
    return 0


def labels():
    return cid.labels()


def func_at(orig):
    return {a: n for n, (a, _) in orig.funcs.items()}


def cmd_init(a) -> int:
    orig = cid.Original()
    lab = {n: ad for ad, n in labels().items()}
    fa = func_at(orig)
    for table in a.tables:
        if table not in lab:
            raise SystemExit("no label %s in the snapshot" % table)
    ends = sorted(lab.values())
    for table in a.tables:
        start = lab[table]
        end = next(x for x in ends if x > start)
        print("%s at %08x, %d bytes:" % (table, start, end - start))
        k = start
        while k + 6 <= end:                 # near record: type byte, priority byte, 4-byte pointer
            kind, prio = orig.img.img[k], orig.img.img[k + 1]
            ptr = struct.unpack_from("<I", orig.img.img, k + 2)[0]
            name = fa.get(ptr, "?")
            game = cid.AA.is_game_function(name)
            print("   %08x  type %d priority %3d -> %08x %s%s" % (k, kind, prio, ptr, name, "  GAME FUNCTION" if game else ""))
            k += 6
    return 0


def code_range(orig):
    o = orig.img.obj_of(orig.chk)
    return o["base_addr"], o["base_addr"] + o["virt_size"]


def cmd_tables(a) -> int:
    orig = cid.Original()
    lo, hi = code_range(orig)
    lab = labels()
    fa = func_at(orig)
    ptrs = sorted(s for s, t in orig.img.fix.items() if not lo <= s < hi and lo <= t < hi)
    runs = []
    for s in ptrs:
        if runs and s == runs[-1][-1] + 4:
            runs[-1].append(s)
        else:
            runs.append([s])
    runs = [r for r in runs if len(r) >= 2]
    starts = {}
    print("code pointers stored in data: %d; runs of two or more consecutive ones: %d" % (len(ptrs), len(runs)))
    for r in runs:
        near = max((x for x in lab if x <= r[0]), default=None)
        targets = [fa.get(orig.img.fix[s], "%08x" % orig.img.fix[s]) for s in r]
        game = sum(cid.AA.is_game_function(t) for t in targets)
        for s in r:
            starts[s] = r[0]
        print("   %08x  %3d pointers (%d to game functions)  label %s%s  first: %s"
              % (r[0], len(r), game, lab.get(near, "?"), "" if near == r[0] else "+%#x" % (r[0] - near), targets[0]))
    stores = []
    for n in orig.game_functions():
        c = orig.code(n)
        fixset = {c.base + f: orig.img.fix[c.base + f] for f in c.fix}
        for i in c.insns():
            if i.mnemonic != "mov" or len(i.operands) != 2:
                continue
            d, s = i.operands
            if d.type == x86.X86_OP_MEM and d.mem.base != 0 and d.mem.base not in (x86.X86_REG_ESP,) \
                    and s.type == x86.X86_OP_IMM and d.size == 4:
                tgt = [t for f, t in fixset.items() if i.address <= f < i.address + i.size]
                if tgt and tgt[-1] in starts:
                    stores.append((n, i.address, "%s %s" % (i.mnemonic, i.op_str)))
    print("instructions of game functions that store the address of such a run through a register: %d" % len(stores))
    for s in stores:
        print("   %s %08x %s" % s)
    return 0


def cmd_repeats(a) -> int:
    orig = cid.Original()
    seen = defaultdict(set)
    for n in orig.game_functions():
        c = orig.code(n)
        if c.probe() is None:
            continue
        nm = c.norm()
        for k in range(len(nm) - a.length + 1):
            w = nm[k:k + a.length]
            if any(x in ("ret", "call") or x.startswith(("push", "pop")) for x in w):
                continue                    # prologues, epilogues and argument pushes repeat everywhere
            seen[tuple(w)].add(n)
    hits = sorted(((len(v), k, v) for k, v in seen.items() if len(v) >= a.min), key=lambda t: (-t[0], t[1]))
    print("windows of %d instructions without call, ret, push or pop that occur in at least %d functions: %d"
          % (a.length, a.min, len(hits)))
    for n, k, v in hits[:a.top]:
        print("   %d functions (%s ...): %s" % (n, ", ".join(sorted(v)[:3]), " ; ".join(k[:6]) + " ..."))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["runtime", "init", "tables", "repeats"])
    ap.add_argument("--tables", nargs="*", default=["data_crt_xi_init_table", "data_crt_yi_fini_table"])
    ap.add_argument("--length", type=int, default=16)
    ap.add_argument("--min", type=int, default=3)
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    return {"runtime": cmd_runtime, "init": cmd_init, "tables": cmd_tables, "repeats": cmd_repeats}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
