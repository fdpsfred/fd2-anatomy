"""Compare the rebuilt AIL library, and an EXE linked with it, with FD2.LE: every function,
every data item, every reference. Nothing is sampled.

    python tools/ail_extract/verify_lib.py [--lib LIB]                 the library (default libs/ailv3/ailv3.lib)
    python tools/ail_extract/verify_lib.py --exe EXE --map MAP         the library inside a linked EXE

Needs the pipeline's workspace/ail_extract/ (steps 0-3 of _index.md): names and extents come from
its Ghidra dumps, the bytes and the LE fixups from FD2.LE, and the self-relative branches from
decoding FD2.LE's functions here (not from the manual verdict files the generator uses).

A block is one body range of a function or one data item. Compared per block:
  - every byte outside references is the original's;
  - the references are the same: same place, same kind (absolute or self-relative), same target.
Every other symbol of the library (a label inside or at the end of a block) must be at its place too.
A target is always reduced to its address in FD2.LE before it is compared.
For an EXE the memory each VMM_lock_range / VMM_lock call covers is listed as well, with what only one
side holds; that list does not change the exit code. Exit code 0: no other difference.
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for d in ("compiler_id", "shared_cache", "asm_align", "fd2_build"):
    sys.path.insert(0, str(REPO / "tools" / d))
import asm_align  # noqa: E402  (Image: an LE file as loaded)
import omf  # noqa: E402
import src_pool  # noqa: E402
import wlink_map  # noqa: E402
import shared_cache  # noqa: E402

WS = REPO / "workspace" / "ail_extract"
ALT = re.compile(r"^L_(.+)_alt_([0-9a-f]+)$")
LIB = REPO / "libs" / "ailv3" / "ailv3.lib"
EXECUTABLE = 0x0004         # LE object table flag


@dataclass(frozen=True)
class Block:
    name: str
    start: int              # address in FD2.LE
    size: int
    code: bool              # a body range of a function
    in_code_object: bool


class Original:
    """FD2.LE and the library's blocks in it."""

    def __init__(self):
        self.image = asm_align.Image(shared_cache.game_dir() / "FD2.LE")
        inv = json.loads((WS / "ail_inventory.json").read_text(encoding="utf-8"))
        self.address = {}           # name of a function or data item -> address
        self.blocks = []
        for f in inv["functions"]:
            self.address[f["name"]] = int(f["entry"], 16)
            for lo, hi in f["body_ranges"]:
                lo, hi = int(lo, 16), int(hi, 16)
                self.blocks.append(Block(f["name"], lo, hi + 1 - lo, True, True))
        for d in inv["data_items"]:
            a = int(d["addr"], 16)
            self.address[d["name"]] = a
            if d["size"]:
                self.blocks.append(Block(d["name"], a, d["size"], False,
                                         bool(self.image.obj_of(a)["flags"] & EXECUTABLE)))
        self.blocks.sort(key=lambda b: b.start)

        self.refs = {b: self._references(b) for b in self.blocks}
        self._names()

    def body(self, b: Block) -> bytes:
        return bytes(self.image.img[b.start:b.start + b.size])

    def _references(self, b: Block) -> dict:
        """{offset in the block: (kind, address of the target)}: the LE fixups ("abs") and the
        rel32 branches that leave the block ("rel")."""
        out = {a - b.start: ("abs", t) for a, t in self.image.fix.items()
               if b.start <= a < b.start + b.size}
        if b.code:
            at = b.start
            for i in asm_align.MD.disasm(self.body(b), b.start):
                if i.address != at:
                    break
                at += i.size
                if asm_align.cs.CS_GRP_BRANCH_RELATIVE not in i.groups:
                    continue
                target = i.operands[0].imm & 0xFFFFFFFF
                if b.start <= target < b.start + b.size:
                    continue
                if i.imm_size != 4:
                    raise SystemExit("%s: short branch at %#x leaves the block" % (b.name, i.address))
                out[i.address + i.imm_offset - b.start] = ("rel", target)
            if at != b.start + b.size:
                raise SystemExit("%s does not decode past %#x" % (b.name, at))
        return out

    def _names(self):
        """Adds what the library takes from outside to self.address: FD2's source (src_pool)
        and the CRT."""
        self.own = set(self.address)    # the library's functions and data items
        self.others = []            # (address, name) of the functions that are not the library's
        for f in json.loads((WS / "audit" / "ghidra_pool_snapshot.json").read_text(encoding="utf-8")):
            if f["name"] not in self.own and not f["name"].startswith("binary_artifact_"):
                self.others.append((int(f["entry"], 16), f["name"]))
            if f["name"] in src_pool.SRC_FUNCTIONS:
                self.address[f["name"]] = int(f["entry"], 16)
        for d in json.loads((WS / "raw" / "src_data_symbols.json").read_text(encoding="utf-8")):
            self.address[d["name"]] = int(d["addr"], 16)
        crt = json.loads((REPO / "rebuild_info" / "crt" / "lookup_9.5a.json").read_text(encoding="utf-8"))
        for a, f in crt["by_address"].items():
            self.address.setdefault(f["name"], int(a, 16))
        for d in json.loads((WS / "raw" / "crt_data_symbols.json").read_text(encoding="utf-8")):
            self.address.setdefault("_" + d["name"][len("data_crt_"):], int(d["addr"], 16))

    def named(self, name: str):
        """The address a symbol of the library stands for, or None: L_<name>_alt_<hex> is that
        many bytes behind <name>."""
        m = ALT.match(name)
        if m:
            return self.address[m.group(1)] + int(m.group(2), 16)
        return self.address.get(name)


class Rebuilt:
    """The library in a rebuilt file. A position is (segment, offset). A subclass gives CODE (the
    code segment), publics ({name: position}), sites ({position} of the fixups), bytes_at() and
    target()."""

    def finish(self, orig: Original):
        self.orig = orig
        self.where = locate(orig, self)

    def step(self, pos, n: int):
        return pos[0], pos[1] + n

    def fixups_in(self, pos, n: int) -> list:
        """The offsets behind pos of the fixups in the n bytes there."""
        return [i for i in range(n) if self.step(pos, i) in self.sites]

    def branch(self, pos):
        """Where the literal rel32 at pos goes."""
        return self.step(pos, 4 + int.from_bytes(self.bytes_at(pos, 4), "little", signed=True))

    def back(self, pos) -> set:
        """The addresses in FD2.LE position pos stands for: inside a block one, on a border the
        start of a block and the end of the one before."""
        if not hasattr(self, "_placed"):
            self._placed = sorted(((p, b) for b, p in self.where.items()), key=lambda e: e[0])
        k = bisect.bisect_right(self._placed, pos, key=lambda e: e[0])
        return {b.start + pos[1] - p[1] for p, b in self._placed[max(k - 2, 0):k]
                if p[0] == pos[0] and pos[1] - p[1] <= b.size}


class Library(Rebuilt):
    """The objects of a library; a segment is known by its name."""
    CODE = "_TEXT"

    def __init__(self, objects: list, orig: Original):
        self.data, self.publics = {}, {}
        for o in objects:
            for k, s in enumerate(o.segs):
                if s is None:
                    continue
                if s.name in self.data:
                    raise SystemExit("two segments named %s" % s.name)
                self.data[s.name] = s.data
                self.publics.update((n, (s.name, off)) for si, off, n in o.publics if si == k)
        self.sites = {(o.segs[f.seg].name, f.off): f for o in objects for f in o.fixups}
        self.finish(orig)

    def bytes_at(self, pos, n: int) -> bytes:
        return bytes(self.data[pos[0]][pos[1]:pos[1] + n])

    def target(self, pos):
        """(kind, addresses in FD2.LE the reference at pos may stand for)."""
        f = self.sites.get(pos)
        if f is None:
            return "rel", self.back(self.branch(pos))
        if f.kind != "ext" or f.width != 4 or f.disp or self.bytes_at(pos, 4) != bytes(4):
            return "fixup %s" % f, set()
        return "rel" if f.self_relative else "abs", {self.orig.named(f.target)}


class Linked(Rebuilt):
    """The library in an EXE; a segment is an LE object number, an offset the link address."""
    CODE = 1

    def __init__(self, exe: Path, map_path: Path, orig: Original):
        self.image = asm_align.Image(exe)
        self.publics, self.names = {}, {}
        for s, _ in wlink_map.symbols(Path(map_path).read_text(encoding="latin-1")):
            if s.seg == 0:
                continue                    # an absolute symbol has no address
            pos = (s.seg, self.image.objs[s.seg - 1]["base_addr"] + s.off)
            self.publics[s.name] = pos
            self.names.setdefault(pos[1], set()).add(s.name)
        self.sites = {(self.image.obj_of(a)["idx"], a) for a in self.image.fix}
        self.finish(orig)

    def bytes_at(self, pos, n: int) -> bytes:
        return bytes(self.image.img[pos[1]:pos[1] + n])

    def target(self, pos):
        """(kind, addresses in FD2.LE the reference at pos may stand for)."""
        if pos in self.sites:
            kind, a = "abs", self.image.fix[pos[1]]
        else:
            kind, a = "rel", self.branch(pos)[1]
        found = {self.orig.named(n) for n in self.names.get(a, ())} - {None}
        for o in self.image.objs:
            found |= self.back((o["idx"], a))
        return kind, found


def locate(orig: Original, lib) -> dict:
    """{block: its position in lib}. A block with a public symbol is at it; another body range
    of a function is where a branch from the function's own range goes."""
    where = {b: lib.publics[b.name] for b in orig.blocks if b.start == orig.address[b.name]}
    for b in orig.blocks:
        if b in where:
            continue
        for home in where:
            hits = [(off, t) for off, (kind, t) in orig.refs[home].items()
                    if kind == "rel" and b.start <= t < b.start + b.size and home.name == b.name]
            if hits:
                off, t = hits[0]
                where[b] = lib.step(lib.branch(lib.step(where[home], off)), b.start - t)
                break
        else:
            raise SystemExit("no branch leads to %s at %#x" % (b.name, b.start))
    return where


def compare(orig: Original, lib) -> list:
    """One message per difference."""
    out = []
    for name, pos in lib.publics.items():
        if (name in orig.own or ALT.match(name)) and orig.named(name) not in lib.back(pos):
            out.append("%s: label at %s, not at %#x" % (name, pos, orig.named(name)))
    for b in orig.blocks:
        pos, refs = lib.where[b], orig.refs[b]
        for off, (kind, t) in sorted(refs.items()):
            k, ts = lib.target(lib.step(pos, off))
            if k != kind or t not in ts:
                out.append("%s+%#x: %s reference to %s, the original has %s to %#x"
                           % (b.name, off, k, ", ".join("%#x" % x if x else "nothing known"
                                                        for x in ts) or "nothing", kind, t))
        for off in lib.fixups_in(pos, b.size):
            if off not in refs:
                out.append("%s+%#x: a fixup the original does not have" % (b.name, off))
        inside = {off + i for off in refs for i in range(4)}
        a, r = orig.body(b), lib.bytes_at(pos, b.size)
        for i in range(b.size):
            if i not in inside and a[i] != r[i]:
                out.append("%s+%#x: byte %02x, the original has %02x" % (b.name, i, r[i], a[i]))
    return out


def layout(orig: Original, lib) -> list:
    """One message per block of the original's code object that is not in the library's code
    segment, not in the original's order, or not at the original's place within 16 bytes, and
    per other block that is in the code segment."""
    out, before = [], None
    for b in orig.blocks:
        seg, off = lib.where[b]
        if (seg == lib.CODE) != b.in_code_object:
            out.append("%s: in segment %s" % (b.name, seg))
        elif b.in_code_object:
            if before is not None and off < before:
                out.append("%s: not in the original's order" % b.name)
            else:
                before = off + b.size
                if (off - b.start) % 16:
                    out.append("%s: alignment %#x, the original has %#x" % (b.name, off % 16, b.start % 16))
    return out


LOCKS = ("VMM_lock_range", "VMM_lock", "VMM_unlock_range", "VMM_unlock")
PUSH_IMM32, PUSH_IMM8 = 0x68, 0x6A


@dataclass(frozen=True)
class LockCall:
    address: int            # of the CALL in FD2.LE
    caller: str
    function: str
    original: tuple         # (first, last) byte locked, addresses in FD2.LE
    rebuilt: tuple          # the same in the rebuilt EXE, link addresses
    held: dict              # {block name: [(first, last byte)]} the original's range holds
    differences: list


def _locked(function: str, code: bytes) -> tuple:
    """(first, last) address a call locks, from the two constant PUSHes that end `code`: the two
    ends of a range, or the start on top of the size, which locks size + 1 bytes
    (src/ail/dllload.c)."""
    args, end = [], len(code)
    for _ in range(2):
        if code[end - 5] == PUSH_IMM32:
            args.append(int.from_bytes(code[end - 4:end], "little"))
            end -= 5
        elif code[end - 2] == PUSH_IMM8:
            args.append(int.from_bytes(code[end - 1:end], "little"))
            end -= 2
        else:
            raise SystemExit("%s: an argument is not a constant PUSH" % function)
    first, second = args
    return (min(args), max(args)) if function.endswith("_range") else (first, first + second)


def lock_calls(orig: Original, exe: Linked) -> list:
    """[LockCall] of every call of the library to VMM_lock_range, VMM_lock and their unlock
    counterparts, with the blocks (and the parts of them) and the entries of other functions held
    on one side only."""
    entries = {orig.address[n]: n for n in LOCKS}
    linked = {orig.named(n): pos[1] for n, pos in exe.publics.items()}      # a function's address there
    # what FD2.LE has no address for by name: the game's own functions and data
    unknown = [(n, pos[1]) for n, pos in exe.publics.items() if orig.named(n) is None]

    def held(bounds, start_of):
        out = {}
        for b in orig.blocks:
            lo, hi = max(bounds[0], start_of(b)), min(bounds[1], start_of(b) + b.size - 1)
            if lo <= hi:
                out.setdefault(b.name, []).append((b.start + lo - start_of(b), b.start + hi - start_of(b)))
        for a, name in orig.others:
            at = start_of(Block(name, a, 1, True, True))
            if at is not None and bounds[0] <= at <= bounds[1]:
                out[name] = [(a, a)]
        return out

    def rebuilt_at(b):
        return exe.where[b][1] if b in exe.where else linked.get(b.start)
    out = []
    for b in orig.blocks:
        for off, (kind, t) in sorted(orig.refs[b].items()):
            if kind != "rel" or t not in entries:
                continue
            f, call = entries[t], off - 1
            first = _locked(f, orig.body(b)[:call])
            second = _locked(f, exe.bytes_at(exe.where[b], call))
            a = held(first, lambda x: x.start)
            r = held(second, rebuilt_at)
            r.update({n: [(at, at)] for n, at in unknown if second[0] <= at <= second[1]})
            diff = ["%s: %s, the original %s" % (n, r.get(n), a.get(n))
                    for n in sorted(a.keys() | r.keys()) if a.get(n) != r.get(n)]
            out.append(LockCall(b.start + call, b.name, f, first, second, a, diff))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--lib", type=Path, default=LIB)
    ap.add_argument("--exe", type=Path)
    ap.add_argument("--map", type=Path)
    a = ap.parse_args()
    if bool(a.exe) != bool(a.map):
        ap.error("--exe and --map go together")
    orig = Original()
    lib = Linked(a.exe, a.map, orig) if a.exe else Library(omf.objects(a.lib), orig)
    kinds = [kind for refs in orig.refs.values() for kind, _ in refs.values()]
    sites = sum(len(lib.fixups_in(lib.where[b], b.size)) for b in orig.blocks)
    content, places = compare(orig, lib), layout(orig, lib)
    for m in content + places:
        print(m)
    print("%d function ranges, %d data items, %d bytes; %d absolute and %d self-relative references "
          "(%d fixups in the rebuilt file)"
          % (sum(b.code for b in orig.blocks), sum(not b.code for b in orig.blocks),
             sum(b.size for b in orig.blocks), kinds.count("abs"), kinds.count("rel"), sites))
    print("bytes and references: %d differences; order, segment and alignment: %d" % (len(content), len(places)))
    if a.exe:
        print("\nlocked ranges (first-last byte): the original, the rebuilt EXE")
        for c in lock_calls(orig, lib):
            print("%05x %-46s %-16s %05x-%05x  %05x-%05x  %s"
                  % (c.address, c.caller, c.function, *c.original, *c.rebuilt,
                     "; ".join(c.differences) or "same contents"))
    return 1 if content or places else 0


if __name__ == "__main__":
    sys.exit(main())
