"""Reader for the Easy OMF-386 objects Watcom's compilers write (rebuild_info/link/omf_386.md).

Only reads: no Watcom tool runs on the host. parse(path) -> Obj with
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

functions(obj) cuts a code segment into its functions; leading_data(obj) is the data the C compiler
put in front of the first one (the initial values of local arrays, under the flat memory model).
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


# location type -> bytes patched, in a USE32 segment (omf_386.md quirk 4: types 1 and 5 are
# 32-bit offsets there)
LOC_WIDTH = {0: 1, 1: 4, 2: 2, 3: 6, 4: 1, 5: 4, 6: 6, 9: 4, 11: 6, 13: 4}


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


def parse(path) -> Obj:
    b = Path(path).read_bytes()
    o = Obj(str(path))
    lnames = [None]
    last = None                 # (segment index, offset) of the latest LEDATA record
    i = 0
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
    return o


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
    """{public name: (offset, end)} of a code segment: a function runs from its public symbol to
    the next one. Every byte must be covered by an LEDATA record, and the first public symbol
    must sit at offset 0 or behind leading_data(), so no code is left outside a function."""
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
