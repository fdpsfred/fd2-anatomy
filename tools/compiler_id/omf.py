"""Reader for the standard 32-bit OMF objects Watcom's compilers write (rebuild_info/link/omf_386.md).

Only reads: no Watcom tool runs on the host. parse(path) -> Obj, objects(path) -> [Obj] of a
library; an Obj has
  segs     [None, Seg...]   1-based like the file's indices; Seg has name, cls, length, data,
                            filled (1 per byte an LEDATA or LIDATA record wrote)
  publics  [(seg index, offset, name)]
  externs  [None, name...]  1-based
  fixups   [Fixup]          seg, off, width, self_relative, kind ('seg'|'grp'|'ext'), target
                            (segment name, group name or external name), disp
  libs     [name]           default libraries the object asks the linker for (COMENT class 0x9F)
  comdefs  [name]           communal (uninitialised, tentative) variables
  order    [(kind, name)]   publics and communals in the order the file declares them
A record this reader does not know raises OmfError: nothing is skipped silently.
parse() and objects() take the width of a field from the record type, so they refuse Easy OMF-386
modules (part of CLIB3S.LIB, for one) with an OmfError. library() reads only the symbol names and handles
both formats.

functions(obj) cuts a code segment at its public symbols; pieces(obj) gives every function the
stretches of the segment that are its code (a compiler may lay part of a function out behind the
end of another one, away from its own symbol); leading_data(obj) is the data the C compiler put
in front of the first function (the initial values of local arrays, under the flat memory model).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import capstone
from capstone import x86

MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
MD.detail = True


class OmfError(Exception):
    pass


@dataclass
class Seg:
    name: str
    cls: str
    length: int
    data: bytearray
    filled: bytearray


@dataclass
class Fixup:
    seg: int
    off: int
    width: int
    self_relative: bool
    kind: str
    target: str
    disp: int


@dataclass
class Obj:
    path: str
    segs: list = field(default_factory=lambda: [None])
    groups: list = field(default_factory=lambda: [None])
    publics: list = field(default_factory=list)
    externs: list = field(default_factory=lambda: [None])
    fixups: list = field(default_factory=list)
    libs: list = field(default_factory=list)
    comdefs: list = field(default_factory=list)
    order: list = field(default_factory=list)

    def seg_index(self, name: str) -> int:
        hits = [k for k, s in enumerate(self.segs) if s and s.name == name]
        if len(hits) != 1:
            raise OmfError("%s: %d segments named %s" % (self.path, len(hits), name))
        return hits[0]

    def has_seg(self, name: str) -> bool:
        return any(s and s.name == name for s in self.segs)


# location type -> bytes patched, in the standard format (rebuild_info/link/omf_386.md, "FIXUPP").
# The compilers' objects use type 9 only
LOC_WIDTH = {0: 1, 1: 2, 2: 2, 3: 4, 4: 1, 5: 2, 9: 4, 11: 6, 13: 4}


def _index(d: bytes, j: int):
    if d[j] & 0x80:
        return ((d[j] & 0x7F) << 8) | d[j + 1], j + 2
    return d[j], j + 1


def _name(d: bytes, j: int):
    n = d[j]
    return d[j + 1:j + 1 + n].decode("latin-1"), j + 1 + n


def _comdef_len(d: bytes, j: int):
    b = d[j]
    if b <= 0x80:
        return b, j + 1
    n = {0x81: 2, 0x84: 3, 0x88: 4}.get(b)
    if n is None:
        raise OmfError("COMDEF length lead byte %#x" % b)
    return int.from_bytes(d[j + 1:j + 1 + n], "little"), j + 1 + n


def _iterated(d: bytes, j: int, w: int):
    """One iterated data block of an LIDATA record at d[j:]: (its expansion, the index after
    it). A block is a repeat count (w bytes), a block count (2 bytes) and then either that many
    nested blocks or, when the block count is 0, a length byte and the bytes to repeat."""
    repeat = int.from_bytes(d[j:j + w], "little")
    blocks = int.from_bytes(d[j + w:j + w + 2], "little")
    j += w + 2
    if blocks == 0:
        n = d[j]
        content = bytes(d[j + 1:j + 1 + n])
        j += 1 + n
    else:
        content = b""
        for _ in range(blocks):
            piece, j = _iterated(d, j, w)
            content += piece
    return content * repeat, j


@dataclass
class Module:
    name: str           # as its THEADR record has it: a source or object path in most libraries
    publics: list = field(default_factory=list)
    externs: list = field(default_factory=list)


def _library(path) -> tuple:
    """(the bytes of an OMF library, its page size); the first module is on the second page."""
    b = Path(path).read_bytes()
    if b[0] != 0xF0:
        raise OmfError("%s: not an OMF library" % path)
    return b, int.from_bytes(b[1:3], "little") + 3


def library(path) -> list:
    """[Module] of an OMF library, in file order: only the symbol names are read."""
    b, page = _library(path)
    out, i, wide = [], page, False
    while b[i] != 0xF1:                                 # end of the modules
        t, n = b[i], int.from_bytes(b[i + 1:i + 3], "little")
        d = b[i + 3:i + 2 + n]
        i += 3 + n
        if t == 0x80:                                   # THEADR
            out.append(Module(_name(d, 0)[0]))
            wide = False
        elif t == 0x88 and d[1] == 0xAA:                # "80386": offsets are 32-bit in even types
            wide = True
        elif t in (0x90, 0x91):                         # PUBDEF
            _, j = _index(d, 0)
            seg, j = _index(d, j)
            j += 2 if seg == 0 else 0
            while j < len(d):
                s, j = _name(d, j)
                _, j = _index(d, j + (4 if wide or t & 1 else 2))
                out[-1].publics.append(s)
        elif t == 0x8C:                                 # EXTDEF
            j = 0
            while j < len(d):
                s, j = _name(d, j)
                _, j = _index(d, j)
                out[-1].externs.append(s)
        elif t in (0x8A, 0x8B):                         # MODEND: the next module starts on a page
            i = -(-i // page) * page
    return out


def objects(path) -> list:
    """[Obj] of an OMF library, in file order."""
    b, page = _library(path)
    out, i = [], page
    while b[i] != 0xF1:                                 # end of the modules
        o, i = _parse(b, path, i)
        out.append(o)
        i = -(-i // page) * page                        # the next module starts on a page
    return out


def parse(path) -> Obj:
    return _parse(Path(path).read_bytes(), path, 0)[0]


def _parse(b: bytes, path, i: int) -> tuple:
    """(Obj, the index after its MODEND) of the object whose records start at b[i]."""
    o = Obj(str(path))
    lnames = [None]
    last = None                 # (segment index, offset) of the latest LEDATA record
    ended = False
    while i < len(b):
        t = b[i]
        n = b[i + 1] | b[i + 2] << 8
        d = b[i + 3:i + 3 + n - 1]
        i += 3 + n
        w = 4 if t & 1 else 2
        if t == 0x80:                                   # THEADR
            pass
        elif t == 0x88:                                 # COMENT
            if d[1] == 0x9F:
                o.libs.append(d[2:].decode("latin-1"))
            elif d[1] == 0xAA and d[2:] == b"80386":
                raise OmfError("%s: an Easy OMF-386 module, not read here" % path)
        elif t == 0x96:                                 # LNAMES
            j = 0
            while j < len(d):
                s, j = _name(d, j)
                lnames.append(s)
        elif t in (0x98, 0x99):                         # SEGDEF
            j = 1
            if d[0] >> 5 == 0:
                j += 3
            length = int.from_bytes(d[j:j + w], "little")
            j += w
            ni, j = _index(d, j)
            ci, j = _index(d, j)
            o.segs.append(Seg(lnames[ni], lnames[ci], length, bytearray(length), bytearray(length)))
        elif t == 0x9A:                                 # GRPDEF
            gi, j = _index(d, 0)
            o.groups.append(lnames[gi])
        elif t in (0x90, 0x91, 0xB6, 0xB7):             # PUBDEF, LPUBDEF
            gi, j = _index(d, 0)
            si, j = _index(d, j)
            if si == 0:
                j += 2
            while j < len(d):
                s, j = _name(d, j)
                off = int.from_bytes(d[j:j + w], "little")
                j += w
                ti, j = _index(d, j)
                o.publics.append((si, off, s))
                o.order.append(("public", s))
        elif t in (0x8C, 0xB4, 0xB5):                   # EXTDEF, LEXTDEF
            j = 0
            while j < len(d):
                s, j = _name(d, j)
                ti, j = _index(d, j)
                o.externs.append(s)
        elif t == 0xB0:                                 # COMDEF
            j = 0
            while j < len(d):
                s, j = _name(d, j)
                ti, j = _index(d, j)
                kind = d[j]
                j += 1
                if kind == 0x61:                        # far: element count, element size
                    _, j = _comdef_len(d, j)
                    _, j = _comdef_len(d, j)
                elif kind == 0x62:                      # near: size
                    _, j = _comdef_len(d, j)
                else:
                    raise OmfError("%s: COMDEF data type %#x" % (path, kind))
                o.externs.append(s)                     # communals share the external index space
                o.comdefs.append(s)
                o.order.append(("comdef", s))
        elif t in (0xA0, 0xA1):                         # LEDATA
            si, j = _index(d, 0)
            off = int.from_bytes(d[j:j + w], "little")
            j += w
            s = o.segs[si]
            k = len(d) - j
            if off + k > s.length:
                raise OmfError("%s: LEDATA past the end of %s" % (path, s.name))
            s.data[off:off + k] = d[j:]
            s.filled[off:off + k] = b"\x01" * k
            last = (si, off)
        elif t in (0xA2, 0xA3):                         # LIDATA
            si, j = _index(d, 0)
            off = int.from_bytes(d[j:j + w], "little")
            j += w
            s = o.segs[si]
            body = bytearray()
            while j < len(d):
                piece, j = _iterated(d, j, w)
                body += piece
            if off + len(body) > s.length:
                raise OmfError("%s: LIDATA past the end of %s" % (path, s.name))
            s.data[off:off + len(body)] = body
            s.filled[off:off + len(body)] = b"\x01" * len(body)
            last = None                                 # a fixup of iterated data is not read
        elif t in (0x9C, 0x9D):                         # FIXUPP
            j = 0
            if last is None:
                raise OmfError("%s: FIXUPP that does not follow an LEDATA record" % path)
            while j < len(d):
                if not d[j] & 0x80:
                    raise OmfError("%s: FIXUPP THREAD subrecord" % path)
                loc = (d[j] >> 2) & 0xF
                rel = not (d[j] & 0x40)
                roff = ((d[j] & 3) << 8) | d[j + 1]
                fd = d[j + 2]
                j += 3
                if fd & 0x80 or fd & 0x08:
                    raise OmfError("%s: FIXUPP uses a thread" % path)
                if (fd >> 4) & 7 < 3:
                    _, j = _index(d, j)
                method = fd & 3
                ti, j = _index(d, j)
                disp = 0
                if not fd & 0x04:
                    disp = int.from_bytes(d[j:j + w], "little")
                    j += w
                if loc not in LOC_WIDTH:
                    raise OmfError("%s: FIXUPP location type %d" % (path, loc))
                if method == 0:
                    kind, target = "seg", o.segs[ti].name
                elif method == 1:
                    kind, target = "grp", o.groups[ti]
                elif method == 2:
                    kind, target = "ext", o.externs[ti]
                else:
                    raise OmfError("%s: FIXUPP target method %d" % (path, method))
                o.fixups.append(Fixup(last[0], last[1] + roff, LOC_WIDTH[loc], rel, kind, target, disp))
        elif t in (0x8A, 0x8B):                         # MODEND
            ended = True
            break
        elif t in (0x94, 0x95):                         # LINNUM
            pass
        else:
            raise OmfError("%s: record type %#x at %#x" % (path, t, i - 3 - n))
    if not ended:
        raise OmfError("%s: no MODEND" % path)
    return o, i


def _accesses(code: bytes, at: int) -> bool:
    """Whether the instruction of `code` (decoded from its start, one after another) that holds
    offset `at` is not LEA and has the 4-byte displacement of a memory operand there."""
    for i in MD.disasm(code, 0):
        if i.address + i.size > at:
            return (i.id != x86.X86_INS_LEA and i.disp_size == 4 and i.address + i.disp_offset == at
                    and any(op.type == x86.X86_OP_MEM for op in i.operands))
    return False


def leading_data(o: Obj, seg: str = "_TEXT") -> int:
    """Bytes of a code segment in front of its first public symbol; 0 when it starts with one.
    They are accepted as data, and only then, when the segment's offset 0 is referred to,
    every fixup that refers into them is the displacement of a memory operand of an instruction
    other than LEA inside one of the segment's functions, and no relative branch or call of the
    segment's functions goes into them: instructions read or write the bytes in place, nothing
    takes their address and nothing jumps there, so they cannot be code left outside a function
    (code is entered by falling into it, by a branch or call, or through an address value: an
    immediate, LEA or a pointer in data). Functions are decoded one instruction after another
    from their symbol. Anything else raises OmfError."""
    if not o.has_seg(seg):
        return 0
    si = o.seg_index(seg)
    s = o.segs[si]
    offs = sorted({off for k, off, _ in o.publics if k == si})
    if not s.length or (offs and offs[0] == 0):
        return 0
    if not offs:
        raise OmfError("%s: %s has no public symbol" % (o.path, seg))
    lead = offs[0]

    def refuse(why):
        return OmfError("%s: %s does not start with a public symbol, and its first %d bytes are "
                        "not data that instructions access in place: %s" % (o.path, seg, lead, why))
    targets = set()
    for f in o.fixups:
        if f.kind == "grp":
            raise refuse("a fixup to group %s (this reader does not record which segments a "
                         "group holds, so what it refers to is not known)" % f.target)
        if f.kind != "seg" or f.target != seg:
            continue
        if f.width != 4 or f.self_relative:
            raise refuse("a fixup at %s+%#x that is self-relative or not a 32-bit offset"
                         % (o.segs[f.seg].name, f.off))
        # the target is the fixup's displacement plus the value stored at its location
        t = (f.disp + int.from_bytes(o.segs[f.seg].data[f.off:f.off + 4], "little")) & 0xFFFFFFFF
        if t >= lead:
            continue
        k = max((x for x in offs if x <= f.off), default=None) if f.seg == si else None
        if k is None:
            raise refuse("%s+%#x holds the address of %s+%#x" % (o.segs[f.seg].name, f.off, seg, t))
        end = offs[offs.index(k) + 1] if offs.index(k) + 1 < len(offs) else s.length
        if not _accesses(bytes(s.data[k:end]), f.off - k):
            raise refuse("the fixup at %#x to %#x is not the displacement of an accessed memory "
                         "operand" % (f.off, t))
        targets.add(t)
    if 0 not in targets:
        raise refuse("nothing refers to offset 0")
    fixed = {f.off for f in o.fixups if f.seg == si}
    for i in MD.disasm(bytes(s.data[lead:]), lead):
        if capstone.CS_GRP_BRANCH_RELATIVE in i.groups and i.address + i.imm_offset not in fixed                 and i.operands[0].imm & 0xFFFFFFFF < lead:
            raise refuse("the branch at %#x goes to %#x" % (i.address, i.operands[0].imm))
    return lead


def functions(o: Obj, seg: str = "_TEXT") -> dict:
    """{public name: (offset, end)} of a code segment cut at its public symbols: from each symbol
    to the next one. Every byte must be covered by an LEDATA record, and the first public symbol
    must sit at offset 0 or behind leading_data(), so no code is left outside these ranges. A
    range is not always one function's code: pieces() says whose each stretch is."""
    if not o.has_seg(seg):
        return {}
    si = o.seg_index(seg)
    s = o.segs[si]
    marks = sorted((off, name) for k, off, name in o.publics if k == si)
    leading_data(o, seg)                    # raises when the bytes before the first are not data
    if not all(s.filled):
        raise OmfError("%s: %s has bytes no data record covers" % (o.path, seg))
    out = {}
    offs = sorted({off for off, _ in marks})
    for off, name in marks:                 # several names at one offset share the range
        k = offs.index(off)
        end = offs[k + 1] if k + 1 < len(offs) else s.length
        if name in out:
            raise OmfError("%s: public symbol %s repeated" % (o.path, name))
        out[name] = (off, end)
    return out


def reach(read, lo: int, hi: int, start: int, stops, leaves, table) -> tuple:
    """({address: size} of the instructions, {address: size} of the jump tables, [addresses of
    the indirect JMPs without a table]) control flow reaches from `start` inside [lo, hi). Flow
    goes on after an instruction
    and after a CALL, to the target of a relative jump (Jcc, JMP, LOOP, JECXZ) and to every entry
    of the table of an indirect JMP. It ends at RET, at an indirect JMP without a table, at a
    relative jump whose operand a fixup fills (the target is in another module), at bytes that
    do not decode, and at an address of `stops` (the entries of the other functions: arriving at
    one, by a jump or by running on, is entering that function, not this one's code).
      read(a)        the bytes at address a (15 are enough)
      leaves(a)      True when a fixup fills the 4-byte field at a
      table(insn)    (address of the table or None when it is not in [lo, hi), its targets) for
                     an indirect JMP; (None, []) when it has no table"""
    out, tables, blind = {}, {}, []
    work = [start]
    while work:
        a = work.pop()
        if a in out or not lo <= a < hi or (a != start and a in stops) or leaves(a):
            continue                        # leaves(a): a table entry, not an instruction
        i = next(MD.disasm(read(a), a), None)
        if i is None:
            continue
        out[a] = i.size
        mn = i.mnemonic
        nxt = a + i.size
        if mn in ("ret", "retf", "iretd", "hlt"):
            continue
        if mn.startswith(("j", "loop")):
            if i.operands[0].type == x86.X86_OP_IMM:
                if not leaves(a + i.imm_offset):
                    work.append(i.operands[0].imm & 0xFFFFFFFF)
            else:
                at, targets = table(i)
                if at is not None and targets:
                    tables[at] = 4 * len(targets)
                if not targets:
                    blind.append(a)
                work.extend(targets)
            if mn != "jmp":
                work.append(nxt)
            continue
        work.append(nxt)
    return out, tables, blind


def _stored(o: Obj, f: Fixup) -> int:
    """The offset a segment-relative fixup refers to: its displacement plus the value stored at
    its location."""
    return (f.disp + int.from_bytes(o.segs[f.seg].data[f.off:f.off + 4], "little")) & 0xFFFFFFFF


def _reach_in(o: Obj, si: int, start: int, stops, at: dict) -> tuple:
    """reach() over one code segment of an object; at: {(segment index, offset): fixup}. A jump
    table is the run of consecutive 4-byte fixups to this segment that starts where the fixup
    of the indirect JMP's displacement points, in whatever segment that is."""
    s = o.segs[si]
    data = s.data

    def leaves(a):
        return (si, a) in at

    def table(i):
        f = at.get((si, i.address + i.disp_offset)) if i.disp_size == 4 else None
        if f is None or f.kind != "seg" or f.self_relative or f.width != 4:
            return None, []
        ti = o.seg_index(f.target)
        t = first = _stored(o, f)
        targets = []
        while True:
            e = at.get((ti, t))
            if e is None or e.kind != "seg" or e.target != s.name or e.self_relative or e.width != 4:
                break
            targets.append(_stored(o, e))
            t += 4
        return (first if ti == si else None), targets

    def read(a):
        return bytes(data[a:a + 15])

    return reach(read, 0, s.length, start, stops, leaves, table)


def pieces(o: Obj, seg: str = "_TEXT", cut: dict = None) -> dict:
    """{public name: [(offset, end), ...]} of a code segment: the stretches that are the
    function's code, the one that starts at its symbol first and the others by offset. cut:
    {name: (offset, end)}, the functions and their symbols' ranges; functions(o, seg) when not
    given (a caller whose segment also holds public data gives the functions alone).

    The compilers do not always keep a function between its symbol and the next one: they may
    put a function's entry behind a function that ends by calling it and leave its loop where it
    is defined, behind the RET of another function (in front of the entry or after it), and they
    put a switch's jump table in front of the function that uses it. So, of the range
    functions() gives symbol S:
      - a jump table that control flow from any symbol reads is nobody's code (it is data), and
        so are the at most 3 bytes in front of it that no flow reaches (they align the table),
        unless the S they lie behind has an indirect JMP without a table;
      - an instruction that control flow from another symbol T reaches and control flow from S
        does not is T's (reach(): relative jumps and jump tables are followed, calls are not,
        and flow that arrives at another symbol stops there);
      - everything else stays with S: its own code, an epilogue of S that other functions jump
        into (the compilers share tails inside a module) and other bytes no flow reaches.
    An instruction two other functions reach and S does not, bytes that are both a table and an
    instruction or belong to two overlapping instructions of different functions, and an
    instruction another function reaches in the range of an S that has an indirect JMP without
    a table (what S reaches is then not known) raise OmfError: nothing is given away on a
    guess."""
    if cut is None:
        cut = functions(o, seg)
    if not cut:
        return {}
    si = o.seg_index(seg)
    ranges = sorted(r for r in set(cut.values()) if r[0] < r[1])    # a symbol at the end is empty
    entries = {lo for lo, _ in ranges} | {off for k, off, _ in o.publics if k == si}
    at = {(f.seg, f.off): f for f in o.fixups}
    flow = {lo: _reach_in(o, si, lo, entries, at) for lo, _ in ranges}
    TABLE = -1
    owner = {}                              # byte -> TABLE, or the symbol whose code it is
    for lo, hi in ranges:                   # a function's own flow inside its own range
        for a, n in flow[lo][0].items():
            if lo <= a < hi:
                for b in range(a, a + n):
                    owner[b] = lo

    def home(a):
        return next((lo for lo, hi in ranges if lo <= a < hi), None)
    for t, (_ins, tables, _blind) in flow.items():
        for a, n in tables.items():
            for b in range(a, a + n):
                if owner.get(b, TABLE) != TABLE:
                    raise OmfError("%s: the jump table the function at %s+%#x reads at %#x overlaps "
                                   "code of the function at %#x" % (o.path, seg, t, a, owner[b]))
                owner[b] = TABLE
    for t, (ins, _tables, _blind) in flow.items():  # what a function reaches in another one's range
        for a, n in ins.items():
            if home(a) is None:
                raise OmfError("%s: the function at %s+%#x reaches %#x, which is in no function's "
                               "range" % (o.path, seg, t, a))
            if home(a) == t or a in flow[home(a)][0]:
                continue
            if flow[home(a)][2]:
                raise OmfError("%s: %s+%#x is reached from the function at %#x and lies in the range of "
                               "the function at %#x, whose indirect JMP at %#x has no jump table: "
                               "whose code it is cannot be told"
                               % (o.path, seg, a, t, home(a), flow[home(a)][2][0]))
            for b in range(a, a + n):
                if owner.setdefault(b, t) != t:
                    raise OmfError(
                        "%s: %s+%#x, in the range of the function at %#x and not reached from it, is "
                        "reached from the function at %#x and is also %s" % (
                            o.path, seg, b, home(a), t,
                            "a jump table" if owner[b] == TABLE else "code of the function at %#x" % owner[b]))
    for t, (_ins, tables, _blind) in flow.items():  # the filler that aligns a table
        for a in tables:
            lo = home(a)
            b = a
            while lo is not None and b > lo and b - 1 not in owner:
                b -= 1
            if 0 < a - b < 4 and not flow[lo][2]:
                owner.update((x, TABLE) for x in range(b, a))
    parts = {lo: [] for lo, _ in ranges}
    for lo, hi in ranges:
        b = lo
        while b < hi:                       # runs of bytes with one owner
            who = owner.get(b, lo)
            e = b
            while e < hi and owner.get(e, lo) == who:
                e += 1
            if who != TABLE:
                parts[who].append((b, e))
            b = e
    out = {}
    for name, (lo, hi) in cut.items():
        if lo == hi:
            out[name] = [(lo, hi)]
            continue
        mine = sorted(parts[lo])
        first = [x for x in mine if x[0] == lo]
        if not first:
            raise OmfError("%s: the function at %s+%#x does not start with its own code"
                           % (o.path, seg, lo))
        out[name] = first + [x for x in mine if x[0] != lo]
    return out


def displaced(o: Obj, seg: str = "_TEXT", cut: dict = None) -> list:
    """[(name, (offset, end))]: the stretches pieces() gives a function outside the range of its
    own symbol. A reader that cuts a segment at its symbols alone asks this first."""
    if cut is None:
        cut = functions(o, seg)
    return [(name, st) for name, sts in pieces(o, seg, cut).items() for st in sts
            if not cut[name][0] <= st[0] < cut[name][1]]
