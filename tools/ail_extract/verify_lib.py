"""Compare the rebuilt AIL library, and an EXE linked with it, with FD2.LE: every function,
every data item, every reference. Nothing is sampled.

    python tools/ail_extract/verify_lib.py [--lib LIB]                 the library (default libs/ailv3/ailv3.lib)
    python tools/ail_extract/verify_lib.py --exe EXE --map MAP         the library inside a linked EXE

Needs the pipeline's workspace/ail_extract/ (steps 0 and 1 of _index.md): names and extents come from
its Ghidra dumps, the bytes and the LE fixups from FD2.LE, and the self-relative branches from
decoding FD2.LE's functions here (not from the manual verdict files the generator uses).

A block is one body range of a function or one data item. Compared per block:
  - every byte outside references is the original's;
  - the references are the same: same place, same kind (absolute or self-relative), same target.
Every other symbol of the library (a label inside or at the end of a block) must be at its place too.
A target is always reduced to its address in FD2.LE before it is compared.
For an EXE the memory each VMM_lock_range / VMM_lock / VMM_unlock_range / VMM_unlock call of the
library covers is compared as well, and listed: the two ends, the length, and from the first byte to the
last the functions, the data items and the padding. Every other reference to these functions must come from
DLLLOAD.C or the game; those are listed. Exit code 0: no difference of any kind.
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
        self._foreign()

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
        for f in json.loads((WS / "audit" / "ghidra_pool_snapshot.json").read_text(encoding="utf-8")):
            if f["name"] in src_pool.SRC_FUNCTIONS:
                self.address[f["name"]] = int(f["entry"], 16)
        for d in json.loads((WS / "raw" / "src_data_symbols.json").read_text(encoding="utf-8")):
            self.address[d["name"]] = int(d["addr"], 16)
        crt = json.loads((REPO / "rebuild_info" / "crt" / "lookup_9.5a.json").read_text(encoding="utf-8"))
        for a, f in crt["by_address"].items():
            self.address.setdefault(f["name"], int(a, 16))
        for d in json.loads((WS / "raw" / "crt_data_symbols.json").read_text(encoding="utf-8")):
            self.address.setdefault("_" + d["name"][len("data_crt_"):], int(d["addr"], 16))

    def _foreign(self):
        """self.foreign: [(address, size, name)] of every function range and data item of FD2.LE that is
        not the library's. The items named data_align_ are padding, not data."""
        self.foreign = [(int(lo, 16), int(hi, 16) + 1 - int(lo, 16), f["name"])
                        for f in json.loads((WS / "audit" / "ghidra_pool_snapshot.json").read_text(encoding="utf-8"))
                        if f["name"] not in self.own and not f["name"].startswith("binary_artifact_")
                        for lo, hi in f["body_ranges"]]
        for line in (REPO / "ghidra_snapshot" / "data.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or not line.strip():
                continue
            address, size, _, name = line.split(" | ")[:4]
            if "::" in address:             # Ghidra's own blocks for the file's headers, not memory
                continue
            name = name.split("::")[-1]
            if name not in self.own and not name.startswith("data_align_"):
                self.foreign.append((int(address, 16), int(size, 16), name))

    def named(self, name: str):
        """The address a symbol of the library stands for, or None: L_<name>_alt_<hex> is that
        many bytes behind <name>."""
        m = ALT.match(name)
        if m:
            return self.address[m.group(1)] + int(m.group(2), 16)
        return self.address.get(name)


class Rebuilt:
    """The library in a rebuilt file. A position is (segment, offset). A subclass gives is_code()
    (whether a segment holds code), publics ({name: position}), sites ({position} of the fixups),
    bytes_at() and target()."""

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
    """The objects of a library; a segment is (the object's index, its name)."""

    def __init__(self, objects: list, orig: Original):
        self.data, self.publics = {}, {}
        for i, o in enumerate(objects):
            for k, s in enumerate(o.segs):
                if s is None:
                    continue
                self.data[i, s.name] = s.data
                self.publics.update((n, ((i, s.name), off)) for si, off, n in o.publics if si == k)
        self.sites = {((i, o.segs[f.seg].name), f.off): f for i, o in enumerate(objects) for f in o.fixups}
        self.finish(orig)

    @staticmethod
    def is_code(segment) -> bool:
        return segment[1] == "_TEXT"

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

    @staticmethod
    def is_code(segment) -> bool:
        return segment == 1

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
    """One message per block that is not where it is in the original: a block of the code object that is
    not in a code segment, not behind the block before it, or not at the same place within 16 bytes; a
    data item that is in a code segment; and a block whose distance to the one before it, or the
    padding in between, is another (only where nothing foreign lies between the two in the original,
    and the rebuilt file has both in one segment)."""
    out, before = [], None
    foreign = sorted(a for a, _, _ in orig.foreign)
    for b in orig.blocks:
        seg, off = lib.where[b]
        if lib.is_code(seg) != b.in_code_object:
            out.append("%s: in segment %s" % (b.name, seg))
            continue
        if before is not None and lib.where[before][0] == seg and before.in_code_object == b.in_code_object:
            end = before.start + before.size
            gap = off - lib.where[before][1] - before.size
            alone = bisect.bisect_left(foreign, end) == bisect.bisect_left(foreign, b.start)
            if gap < 0 and b.in_code_object:
                out.append("%s: not in the original's order" % b.name)
                continue
            if alone and gap != b.start - end:
                out.append("%s: %d bytes behind %s, the original %d" % (b.name, gap, before.name, b.start - end))
            elif alone and lib.bytes_at((seg, off - gap), gap) != bytes(orig.image.img[end:b.start]):
                out.append("%s: other padding in front of it" % b.name)
        before = b
        if b.in_code_object and (off - b.start) % 16:
            out.append("%s: alignment %#x, the original has %#x" % (b.name, off % 16, b.start % 16))
    return out


LOCKS = ("VMM_lock_range", "VMM_lock", "VMM_unlock_range", "VMM_unlock")
PUSH_IMM32, PUSH_IMM8 = 0x68, 0x6A
CALL_REL32, JMP_REL32 = 0xE8, 0xE9


@dataclass(frozen=True)
class Piece:
    """Consecutive bytes of a locked range."""
    at: int                 # from the start of the range
    size: int
    name: str               # the function or data item they belong to; None: padding between two
    offset: int             # of the first of them in it
    fill: str               # the bytes of padding, in hex

    def __str__(self):
        return "%s+%#x (%d)" % (self.name, self.offset, self.size) if self.name else \
            "padding %s" % self.fill


@dataclass(frozen=True)
class LockCall:
    address: int            # of the CALL in FD2.LE
    caller: str
    function: str
    original: tuple         # (first, last) byte locked, addresses in FD2.LE
    rebuilt: tuple          # the same in the rebuilt EXE, link addresses
    pieces: list            # [Piece] of the original's range, from its first byte to its last
    differences: list       # one message per thing that is not the same in the rebuilt range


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


def _pieces(bounds, owner, byte) -> list:
    """[Piece] of the bytes from bounds[0] to bounds[1]: owner(address) is (name, offset) or None."""
    out = []
    for a in range(bounds[0], bounds[1] + 1):
        name, offset = owner(a) or (None, 0)
        p = out[-1] if out else None
        if p and p.name == name and (name is None or p.offset + p.size == offset):
            out[-1] = Piece(p.at, p.size + 1, name, p.offset, p.fill if name else p.fill + "%02x" % byte(a))
        else:
            out.append(Piece(a - bounds[0], 1, name, offset, "" if name else "%02x" % byte(a)))
    return out


def _within(items: list):
    """address -> (name, offset) of the item it lies in, or None; items: [(start, size, name)]."""
    items = sorted(items)
    starts = [i[0] for i in items]

    def owner(a):
        k = bisect.bisect_right(starts, a) - 1
        if k >= 0 and a < items[k][0] + items[k][1]:
            return items[k][2], a - items[k][0]
        return None
    return owner


def _same_content(orig: Original, exe: Linked, a: int, r: int, n: int, seen: tuple = ()) -> bool:
    """Whether the n bytes at link address r of the EXE are those at a in FD2.LE: the same values, and
    pointers in the same places to the same content (as far as the item pointed to goes)."""
    if (a, r) in seen:
        return True
    inside = set()
    for i in range(n):
        t, u = orig.image.fix.get(a + i), exe.image.fix.get(r + i)
        if (t is None) != (u is None):
            return False
        if t is not None:
            inside.update(range(i, i + 4))
            item = next((x for x in orig.foreign if x[0] <= t < x[0] + x[1]), None)
            if item is None or not _same_content(orig, exe, t, u, item[0] + item[1] - t, seen + ((a, r),)):
                return False
    return all(orig.image.img[a + i] == exe.image.img[r + i] for i in range(n) if i not in inside)


def lock_calls(orig: Original, exe: Linked) -> list:
    """[LockCall] of every call of the library to VMM_lock_range, VMM_lock and their unlock
    counterparts. The two ranges are compared byte for byte by what the byte belongs to: the same
    function or data item at the same place in it, or padding of the same value. What is not the
    library's (the C library's, the game's) is the same item when its whole content is."""
    entries = {orig.address[n]: n for n in LOCKS}
    original_owner = _within([(b.start, b.size, b.name) for b in orig.blocks] + orig.foreign)
    foreign = {name: (a, size) for a, size, name in orig.foreign}
    ours = {}               # per LE object: address in the EXE -> (block's name, offset)
    for o in exe.image.objs:
        ours[o["idx"]] = _within([(pos[1], b.size, b.name) for b, pos in exe.where.items() if pos[0] == o["idx"]])
    # where something begins that is not the library's: a symbol of the map, a place a pointer goes to
    known = sorted({pos[1]: n for n, pos in exe.publics.items()}.items())
    pointed = set(exe.image.fix.values())

    def rebuilt_owner(bounds, shift):
        """owner() for the rebuilt range: `shift` leads from it to the original's."""
        inside = ours[exe.image.obj_of(bounds[0])["idx"]]
        same = {}           # (name, start in the EXE) -> whether that is the original's item

        def owner(a):
            mine = inside(a)
            if mine:
                return mine
            theirs = original_owner(a + shift)
            if theirs and theirs[0] in foreign:
                key = theirs[0], a - theirs[1]
                if key not in same:
                    same[key] = _same_content(orig, exe, foreign[key[0]][0], key[1], foreign[key[0]][1])
                if same[key]:
                    return theirs
            # behind the last block of the library: padding up to where something else begins
            start = a
            while start > bounds[0] and not inside(start - 1):
                start -= 1
            for at in range(a, start - 1, -1):
                label = [n for x, n in known if x == at and orig.named(n) != at + shift]
                if label or (at in pointed and not exe.back((exe.image.obj_of(at)["idx"], at))):
                    return (label or ["something at %#x" % at])[0], a - at
            return None
        return owner

    out = []
    for b in orig.blocks:
        for off, (kind, t) in sorted(orig.refs[b].items()):
            if kind != "rel" or t not in entries:
                continue
            f, call = entries[t], off - 1
            original = _locked(f, orig.body(b)[:call])
            rebuilt = _locked(f, exe.bytes_at(exe.where[b], call))
            wanted = _pieces(original, original_owner, orig.image.img.__getitem__)
            found = _pieces(rebuilt, rebuilt_owner(rebuilt, original[0] - rebuilt[0]), exe.image.img.__getitem__)
            sizes = rebuilt[1] - rebuilt[0] + 1, original[1] - original[0] + 1
            diff = [] if sizes[0] == sizes[1] else ["%d bytes, the original %d" % sizes]
            diff += ["not in the original's range at that place: +%#x %s" % (p.at, p) for p in found if p not in wanted]
            diff += ["only in the original's range at that place: +%#x %s" % (p.at, p) for p in wanted if p not in found]
            out.append(LockCall(b.start + call, b.name, f, original, rebuilt, wanted, diff))
    return out


def _branches_to(image, targets) -> dict:
    """{address: target} of every rel32 branch or absolute reference in the code object of an LE image
    that goes to one of `targets`: a scan at every byte, which needs no list of functions."""
    found = {}
    for o in image.objs:
        if not o["flags"] & EXECUTABLE:
            continue
        lo, hi = o["base_addr"], o["base_addr"] + o["virt_size"]
        for a in range(lo, hi - 4):
            if image.img[a] in (CALL_REL32, JMP_REL32) or (image.img[a] & 0xF0 == 0x80 and image.img[a - 1] == 0x0F):
                t = (a + 5 + int.from_bytes(image.img[a + 1:a + 5], "little")) & 0xFFFFFFFF
                if t in targets:
                    found[a] = t
    found.update((a, t) for a, t in image.fix.items() if t in targets)
    return found


def other_lock_calls(orig: Original, exe: Linked, compared: list) -> tuple:
    """([(address in FD2.LE, caller, function)] of the calls outside the library, [problem]). Every
    reference of FD2.LE to a lock function is one of `compared` or belongs to DLLLOAD.C or the
    game, whose ranges are computed at run time; and the EXE has as many to each
    of the four functions as FD2.LE."""
    entries = {orig.address[n]: n for n in LOCKS}
    there = _branches_to(orig.image, entries)
    caller = _within(orig.foreign)
    outside, problems = [], []
    for a in sorted(set(there) - {c.address for c in compared}):
        name = (caller(a) or ("no function",))[0]
        if name in src_pool.SRC_FUNCTIONS or name.startswith("fd2_"):
            outside.append((a, name, entries[there[a]]))
        else:
            problems.append("%#x in %s: a reference to %s that is not compared" % (a, name, entries[there[a]]))
    rebuilt = list(_branches_to(exe.image, {exe.publics[n][1] for n in LOCKS}).values())
    for n in LOCKS:
        count = rebuilt.count(exe.publics[n][1]), list(there.values()).count(orig.address[n])
        if count[0] != count[1]:
            problems.append("%s: %d references, the original has %d" % (n, *count))
    return outside, problems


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
    print("bytes and references: %d differences; order, segment, alignment and padding: %d" % (len(content), len(places)))
    locked = 0
    if a.exe:
        shown = {}
        calls = lock_calls(orig, lib)
        outside, problems = other_lock_calls(orig, lib, calls)
        for c in calls:
            print("\n%05x %s: %s %05x-%05x, rebuilt %05x-%05x, %d bytes from %s to %s"
                  % (c.address, c.caller, c.function, *c.original, *c.rebuilt, c.original[1] - c.original[0] + 1,
                     c.pieces[0], c.pieces[-1]))
            if c.original in shown:
                print("  the range of %05x" % shown[c.original])
            else:
                shown[c.original] = c.address
                for p in c.pieces:
                    print("  +%05x %s" % (p.at, p))
            locked += bool(c.differences)
            for m in c.differences:
                print("  DIFFERENCE: %s" % m)
        print("\noutside the library, with a range computed at run time:")
        for call in outside:
            print("  %05x %s: %s" % call)
        for m in problems:
            print("PROBLEM: %s" % m)
        print("\n%d calls compared; locked ranges with a difference: %d; calls not accounted for: %d"
              % (len(calls), locked, len(problems)))
        locked += len(problems)
    return 1 if content or places or locked else 0


if __name__ == "__main__":
    sys.exit(main())
