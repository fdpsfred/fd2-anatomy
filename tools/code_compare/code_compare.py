#!/usr/bin/env python3
"""code_compare.py -- which functions and data of one rebuild differ from another rebuild.

It answers "did this change alter what the compiler produced?" for two builds of src/ (usually the
build before a rewrite and the build after it; any two builds work). It does not compare code
with the original game: that is the differential tests' job (vs-original below only checks named
data symbols). The verdict says nothing about behaviour when
the machine code is equal but a function reads past a neighbouring symbol at run time (data layout
moved, content unchanged); that is tools/oob_index_audit/ and the find-the-difference step's job.

A build = FD2.EXE + its wlink map (`option map`, `option statics`). Map segment N = LE object N;
object 1 is code. Every map symbol is a unit: a code symbol is a function (but for the named tables
below), a symbol of another object is a data segment. Statics (map flag s) are keyed name@module,
module = the source file in the map's Module line (lib modules: library file name + module), so
statics of one name in different modules are told apart; every other symbol is keyed by its name.

Function (code symbol). Walk from the entry along the control flow; only walked instructions are
compared, so alignment padding after a function never counts:
  - JMP / Jcc / CALL rel to an address of the code object that is not another symbol's entry is
    followed: a body split into pieces is walked wherever the pieces lie, and unnamed code a
    function calls is part of the caller. A branch or call to another entry is a reference only.
  - RET, an indirect JMP, INT3, HLT, UD2 and a far JMP end the path; an indirect CALL and INT n go
    on with the next instruction.
  - Extra starts: every fixup target inside the function's window [entry, next code symbol) that
    is not itself a fixup position, not an entry and not data in the code object (code reached
    through a data pointer, the cases of a switch).
  - Jump table: a fixup field whose target T in the code object is itself a fixup position; the
    table is the run of fixup positions T, T+4, ... and belongs to that instruction (Watcom places
    the table in the previous function's window, so it is never judged by where it lies).
Each walked instruction is its bytes with every fixup field and relative-branch field cleared,
plus the field's target. A target inside the function's window is written as its offset from the
entry (a shared tail the walk followed into another window is not: it moves with that window);
any other target is written in three ways, nearest symbol at or below + offset, nearest
symbol above - offset (obj<N>.head -- the name of the object's head data segment -- or
obj<N>.end stands in when there is none) and start of the data segment holding it + offset
(differs from the first way only in a module's unnamed data), and two targets are
the same when any one way is the same (uninitialised data that moves in _BSS; a folded base such
as table[i - 1] points into the previous symbol). A relative branch whose target lies outside
every object (bytes of the CRT that decode as a branch) keeps its raw bytes. Instructions are
compared in walk order.

Data segment (symbol of another object): its bytes up to the next symbol (the last one to the end
of the object), plus a segment named obj<N>.head from the object's base to its first symbol;
fixup positions in it are compared as targets, the same way. A function that refers to a segment
that differs, by the segment holding a target or the symbol above it, is listed as affected.
When both maps have a Module Segments section (`option verbose`), the data is also cut at the
modules' parts (Build._module_pieces, Build._clip), and a segment that differs only in the
alignment padding behind it counts as the same (tail_padding_only).

Data in the code object (the C compiler puts the initial values of local arrays in front of a
module's first function when it compiles for the flat memory model). A fixup target of the code
object that is no entry and no fixup position is data, not an extra start, when
  - every fixup to it is the displacement of a memory operand of a walked instruction other than
    LEA: such an instruction reads or writes the bytes there and never yields their address, and
    code is entered only by falling into it, by a branch or call (the walk covers both) or
    through an address value, which is a fixup of another kind (an immediate, LEA, a pointer in
    data); and
  - no walked instruction covers it.
The walk that decides this starts at every entry and at every fixup target that is not data by
this rule, so an instruction reached only by decoding what the rule calls data does not count (a
target the rule leaves an extra start is walked, as code that a pointer may enter). Each data
target starts a data segment of the code object, up to the next one, the next code symbol, the
next extra start or the next walked instruction. It is keyed <next code symbol>.pre-<distance to
it in hex> (obj1.end stands in after the last symbol) and is compared and named as a target like
any other data segment, also by the function whose window it lies in. Windows stay as they are:
the CRT's start-up routine jumps over data of its own, so code of a function may follow data in
its window.

A named table in the code object (the library links jump tables with public labels) is a data
segment too: a code symbol that is itself a fixup position. An instruction starts with its
opcode, never with an address the loader fills in, so such a symbol is no function; decoded as
one, its instructions would change with every address the table holds when code merely moves.
It ends where an unnamed one does, no branch is followed into it, and the window of the function
before it goes on behind it. A data segment in the code object of one build and in another
object of the other build differs.

Names on one side only: paired as a rename when their content hash, computed without any symbol
name, is unique among the one-sided names of that kind on both sides. Unpaired ones are added /
removed and count as differences. Comparison applies the renames to every target.

LE header: the DOS stub, the module flags and fixed fields (format, CPU, OS, page size, version),
the entry point and initial ESP (as targets), the automatic data object, the heap size and every
object's flags. Sizes, offsets and counts that follow from the content are not compared.

Outputs (also written to workspace/code_compare/<tag>/compare.json):
  differing functions, differing data segments, functions affected by data, added / removed
  names, renames, header differences; the fingerprint of every function of each build (sha256 of
  its normalised instruction sequence with targets written as symbol at or below + offset: equal
  fingerprints imply an equal verdict, not the reverse); for every differing function present in
  both builds the addresses in the newer build of the instructions a sequence diff marks as
  changed (replace / insert; a deletion is reported at the next instruction of the newer build,
  or at its last one when none follows).

vs-original (the one comparison with the original): the named data symbols of one build, byte by
byte against the data item Ghidra defines at the same name in fd2_game_files/FD2.LE (names and
item lengths from the running Ghidra, OrigSymbols.java), fixup positions equal and their targets
the same symbol in either writing. Exit 0 = every named symbol is the same.

Usage
  python tools/code_compare/code_compare.py compare OLD NEW [--tag T]
  python tools/code_compare/code_compare.py coverage BUILD [--tag T]
  python tools/code_compare/code_compare.py vs-original BUILD NAME... [--tag T] [--ghidra URL]
  OLD / NEW / BUILD: a directory with FD2.EXE and fd2.map (or its out/ subdirectory); `base` or
  `base:BRANCH`, the mainline commit this checkout is based on (merge-base of HEAD and main /
  BRANCH); or a git commit. Commit builds are taken from tools/shared_cache (mainline_build).
  compare exit: 0 = everything the same, 1 = something differs, 2 = cannot judge.
  coverage lists the non-zero bytes of the code object no walk, no fixup position and no data
  segment of the code object covers.
"""
from __future__ import annotations

import argparse
import bisect
import difflib
import hashlib
import json
import re
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import capstone as cs
from capstone import x86 as cx

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "asm_align"))
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import asm_align as AA  # noqa: E402  (LE image with internal fixups applied)
import shared_cache  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import wlink_map as WM  # noqa: E402  (the reader of the map's symbol lines)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

P = AA.P
WS = REPO / "workspace" / "code_compare"
CODE_OBJ = 1
MAP_MODULE = WM.MODULE
MAX_INSN = 15

MD = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
MD.detail = True
END_INS = (cx.X86_INS_INT3, cx.X86_INS_HLT, cx.X86_INS_UD2, cx.X86_INS_LJMP)
# RET near / near imm16 / far / far imm16 and IRET opcodes (Intel SDM Vol. 2, RET and IRET)
RET_OPS = (0xC3, 0xC2, 0xCB, 0xCA, 0xCF)
FIXUP_SIZE = 4          # every fixup is a 32-bit offset (source type 07h); Build checks it

# LE header fields compared as plain values: (offset, size, name), offsets from the 'LE'
# signature as in the IBM "LX - Linear eXecutable Module Format Description" (the LE header has
# the same layout up to the heap size at A8h; Watcom's wlink writes it). Layout fields (page
# counts, table offsets and sizes, checksums) follow from the content and are left out. The
# entry point (EIP object 18h, EIP 1Ch) and initial ESP (object 20h, ESP 24h) are compared as
# targets, the object table entries (24 bytes each, flags at +8) per object.
HEADER_EIP = (0x18, 0x1C)
HEADER_ESP = (0x20, 0x24)
OBJ_ENTRY_SIZE, OBJ_FLAGS_OFF = 24, 8
HEADER_FIELDS = [(0x02, 1, "byte order"), (0x03, 1, "word order"), (0x04, 4, "format level"),
                 (0x08, 2, "cpu type"), (0x0A, 2, "os type"), (0x0C, 4, "module version"),
                 (0x10, 4, "module flags"), (0x28, 4, "page size"), (0x44, 4, "object count"),
                 (0x94, 4, "automatic data object"), (0xA8, 4, "heap size")]


class CompareError(Exception):
    """An input the comparison cannot judge."""


# ---------------------------------------------------------------- one build ----------------
def object_at(objs, a: int):
    return next((o for o in objs if o["base_addr"] <= a < o["base_addr"] + o["virt_size"]), None)


def head_key(idx: int) -> str:
    """The data segment from an object's base to its first symbol, and the name a target in it is
    written with (so a function referring to it is found as affected)."""
    return "obj%d.head" % idx


def fixups_in(sorted_sites, lo: int, hi: int) -> list:
    """Fixup positions (ascending) whose 4 bytes overlap [lo, hi)."""
    i = bisect.bisect_left(sorted_sites, lo - (FIXUP_SIZE - 1))
    out = []
    while i < len(sorted_sites) and sorted_sites[i] < hi:
        out.append(sorted_sites[i])
        i += 1
    return out


def clear_fixup(buf: bytearray, k: int):
    """Zero the bytes of a fixup at offset k (may be negative) that lie inside buf."""
    for p in range(max(k, 0), min(k + FIXUP_SIZE, len(buf))):
        buf[p] = 0


def target_of(objs, sorted_addrs, names_at, t: int, starts=None, start_key=None):
    """('S', (nearest symbol at or below, +off), (nearest symbol above, -off), (data segment
    start at or below, +off)) for an address inside an object, the object's head / end standing
    in when it has no such symbol; else None. The third writing is by the start of a module's
    unnamed data where the map gives one nearer than the symbol below (starts: those addresses,
    ascending; start_key: their names); without them it is the first writing again."""
    o = object_at(objs, t)
    if o is None:
        return None
    lo, hi = o["base_addr"], o["base_addr"] + o["virt_size"]
    i = bisect.bisect_right(sorted_addrs, t) - 1
    if i >= 0 and sorted_addrs[i] >= lo:
        s = sorted_addrs[i]
        below = (names_at[s][0], t - s)
    else:
        below = (head_key(o["idx"]), t - lo)
    j = bisect.bisect_right(sorted_addrs, t)
    if j < len(sorted_addrs) and sorted_addrs[j] < hi:
        s = sorted_addrs[j]
        above = (names_at[s][0], s - t)
    else:
        above = ("obj%d.end" % o["idx"], hi - t)
    seg = below
    if starts:
        k = bisect.bisect_right(starts, t) - 1
        if k >= 0 and starts[k] >= lo and t - starts[k] <= below[1]:
            seg = (start_key[starts[k]], t - starts[k])
    return ("S", below, above, seg)


class Dec:
    """One decoded instruction: size, bytes, the relative-branch field (offset, size) and target,
    the control kind, whether it is a CALL (direct or indirect), and mem: the offset of the
    4-byte displacement of its memory operand (None when it has none, and for LEA, whose memory
    operand is an address computation and not an access)."""
    __slots__ = ("size", "bytes", "rel", "target", "kind", "call", "mem")


def module_key(text: str) -> str:
    """The map Module line's text as a key that does not depend on where the build ran:
    'E:\\out\\obj\\lifemain.obj(life\\main.c)' -> 'life/main.c';
    'E:\\out\\obj\\lifemain.obj(C:\\life\\main.c)' -> 'life/main.c' (WPP386 records the full path
    of the source file, WCC386 the path it was given; the drive is where the build mounted src/);
    'D:\\LIB386\\DOS\\CLIB3S.LIB(cstart)' -> 'CLIB3S.LIB(cstart)'."""
    m = re.match(r"^(.*?)\((.*)\)$", text)
    path, member = (m.group(1), m.group(2)) if m else (text, "")
    base = re.split(r"[\\/]", path)[-1]
    if base.lower().endswith(".obj") and member:
        return re.sub(r"^[A-Za-z]:/", "", member.replace("\\", "/"))
    return base + ("(%s)" % member if member else "")


MODSEG_TITLE = re.compile(r"^\s*\|\s*Module Segments\s*\|\s*$")
MODSEG_LINE = re.compile(r"^(\S.*?)?\s+(\S+)\s+(\S+)\s+([0-9a-fA-F]{4}):([0-9a-fA-F]{8})\s+[!c ]*"
                         r"([0-9a-fA-F]{8})\s*$")
BOX_TITLE = re.compile(r"^\s*\|.*\|\s*$")


def module_segments(map_text: str):
    """The "Module Segments" section of a map written with wlink's `option verbose`: what every
    module put into every segment, as [(module name, segment name, map segment, offset, size)] in
    the order of the map; None when the map has no such section (an older build)."""
    lines = map_text.splitlines()
    start = next((i for i, ln in enumerate(lines) if MODSEG_TITLE.match(ln)), None)
    if start is None:
        return None
    out, module = [], None
    for ln in lines[start + 2:]:
        if BOX_TITLE.match(ln):
            break                           # the title of the next section
        m = MODSEG_LINE.match(ln)
        if not m:
            continue                        # legend, column header, rules, blank lines
        if m.group(1):
            module = m.group(1)
        if module is None:
            raise CompareError("map: a module segment line before any module name: %r" % ln)
        out.append((module, m.group(2), int(m.group(4), 16), int(m.group(5), 16), int(m.group(6), 16)))
    if not out:
        raise CompareError("map: an empty Module Segments section")
    return out


def piece_module(name: str) -> str:
    """The module name of a Module Segments line as the key of its unnamed data: a source path
    without drive and with forward slashes (the same as module_key gives for the Module line of
    that source), a library member as it is."""
    return re.sub(r"^[A-Za-z]:", "", name).replace("\\", "/").lstrip("/")


class Build:
    """A built EXE and its map: image, symbols, functions, data segments."""

    def __init__(self, exe: Path, mapf: Path, label: str = "", use_modules: bool = True):
        self.exe, self.mapf, self.label = Path(exe), Path(mapf), label or str(exe)
        self.use_modules = use_modules   # False: ignore the map's module segments (compare() sets
        #                                  it when the other build's map has none)
        try:
            self.blob = self.exe.read_bytes()
        except OSError as e:
            raise CompareError("%s: %s" % (exe, e))
        try:
            self.hdr = P.parse_le_header(self.blob)
            self.image = AA.Image(self.exe)
            stats = P.parse_fixup_records(self.blob, self.hdr, self.image.objs)["stats"]
        except (AA.GateError, SystemExit, NotImplementedError, RuntimeError, IndexError,
                struct.error) as e:
            # what the LE readers raise on a damaged file: no 'LE' signature (SystemExit), page
            # flags (GateError), a fixup kind or walk they do not know (NotImplementedError,
            # RuntimeError), a table or page past the end of the file (IndexError, struct.error)
            raise CompareError("%s: unreadable LE: %r" % (exe, e))
        if stats["skipped_records"]:
            # only 32-bit offset fixups are in Image.fix: another kind would go uncompared
            raise CompareError("%s: %d fixup records are not 32-bit offsets"
                               % (exe, stats["skipped_records"]))
        self.objs = self.image.objs
        if len(self.objs) < 1:
            raise CompareError("%s: no objects" % exe)
        self.index()

    def index(self):
        """Read the map and index the image's fixups (again, after image.fix was changed)."""
        self.cache = {}
        self.code_data = []
        self._read_map()
        self._index_fixups()
        self._place_code_data()

    # -------------------------------------------------- map
    def _read_map(self):
        syms = []                     # (addr, key)
        self.module_of = {}           # key -> module key of its Module line
        module = None
        map_text = self.mapf.read_text(encoding="latin-1")
        self.modsegs = module_segments(map_text)
        for line in map_text.splitlines():
            mm = MAP_MODULE.match(line)
            if mm:
                module = module_key(mm.group(1))
                continue
            try:
                m = WM.parse_line(line)     # a static with a C++ name: its identifier
            except WM.MapError as e:
                raise CompareError("map %s: %s" % (self.mapf, e))
            if m is None:
                continue
            seg, off, flag, name = m.seg, m.off, m.flag, m.name
            if seg == 0:
                continue                    # absolute symbol: no address
            if seg > len(self.objs):
                raise CompareError("map %s: segment %d, the EXE has %d objects"
                                   % (self.mapf, seg, len(self.objs)))
            o = self.objs[seg - 1]
            if off > o["virt_size"]:
                raise CompareError("map %s: %s at %04x:%08x is past the end of object %d"
                                   % (self.mapf, name, seg, off, seg))
            if flag == "s":
                if module is None:
                    raise CompareError("map %s: static %s before any Module line"
                                       % (self.mapf, name))
                name = "%s@%s" % (name, module)
            syms.append((o["base_addr"] + off, name, seg))
            self.module_of[name] = module
        where = {}
        for a, n, seg in syms:
            where.setdefault(n, set()).add(a)
        twice = sorted(n for n, s in where.items() if len(s) > 1)
        if twice:
            raise CompareError("map %s: one key at two addresses: %s" % (self.mapf, ", ".join(twice)))
        self._fix_for_clip = sorted(self.image.fix)
        self.pieces = self._module_pieces({a for a, _, _ in syms})   # [(lo, hi)] ascending
        # the unnamed start of a module's part of a segment: a data segment of its own
        self.anchor_key = {lo: key for (lo, _), key, _ in self._piece_anchors}
        self.anchor_addrs = sorted(self.anchor_key)
        for key in self.anchor_key.values():
            self.module_of[key] = key.split(":")[0]
        self.addr = {n: a for a, n, _ in syms}
        self.seg_of = {n: seg for _, n, seg in syms}
        self.names_at = {}
        for a, n, _ in syms:
            self.names_at.setdefault(a, []).append(n)
        for v in self.names_at.values():
            v.sort()
        self.sorted_addrs = sorted(self.names_at)
        # a code symbol that is a fixup position is a table, no instruction (the module docstring)
        self.code_tables = sorted({a for a, _, seg in syms
                                   if seg == CODE_OBJ and a in self.image.fix})
        code = sorted((a, n) for a, n, seg in syms
                      if seg == CODE_OBJ and a not in self.image.fix)
        if not code:
            raise CompareError("map %s: no code symbols" % self.mapf)
        self.entries = {a for a, _ in code}
        self.table_set = frozenset(self.code_tables)
        o1 = self.objs[CODE_OBJ - 1]
        self.code_lo, self.code_hi = o1["base_addr"], o1["base_addr"] + o1["virt_size"]
        self.functions = {}           # key -> (entry, window end)
        caddrs = sorted(self.entries)
        for a, n in code:
            i = bisect.bisect_right(caddrs, a)
            self.functions[n] = (a, caddrs[i] if i < len(caddrs) else self.code_hi)
        self.data = {}                # key -> (lo, hi)
        self.data_next = {}           # key -> the symbol of its own module part that ends it
        for o in self.objs:
            if o["idx"] == CODE_OBJ:
                continue
            lo, hi = o["base_addr"], o["base_addr"] + o["virt_size"]
            ads = sorted({a for a in self.names_at if lo <= a < hi}
                         | {a for a in self.anchor_key if lo <= a < hi})
            self.data[head_key(o["idx"])] = (lo, ads[0] if ads else hi)
            for k, a in enumerate(ads):
                end = self._clip(a, ads[k + 1] if k + 1 < len(ads) else hi)
                inside = (k + 1 < len(ads) and ads[k + 1] in self.names_at
                          and self._same_piece(a, ads[k + 1]))
                for n in self.names_at.get(a) or [self.anchor_key[a]]:
                    self.data[n] = (a, end)
                    if inside:
                        self.data_next[n] = ads[k + 1]

    def _module_pieces(self, sym_addrs: set) -> list:
        """The parts of the data objects that the map's Module Segments section gives to one
        module each ([(lo, hi)], ascending, not overlapping), and in self._piece_anchors a name
        for every part that no symbol starts: "<module>:<segment>" (a second part of the same
        name gets "#2", ...). Unnamed data of a module (initial values of local arrays, string
        literals) then belongs to that module's own data segment instead of to whichever symbol
        of another module happens to come before it."""
        self._piece_anchors = []
        if not self.use_modules or self.modsegs is None:
            return []
        pieces, seen = [], {}
        for module, segname, seg, off, size in self.modsegs:
            if seg == 0 or seg == CODE_OBJ or size == 0:
                continue
            if seg > len(self.objs):
                raise CompareError("map %s: module segment in segment %d, the EXE has %d objects"
                                   % (self.mapf, seg, len(self.objs)))
            o = self.objs[seg - 1]
            if off + size > o["virt_size"]:
                raise CompareError("map %s: %s of %s ends past object %d"
                                   % (self.mapf, segname, module, seg))
            lo = o["base_addr"] + off
            pieces.append((lo, lo + size))
            if lo not in sym_addrs:
                key = "%s:%s" % (piece_module(module), segname)
                n = seen[key] = seen.get(key, 0) + 1
                self._piece_anchors.append(((lo, lo + size), key if n == 1 else "%s#%d" % (key, n), seg))
        pieces.sort()
        for (_, h0), (l1, _) in zip(pieces, pieces[1:]):
            if l1 < h0:
                raise CompareError("map %s: module segments overlap at %#x" % (self.mapf, l1))
        return pieces

    def _same_piece(self, a: int, b: int) -> bool:
        """a and b (a < b) lie in one module's part of a segment."""
        i = bisect.bisect_right(self.pieces, (a, float("inf"))) - 1
        return i >= 0 and self.pieces[i][0] <= a and b < self.pieces[i][1]

    def _clip(self, a: int, end: int) -> int:
        """Where the data segment that starts at a ends, given the next symbol (or the object's
        end): at the end of the module part holding a, when what lies between that and `end`
        is the linker's padding between two modules -- all zero and without a fixup. Anything
        else there stays in the segment."""
        i = bisect.bisect_right(self.pieces, (a, float("inf"))) - 1
        if i < 0:
            return end
        lo, hi = self.pieces[i]
        if not (lo <= a < hi) or hi >= end:
            return end
        if any(self.image.img[hi:end]) or fixups_in(self._fix_for_clip, hi, end):
            return end
        return hi

    # -------------------------------------------------- fixups
    def _index_fixups(self):
        self.fix = self.image.fix
        self.fix_sorted = sorted(self.fix)
        self.sites = {}               # fixup target -> its fixup positions, ascending
        for s in self.fix_sorted:
            self.sites.setdefault(self.fix[s], []).append(s)
        # every fixup target of the code object that is no entry and no fixup position: code
        # (extra_starts) or data (code_data); _place_code_data tells them apart, and indexing
        # the fixups again on their own keeps what it told
        self.code_targets = sorted(t for t in self.sites
                                   if self.code_lo <= t < self.code_hi
                                   and t not in self.fix and t not in self.entries)
        data = set(self.code_data)
        self.extra_starts = [t for t in self.code_targets if t not in data]

    def walk_all(self) -> set:
        """Addresses of the instructions some function's walk reaches. One pass with a shared
        `seen` gives the union: walks differ only in following a branch to their own entry, and
        every entry is a start here."""
        seen = set()
        for fn in self.functions:
            self.walk(fn, seen)
        return seen

    def accessed_at(self, s: int, walked) -> bool:
        """Whether the fixup position s is the displacement of a memory operand of an instruction
        of `walked` other than LEA."""
        return any(a in walked and self.decode(a).mem == s - a
                   for a in range(s - MAX_INSN + FIXUP_SIZE, s))

    def accessed_only(self, t: int, walked: set) -> bool:
        """Whether every fixup to t is accessed_at()."""
        return all(self.accessed_at(s, walked) for s in self.sites[t])

    def _place_code_data(self):
        """Tell the data among code_targets (the module docstring's rule) and add its segments
        to data and to the names a target is written with."""
        # only shrinks: first the targets no fixup of another kind refers to when every target
        # is walked as code, then what still holds once the walk starts at none of them
        data = {t for t in self.code_targets if all(self.code_lo <= s < self.code_hi
                                                    for s in self.sites[t])}
        if data:
            self.extra_starts = list(self.code_targets)
            data = {t for t in data if self.accessed_only(t, self.walk_all())}
        walked = set()
        while data:
            self.extra_starts = [t for t in self.code_targets if t not in data]
            walked = self.walk_all()
            keep = {t for t in data if self.accessed_only(t, walked)
                    and not any(a in walked and a + self.decode(a).size > t
                                for a in range(t - MAX_INSN + 1, t + 1))}
            if keep == data:
                break
            data = keep
        self.extra_starts = [t for t in self.code_targets if t not in data]
        self.code_data = sorted(data | set(self.code_tables))
        if not self.code_data:
            return
        entries, order = sorted(self.entries), sorted(walked or self.walk_all())
        for t in self.code_data:
            ends = [self.code_hi]
            for seq in (entries, self.code_data, order, self.extra_starts):
                i = bisect.bisect_right(seq, t)
                if i < len(seq):
                    ends.append(seq[i])
            if t not in data:                       # a table: its own names
                for n in self.names_at[t]:
                    self.data[n] = (t, min(ends))
                continue
            i = bisect.bisect_right(entries, t)
            nxt = self.names_at[entries[i]][0] if i < len(entries) else "obj%d.end" % CODE_OBJ
            key = "%s.pre-%x" % (nxt, (entries[i] if i < len(entries) else self.code_hi) - t)
            if key in self.addr:
                raise CompareError("map %s: the name %s is taken" % (self.mapf, key))
            self.data[key] = (t, min(ends))
            self.addr[key] = t
            self.seg_of[key] = CODE_OBJ
            self.module_of[key] = self.module_of.get(nxt)
            self.names_at[t] = [key]
        self.sorted_addrs = sorted(self.names_at)

    def in_code_data(self, t: int) -> bool:
        """Whether t lies in a data segment of the code object."""
        i = bisect.bisect_right(self.code_data, t) - 1
        return i >= 0 and t < self.data[self.names_at[self.code_data[i]][0]][1]

    def fixups_in(self, lo: int, hi: int):
        return fixups_in(self.fix_sorted, lo, hi)

    def invalidate(self, lo: int, hi: int):
        """Forget the decoded instructions that overlap [lo, hi) (after a byte was changed)."""
        for a in range(lo - MAX_INSN, hi):
            self.cache.pop(a, None)

    # -------------------------------------------------- symbols
    def obj_of(self, a: int):
        return object_at(self.objs, a)

    def file_offset(self, a: int):
        """Offset in the EXE file of image address a, or None when the file holds no byte for it
        (past its object's pages, or past the end of the file: the loader fills it with 0)."""
        o = self.obj_of(a)
        if o is None:
            return None
        hdr = self.hdr
        page = hdr["page_size"]
        k = (a - o["base_addr"]) // page
        if k >= o["pg_count"]:
            return None
        pm = hdr["new_hdr_off"] + hdr["object_pagemap_off"] + (o["pg_first"] - 1 + k) * 4
        e = self.blob[pm:pm + 4]
        pno = (e[0] << 16) | (e[1] << 8) | e[2]
        off = hdr["data_pages_off"] + (pno - 1) * page + (a - o["base_addr"]) % page
        return off if off < len(self.blob) else None

    def target(self, t: int):
        """('S', (below, +off), (above, -off), (segment start, +off)) for an address inside an
        object, else None."""
        return target_of(self.objs, self.sorted_addrs, self.names_at, t, self.anchor_addrs,
                         self.anchor_key)

    # -------------------------------------------------- decoding and walking
    def decode(self, a: int) -> Dec:
        d = self.cache.get(a)
        if d is not None:
            return d
        d = Dec()
        data = bytes(self.image.img[a:a + MAX_INSN])
        it = list(MD.disasm(data, a, 1))
        d.rel, d.target, d.call, d.mem = None, None, False, None
        if not it:
            d.size, d.bytes, d.kind = 1, data[:1], "bad"
            self.cache[a] = d
            return d
        ins = it[0]
        d.size, d.bytes = ins.size, bytes(ins.bytes)
        if (ins.disp_size == FIXUP_SIZE and ins.id != cx.X86_INS_LEA
                and any(o.type == cx.X86_OP_MEM for o in ins.operands)):
            d.mem = ins.disp_offset
        if cs.CS_GRP_BRANCH_RELATIVE in ins.groups:
            d.rel = (ins.imm_offset, ins.imm_size)
            d.target = ins.operands[0].imm & 0xFFFFFFFF
        i = AA.strip_prefix(d.bytes)
        if i < len(d.bytes) and d.bytes[i] in RET_OPS:
            d.kind = "end"
        elif ins.id in END_INS:
            d.kind = "end"
        elif ins.id == cx.X86_INS_JMP:
            d.kind = "jmp" if d.rel else "end"
        elif ins.id == cx.X86_INS_CALL:
            d.kind = "call" if d.rel else "seq"
            d.call = True
        elif d.rel:
            d.kind = "jcc"
        else:
            d.kind = "seq"
        self.cache[a] = d
        return d

    def follows(self, t: int, entry: int) -> bool:
        """Whether the walk for the function at `entry` goes on at the branch / call target t."""
        return (self.code_lo <= t < self.code_hi and (t not in self.entries or t == entry)
                and t not in self.table_set)

    def walk(self, fn: str, seen: set | None = None) -> list:
        """Addresses of the instructions walked for fn, in walk order (walk_from's `seen`)."""
        entry, wend = self.functions[fn]
        starts = [entry] + self.extra_starts[bisect.bisect_left(self.extra_starts, entry):
                                             bisect.bisect_left(self.extra_starts, wend)]
        return self.walk_from(entry, starts, seen)

    def walk_from(self, entry: int, starts, seen: set | None = None) -> list:
        """Addresses walked from `starts` (in this order) for the function at `entry`, in walk
        order, under the rules of walk(); addresses already in `seen` (updated) are not walked
        again."""
        order = []
        seen = set() if seen is None else seen
        for s in starts:
            work = [s]
            while work:
                a = work.pop()
                if a in seen or not (self.code_lo <= a < self.code_hi):
                    continue
                seen.add(a)
                order.append(a)
                d = self.decode(a)
                nxt = a + d.size
                if d.kind == "end" or d.kind == "bad":
                    succ = []
                elif d.kind == "jmp":
                    succ = [d.target] if self.follows(d.target, entry) else []
                elif d.kind in ("call", "jcc"):
                    succ = [nxt] + ([d.target] if self.follows(d.target, entry) else [])
                else:
                    succ = [nxt]
                work.extend(reversed(succ))
        return order

    def table_at(self, t: int) -> list:
        """The jump table starting at t: the run of fixup positions t, t+4, ... (code object)."""
        out = []
        while t in self.fix and self.code_lo <= t < self.code_hi:
            out.append(t)
            t += 4
        return out

    def function_tokens(self, fn: str):
        """(tokens, addresses): one token per walked instruction = (masked bytes, refs); refs =
        ((field position, form), ...) where form is ('@', offset from entry), ('S', below,
        above) or, for a jump-table entry, position ('T', k)."""
        entry, wend = self.functions[fn]
        order = self.walk(fn)

        def form(t):
            # only a target inside the function's own window is an offset from the entry: a body
            # piece the walk followed into another function's window (a shared tail) moves with
            # that window, and its symbol writings stay the same when only that function changes.
            # Data in the window is named, so the function is found as affected when it differs
            if entry <= t < wend and not self.in_code_data(t):
                return ("@", t - entry)
            return self.target(t)

        toks = []
        for a in order:
            d = self.decode(a)
            b = bytearray(d.bytes)
            refs = []
            for s in self.fixups_in(a, a + d.size):
                k = s - a
                clear_fixup(b, k)
                t = self.fix[s]
                refs.append((k, form(t)))
                tab = self.table_at(t) if t != s else []
                for n, ts in enumerate(tab):
                    refs.append((("T", k, n), form(self.fix[ts])))
            if d.rel is not None:
                f = form(d.target)
                if f is not None:
                    k, z = d.rel
                    b[k:k + z] = b"\0" * z
                    refs.append((("R", k), f))
            toks.append((bytes(b), tuple(refs)))
        return toks, order

    def data_token(self, key: str):
        lo, hi = self.data[key]
        b = bytearray(self.image.img[lo:hi])
        refs = []
        for s in self.fixups_in(lo, hi):
            k = s - lo
            clear_fixup(b, k)
            refs.append((k, self.target(self.fix[s])))
        return (hi - lo, bytes(b), tuple(refs))

    def header(self) -> dict:
        le = self.hdr["new_hdr_off"]
        # the MZ stub before the LE header, without e_lfanew (the LE header's offset, MZ 3Ch)
        out = {"DOS stub": ("raw", hashlib.sha256(self.blob[:0x3C] + self.blob[0x40:le]).hexdigest())}
        for off, size, name in HEADER_FIELDS:
            out[name] = ("raw", int.from_bytes(self.blob[le + off:le + off + size], "little"))
        for name, (oo, ao) in (("entry point", HEADER_EIP), ("initial ESP", HEADER_ESP)):
            on, ad = (struct.unpack_from("<I", self.blob, le + oo)[0],
                      struct.unpack_from("<I", self.blob, le + ao)[0])
            if not 1 <= on <= len(self.objs):
                out[name] = ("raw", (on, ad))
                continue
            t = self.objs[on - 1]["base_addr"] + ad
            o = self.objs[on - 1]
            out[name] = (self.target(t) if t < o["base_addr"] + o["virt_size"]
                         else ("S", ("obj%d.end" % on, t - o["base_addr"] - o["virt_size"]),
                               ("obj%d.end" % on, t - o["base_addr"] - o["virt_size"])))
        for o in self.objs:
            out["object %d flags" % o["idx"]] = ("raw", o["flags"])
        return out


# ---------------------------------------------------------------- forms ------------------
def same_form(fa, fb, ren: dict) -> bool:
    """Two targets are the same: equal offset in their function, or one of the ways of writing
    the address (symbol below, symbol above, data segment start below) names the same thing
    (renames applied) with the same offset."""
    if fa is None or fb is None:
        return fa is fb
    if fa[0] != fb[0]:
        return False
    if fa[0] == "S":
        (bn, bo), (an, ao) = fa[1], fa[2]
        if ((ren.get(bn, bn), bo) == fb[1]) or ((ren.get(an, an), ao) == fb[2]):
            return True
        if len(fa) > 3 and len(fb) > 3:
            sn, so = fa[3]
            return (ren.get(sn, sn), so) == fb[3]
        return False
    return fa == fb


def same_refs(ra, rb, ren) -> bool:
    return len(ra) == len(rb) and all(pa == pb and same_form(fa, fb, ren)
                                      for (pa, fa), (pb, fb) in zip(ra, rb))


def same_token(ta, tb, ren) -> bool:
    return ta[0] == tb[0] and same_refs(ta[1], tb[1], ren)


def same_data(da, db, ren) -> bool:
    return da[0] == db[0] and da[1] == db[1] and same_refs(da[2], db[2], ren)


MAX_TAIL_PADDING = 3     # the compiler's data segments are aligned to 4 bytes at most (SEGDEF)


def tail_padding_only(da, db, ren, next_a, next_b) -> bool:
    """Two data segments of one symbol differ only in the alignment padding behind the symbol:
    the compiler pads with zero bytes up to the next symbol of the same module, and neither the
    map nor the object file tells the padding from the symbol's own last bytes. So this can be
    told only from the two builds together: everything up to the shorter length is the same, and
    what the longer one has more is 1 to MAX_TAIL_PADDING zero bytes without a fixup that end at
    a symbol of the same module (next_a / next_b: its address in that build, None when the
    segment does not end at one) whose address is aligned to more than that many bytes.
    A symbol that really grew or shrank by such zero bytes is taken for the same: code that did
    not change then reads the same bytes at every offset the shorter one has, and reading past
    it is a cross-symbol read (see limits.md)."""
    (la, ba, ra), (lb, bb, rb) = da, db
    if la == lb:
        return False
    n, extra = min(la, lb), abs(la - lb)
    long_bytes, nxt = (ba, next_a) if la > lb else (bb, next_b)
    if nxt is None or extra > MAX_TAIL_PADDING or nxt % (2 if extra == 1 else 4):
        return False
    if any(pos + 4 > n for pos, _ in (ra if la > lb else rb)) or any(long_bytes[n:]):
        return False
    return ba[:n] == bb[:n] and same_refs(ra, rb, ren)


def below_only(f, ren=None):
    if f is None or f[0] != "S":
        return f
    n, o = f[1]
    return ("S", ((ren or {}).get(n, n), o))


def blind(f):
    """A target without any symbol name (for rename pairing)."""
    if f is None or f[0] != "S":
        return f
    return ("S", f[1][1])


def tok_key(t, ren=None):
    return (t[0], tuple((p, below_only(f, ren)) for p, f in t[1]))


def fingerprint(toks) -> str:
    return hashlib.sha256(repr([tok_key(t) for t in toks]).encode("utf-8")).hexdigest()


def blind_hash_fn(toks) -> str:
    return hashlib.sha256(repr([(t[0], tuple((p, blind(f)) for p, f in t[1]))
                                for t in toks]).encode("utf-8")).hexdigest()


def blind_hash_data(d) -> str:
    return hashlib.sha256(repr((d[0], d[1], tuple((p, blind(f)) for p, f in d[2])))
                          .encode("utf-8")).hexdigest()


def ref_names(refs) -> set:
    """The data segments (and symbols) the targets lie in or next to: the segment whose start is
    at or below the target -- the symbol below, or a module's unnamed data that starts nearer --
    and the symbol above."""
    out = set()
    for _, f in refs:
        if f is not None and f[0] == "S":
            out.add(f[3][0] if len(f) > 3 else f[1][0])
            out.add(f[2][0])
    return out


# ---------------------------------------------------------------- comparison ---------------
def pair_renames(only_a, only_b, hash_a, hash_b) -> dict:
    """{old name: new name} for one-sided names whose name-free hash is unique on both sides."""
    ca, cb = {}, {}
    for n in only_a:
        ca.setdefault(hash_a[n], []).append(n)
    for n in only_b:
        cb.setdefault(hash_b[n], []).append(n)
    return {ca[h][0]: cb[h][0] for h in ca if len(ca[h]) == 1 and len(cb.get(h, ())) == 1}


def changed_addresses(ta, tb, order_b, ren) -> list:
    """[(address in the newer build, kind)] of the instructions a sequence diff marks changed."""
    ka = [tok_key(t, ren) for t in ta]
    kb = [tok_key(t) for t in tb]
    out = []
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        if op == "replace" and i2 - i1 == j2 - j1:
            for i, j in zip(range(i1, i2), range(j1, j2)):
                if not same_token(ta[i], tb[j], ren):
                    out.append((order_b[j], "replace"))
            continue
        if op in ("replace", "insert"):
            out += [(order_b[j], op) for j in range(j1, j2)]
        else:
            if j1 < len(order_b):
                out.append((order_b[j1], "delete"))
            else:
                out.append((order_b[-1] if order_b else None, "delete-at-end"))
    return out


class Result:
    def __init__(self):
        self.header = []
        self.functions = {"different": [], "only_old": [], "only_new": [], "renamed": [],
                          "affected_by_data": []}
        self.data = {"different": [], "only_old": [], "only_new": [], "renamed": [],
                     "padding_only": []}
        self.changed = {}
        self.fingerprints = {"old": {}, "new": {}}
        self.identical = False
        self.module_segments = False     # data cut at the modules' parts (both maps list them)
        self.seconds = 0.0

    def as_json(self, A: Build, B: Build) -> dict:
        return {"old": {"exe": str(A.exe), "map": str(A.mapf), "label": A.label,
                        "sha256": hashlib.sha256(A.blob).hexdigest()},
                "new": {"exe": str(B.exe), "map": str(B.mapf), "label": B.label,
                        "sha256": hashlib.sha256(B.blob).hexdigest()},
                "identical": self.identical, "module_segments": self.module_segments,
                "header": self.header,
                "functions": self.functions, "data": self.data,
                "changed_instructions": {fn: [{"addr": "%08x" % a if a is not None else None,
                                               "kind": k} for a, k in v]
                                         for fn, v in self.changed.items()},
                "fingerprints": self.fingerprints, "seconds": round(self.seconds, 2)}

    def summary(self) -> list:
        f, d = self.functions, self.data
        L = []
        for name, items in (("header field differs", self.header),
                            ("function differs", f["different"]),
                            ("function only in old", f["only_old"]),
                            ("function only in new", f["only_new"]),
                            ("function refers to a differing data segment", f["affected_by_data"]),
                            ("data segment differs", d["different"]),
                            ("data segment only in old", d["only_old"]),
                            ("data segment only in new", d["only_new"]),
                            ("data segment same but for its tail padding", d["padding_only"])):
            for it in items:
                L.append("%-44s %s" % (name, it))
        for o, n in f["renamed"]:
            L.append("%-44s %s -> %s" % ("function renamed (content same)", o, n))
        for o, n in d["renamed"]:
            L.append("%-44s %s -> %s" % ("data segment renamed (content same)", o, n))
        L.append("functions: %d old / %d new, differing %d, affected by data %d, renamed %d; "
                 "data segments differing %d, renamed %d; header differences %d"
                 % (len(self.fingerprints["old"]), len(self.fingerprints["new"]),
                    len(f["different"]) + len(f["only_old"]) + len(f["only_new"]),
                    len(f["affected_by_data"]), len(f["renamed"]),
                    len(d["different"]) + len(d["only_old"]) + len(d["only_new"]),
                    len(d["renamed"]), len(self.header)))
        L.append("=> %s (%.1fs)" % ("ALL SAME: machine code, data and LE header are the same"
                                    if self.identical else "DIFFERENT", self.seconds))
        return L


def compare(A: Build, B: Build, modules: bool = True, padding: bool = True) -> Result:
    """modules=False cuts the data at the symbols only, whatever the maps list; padding=False
    counts a change of the alignment padding behind a symbol as a difference (tests)."""
    t0 = time.time()
    r = Result()
    # module segments only when both maps have them: the two builds must cut their data alike
    both = modules and A.modsegs is not None and B.modsegs is not None
    for X in (A, B):
        if X.use_modules != both and X.modsegs is not None:
            X.use_modules = both
            X.index()
    r.module_segments = both
    fa = {fn: A.function_tokens(fn) for fn in A.functions}
    fb = {fn: B.function_tokens(fn) for fn in B.functions}
    da = {k: A.data_token(k) for k in A.data}
    db = {k: B.data_token(k) for k in B.data}
    r.fingerprints = {"old": {fn: fingerprint(t) for fn, (t, _) in sorted(fa.items())},
                      "new": {fn: fingerprint(t) for fn, (t, _) in sorted(fb.items())}}
    # renames, functions and data separately; a renamed symbol keeps its name on every target
    only_fa, only_fb = sorted(set(fa) - set(fb)), sorted(set(fb) - set(fa))
    ren_f = pair_renames(only_fa, only_fb, {n: blind_hash_fn(fa[n][0]) for n in only_fa},
                         {n: blind_hash_fn(fb[n][0]) for n in only_fb})
    only_da, only_db = sorted(set(da) - set(db)), sorted(set(db) - set(da))
    ren_d = pair_renames(only_da, only_db, {n: blind_hash_data(da[n]) for n in only_da},
                         {n: blind_hash_data(db[n]) for n in only_db})
    ren = dict(ren_f)
    ren.update(ren_d)
    # every other name of a symbol address that is renamed is renamed with it; names the target
    # writing uses are the first name at an address, so map those too
    for o, n in list(ren.items()):
        if o in A.addr and n in B.addr:
            ren.setdefault(A.names_at[A.addr[o]][0], B.names_at[B.addr[n]][0])
    r.functions["renamed"] = sorted(ren_f.items())
    r.data["renamed"] = sorted(ren_d.items())
    r.functions["only_old"] = sorted(n for n in only_fa if n not in ren_f)
    r.functions["only_new"] = sorted(n for n in only_fb if n not in set(ren_f.values()))
    r.data["only_old"] = sorted(n for n in only_da if n not in ren_d)
    r.data["only_new"] = sorted(n for n in only_db if n not in set(ren_d.values()))
    # data
    dd_new = set(r.data["only_new"])
    dd_old = set(r.data["only_old"])
    for k in sorted(da):
        kb = ren.get(k, k)
        if kb not in db:
            continue
        if (A.seg_of.get(k) == CODE_OBJ) != (B.seg_of.get(kb) == CODE_OBJ):
            r.data["different"].append(kb)          # moved into or out of the code object
            dd_new.add(kb)
            dd_old.add(k)
        elif not same_data(da[k], db[kb], ren):
            if padding and both and tail_padding_only(da[k], db[kb], ren, A.data_next.get(k),
                                                      B.data_next.get(kb)):
                r.data["padding_only"].append(kb)
                continue
            r.data["different"].append(kb)
            dd_new.add(kb)
            dd_old.add(k)
    # functions
    for fn in sorted(fa):
        nb = ren_f.get(fn, fn)
        if nb not in fb:
            continue
        ta, _ = fa[fn]
        tb, ob = fb[nb]
        if len(ta) == len(tb) and all(same_token(x, y, ren) for x, y in zip(ta, tb)):
            continue
        r.functions["different"].append(nb)
        r.changed[nb] = changed_addresses(ta, tb, ob, ren)
    inv = {v: k for k, v in ren_f.items()}
    differing = set(r.functions["different"]) | set(r.functions["only_new"])
    aff = set()
    for fn, (tb, _) in fb.items():
        if fn in differing:
            continue
        names = set().union(*(ref_names(t[1]) for t in tb)) if tb else set()
        old = inv.get(fn, fn)
        if old in fa:
            for t in fa[old][0]:
                names |= {ren.get(n, n) for n in ref_names(t[1]) if n in dd_old}
        if names & dd_new or names & {ren.get(n, n) for n in dd_old}:
            aff.add(fn)
    r.functions["affected_by_data"] = sorted(aff)
    # header
    ha, hb = A.header(), B.header()
    for k in sorted(set(ha) | set(hb)):
        x, y = ha.get(k), hb.get(k)
        if x is None or y is None or not same_form(x, y, ren):
            r.header.append("%s: %r -> %r" % (k, x, y))
    r.identical = not (r.header or r.functions["different"] or r.functions["only_old"]
                       or r.functions["only_new"] or r.data["different"] or r.data["only_old"]
                       or r.data["only_new"])
    r.seconds = time.time() - t0
    return r


# ---------------------------------------------------------------- coverage ---------------
def coverage(B: Build) -> list:
    """[(lo, hi, window symbol, bytes)]: non-zero runs of the code object that no walked
    instruction of any function, no jump table such an instruction refers to and no data
    segment of the code object covers."""
    cov = bytearray(B.code_hi - B.code_lo)
    for fn in B.functions:
        for a in B.walk(fn):
            d = B.decode(a)
            for x in range(a, min(a + d.size, B.code_hi)):
                cov[x - B.code_lo] = 1
            for s in B.fixups_in(a, a + d.size):
                for e in B.table_at(B.fix[s]):
                    cov[e - B.code_lo:e - B.code_lo + FIXUP_SIZE] = b"\1" * FIXUP_SIZE
    for t in B.code_data:                       # compared as data segments
        lo, hi = B.data[B.names_at[t][0]]
        cov[lo - B.code_lo:hi - B.code_lo] = b"\1" * (hi - lo)
    out, a = [], B.code_lo
    img = B.image.img
    while a < B.code_hi:
        if cov[a - B.code_lo] or img[a] == 0:
            a += 1
            continue
        e = a
        while e < B.code_hi and not cov[e - B.code_lo]:
            e += 1
        while img[e - 1] == 0:
            e -= 1
        n, off = B.target(a)[1]
        out.append((a, e, "%s+%x" % (n, off), bytes(img[a:e])))
        a = e
    return out


# ---------------------------------------------------------------- data vs the original -----
ORIG_SCRIPT = HERE / "OrigSymbols.java"


class Original:
    """FD2.LE (fd2_game_files/) laid out with its fixups applied, and the names Ghidra gives its
    functions and labels with the length of the data item defined at each (OrigSymbols.java, run
    in the running Ghidra). Ghidra's default / loader names (asm_align.AUTO_NAME) are not names."""

    def __init__(self, ghidra: str = AA.GHIDRA, program: str = AA.ORIG_PROGRAM):
        try:
            self.image = AA.Image(AA.ORIG_LE)
        except (OSError, AA.GateError) as e:
            raise CompareError("original %s: %s" % (AA.ORIG_LE, e))
        self.objs = self.image.objs
        body = json.dumps({"script_name": ORIG_SCRIPT.as_posix(), "args": program}).encode("utf-8")
        url = "%s/run_ghidra_script?%s" % (ghidra, urllib.parse.urlencode({"program": program}))
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with ghidra_slot.slot("code_compare"), urllib.request.urlopen(req, timeout=300) as r:
                resp = json.loads(r.read().decode("utf-8"))
        except OSError as e:
            raise CompareError("Ghidra (%s) is needed for the original's names: %s" % (ghidra, e))
        con = resp.get("console_output", resp.get("error", ""))
        m = re.search(r"^OrigSymbols n=(\d+)\s*$", con, re.M)
        if not resp.get("success") or not m:
            raise CompareError("%s did not complete: %s" % (ORIG_SCRIPT.name, con[-1500:]))
        self.length, self.names_at, self.twice = {}, {}, set()
        rows = 0
        for line in con.splitlines():
            p = line.rstrip("\r").split("\t")
            if p[0] != "SYM" or len(p) != 4:
                continue
            rows += 1
            if AA.AUTO_NAME.match(p[1]):
                continue
            a = int(p[2], 16)
            if p[1] in self.length and self.length[p[1]][0] != a:
                self.twice.add(p[1])            # names a target either way; never a data item
            self.length[p[1]] = (a, int(p[3]))
            self.names_at.setdefault(a, []).append(p[1])
        if rows != int(m.group(1)) or not self.length:
            raise CompareError("%s answered %d of %s lines" % (ORIG_SCRIPT.name, rows, m.group(1)))
        for v in self.names_at.values():
            v.sort()
        self.sorted_addrs = sorted(self.names_at)
        blob = Path(AA.ORIG_LE).read_bytes()
        hdr = P.parse_le_header(blob)
        if P.parse_fixup_records(blob, hdr, self.objs)["stats"]["skipped_records"]:
            raise CompareError("original %s has fixups that are not 32-bit offsets" % AA.ORIG_LE)
        self.fix = self.image.fix
        self.fix_sorted = sorted(self.fix)

    def target(self, t: int):
        return target_of(self.objs, self.sorted_addrs, self.names_at, t)


def plain(name: str) -> str:
    """A rebuild key without its @module (a static's name in src/ is the name in Ghidra)."""
    return name.split("@", 1)[0]


def fixup_map(side, lo: int, hi: int) -> dict:
    """{offset from lo: target} of side's fixups overlapping [lo, hi)."""
    return {s - lo: side.fix[s] for s in fixups_in(side.fix_sorted, lo, hi)}


def vs_original(B: Build, O: Original, names) -> list:
    """[(rebuild name, verdict, detail)]: each named data symbol's bytes against the original's
    data item of the same name, over the original item's length. Fixup positions must be the same
    and their targets the same symbol in either writing (names compared without the rebuild's
    @module). names: rebuild data keys or plain names, at least one: the rebuild and Ghidra do not
    cut the data into the same symbols (Ghidra labels inside tables, the rebuild one symbol per
    table), so only symbols a change is known to touch are compared.
    verdict: same | different | missing | no-item."""
    if not names:
        raise CompareError("vs-original needs the data symbols to compare")
    by_plain = {}
    for k in B.data:
        by_plain.setdefault(plain(k), []).append(k)
    keys = []
    for n in names:
        ks = [n] if n in B.data else by_plain.get(n, [])
        if len(ks) != 1:
            raise CompareError("%s: %s in the build's data" % (n, "not" if not ks else
                                                                 "ambiguous (%s)" % ks))
        keys.append(ks[0])
    out = []
    for k in keys:
        n = plain(k)
        if n not in O.length or n in O.twice:
            out.append((k, "missing", "no symbol of this name in Ghidra" if n not in O.length
                        else "Ghidra has this name at more than one address"))
            continue
        oa, ln = O.length[n]
        if ln == 0:
            out.append((k, "no-item", "Ghidra defines no data item at %08x" % oa))
            continue
        lo, hi = B.data[k]
        if hi - lo < ln:
            out.append((k, "different", "rebuild segment %d bytes, original item %d" % (hi - lo, ln)))
            continue
        fb = fixup_map(B, lo, lo + ln)
        fo = fixup_map(O, oa, oa + ln)
        why = []
        if sorted(fb) != sorted(fo):
            why.append("fixup positions %s vs original %s"
                       % (sorted(fb), sorted(fo)))
        bb = bytearray(B.image.img[lo:lo + ln])
        bo = bytearray(O.image.img[oa:oa + ln])
        for kk in set(fb) | set(fo):
            clear_fixup(bb, kk)
            clear_fixup(bo, kk)
        if bb != bo:
            p = next(i for i in range(ln) if bb[i] != bo[i])
            why.append("bytes differ from +%x (%02x vs original %02x)" % (p, bb[p], bo[p]))
        for kk in sorted(set(fb) & set(fo)):
            tb, to = B.target(fb[kk]), O.target(fo[kk])
            tb = tb and ("S", (plain(tb[1][0]), tb[1][1]), (plain(tb[2][0]), tb[2][1]))
            if not same_form(tb, to, {}):
                why.append("pointer at +%x: %s vs original %s" % (kk, tb, to))
        out.append((k, "different" if why else "same",
                    "; ".join(why) if why else "%d bytes" % ln))
    return out


# ---------------------------------------------------------------- inputs ------------------
def resolve_build(spec: str, label: str = "") -> Build:
    """base[:BRANCH], a directory with FD2.EXE and fd2.map (or its out/), else a git commit."""
    if spec == "base" or spec.startswith("base:"):
        # the mainline commit this checkout is based on: merge-base of HEAD and the mainline
        branch = spec[len("base:"):] or "main"
        proc = subprocess.run(["git", "-C", str(REPO), "merge-base", "HEAD", branch],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            raise CompareError("no merge-base of HEAD and %s: %s" % (branch, proc.stderr.strip()))
        sha = proc.stdout.strip()
        d = commit_build(sha)
        return Build(d / "FD2.EXE", d / "fd2.map", label or "base %s (%s)" % (sha[:8], branch))
    p = Path(spec)
    if p.is_dir():
        for d in (p, p / "out"):
            if (d / "FD2.EXE").is_file() and (d / "fd2.map").is_file():
                return Build(d / "FD2.EXE", d / "fd2.map", label or str(d))
        raise CompareError("%s: no FD2.EXE + fd2.map in it or in its out/" % p)
    try:
        sha = shared_cache.resolve_commit(spec)
    except RuntimeError as e:
        raise CompareError("%s is neither a build directory nor a commit: %s" % (spec, e))
    d = commit_build(sha)
    return Build(d / "FD2.EXE", d / "fd2.map", label or "commit %s" % sha[:8])


def commit_build(sha: str) -> Path:
    try:
        return shared_cache.mainline_build(sha)
    except RuntimeError as e:
        raise CompareError("no build of commit %s: %s" % (sha[:8], e))


def affected_functions(result: dict) -> set:
    """The functions a compare result (compare.json) marks affected, by the newer build's names:
    their code differs, only the newer build has them, or they refer to a differing data
    segment."""
    f = result["functions"]
    return set(f["different"]) | set(f["only_new"]) | set(f["affected_by_data"])


def write_report(tag: str, name: str, obj, lines) -> Path:
    d = WS / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / (name + ".json")).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n",
                                      encoding="utf-8")
    (d / (name + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return d


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compare")
    c.add_argument("old")
    c.add_argument("new")
    c.add_argument("--tag", default="compare")
    v = sub.add_parser("coverage")
    v.add_argument("build")
    v.add_argument("--tag", default="coverage")
    o = sub.add_parser("vs-original")
    o.add_argument("build")
    o.add_argument("names", nargs="+")
    o.add_argument("--tag", default="vs_original")
    o.add_argument("--ghidra", default=AA.GHIDRA)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "vs-original":
            B = resolve_build(a.build)
            res = vs_original(B, Original(a.ghidra), a.names)
            bad = [x for x in res if x[1] != "same"]
            lines = ["%-9s %-60s %s" % (v, k, d) for k, v, d in res]
            lines.append("data symbols compared with the original: %d, same %d, other %d => %s"
                         % (len(res), len(res) - len(bad), len(bad), "SAME" if not bad else "NOT SAME"))
            write_report(a.tag, "vs_original", [{"name": k, "verdict": v, "detail": d}
                                                for k, v, d in res], lines)
            print("\n".join(lines))
            return 0 if not bad else 1
        if a.cmd == "compare":
            A, B = resolve_build(a.old), resolve_build(a.new)
            r = compare(A, B)
            lines = ["old: %s" % A.label, "new: %s" % B.label] + r.summary()
            d = write_report(a.tag, "compare", r.as_json(A, B), lines)
            print("\n".join(lines))
            print("report: %s" % (d / "compare.json"))
            return 0 if r.identical else 1
        B = resolve_build(a.build)
        runs = coverage(B)
        lines = ["%08x %4d %-60s %s" % (lo, hi - lo, w, b.hex()) for lo, hi, w, b in runs]
        lines.append("uncovered non-zero runs: %d, bytes: %d"
                     % (len(runs), sum(hi - lo for lo, hi, _, _ in runs)))
        write_report(a.tag, "coverage", [{"addr": "%08x" % lo, "len": hi - lo, "where": w,
                                          "bytes": b.hex()} for lo, hi, w, b in runs], lines)
        print("\n".join(lines))
        return 0
    except CompareError as e:
        print("cannot judge: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
