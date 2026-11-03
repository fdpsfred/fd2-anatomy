"""layout.py -- where a running FD2.EXE's LE objects are in one snapshot's guest RAM, and the
proof that the snapshot is that EXE: the emulator input of the function-level emulation
differential.

The game runs under DOS/4GW flat and unpaged, so a linear address is a physical one and a RAM
offset (tools/wgd/snapshot.py guest_ram). Every fixup whose source lies in the code object holds,
at run time, the runtime base of its target object plus the target offset: each object's runtime
base is voted by those fixups and must be unanimous, and must agree with the placement
tools/wgd/snapshot.py finds by content signatures. Then the whole code object is relocated from
the EXE's own bytes to those bases and compared with RAM byte for byte. The one stretch allowed to
differ is the word the Watcom CRT start-up stores into the code object and __GETDS reads back (the
data selector: _cstart_ writes it, `MOV DS,CS:[addr]` in __GETDS reads it); its address is decoded
from __GETDS itself.
"""
from __future__ import annotations

import struct
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "program_analysis" / "data_audit"))
import parse_le_fixup  # noqa: E402
import snapshot  # noqa: E402

GETDS = "__GETDS"
# MOV DS, word ptr CS:[disp32] (CS override, MOV Sreg r/m16 with ModRM 1D = DS, disp32)
GETDS_OPCODE = bytes([0x2E, 0x8E, 0x1D])


@dataclass(frozen=True)
class Obj:
    number: int
    static_base: int
    size: int
    runtime_base: int


class Layout:
    def __init__(self, objects: list):
        self.objects = list(objects)

    def to_linear(self, a: int) -> int:
        """Static (link) address -> linear address in the snapshot."""
        for o in self.objects:
            if o.static_base <= a < o.static_base + o.size:
                return o.runtime_base + a - o.static_base
        raise KeyError("static address 0x%X is in no LE object" % a)

    def to_static(self, lin: int):
        """(object number, static address) of a linear address inside an object, else None."""
        for o in self.objects:
            if o.runtime_base <= lin < o.runtime_base + o.size:
                return o.number, o.static_base + lin - o.runtime_base
        return None

    def to_json(self) -> list:
        return [o.__dict__ for o in self.objects]

    @classmethod
    def from_json(cls, objs: list) -> "Layout":
        return cls([Obj(**o) for o in objs])


def fixups(exe_bytes: bytes):
    h = parse_le_fixup.parse_le_header(exe_bytes)
    objs = parse_le_fixup.parse_object_table(exe_bytes, h)
    recs = parse_le_fixup.parse_fixup_records(exe_bytes, h, objs)["source_addr_to_target"]
    return {int(s, 16): (int(r["target_addr"], 16), r["trg_obj"]) for s, r in recs.items()}


def getds_word(code: snapshot.LEObject, fx: dict, getds: int) -> int:
    """Static address of the word __GETDS loads DS from."""
    i = getds - code.base
    if code.initial[i:i + 3] != GETDS_OPCODE:
        raise ValueError("%s at 0x%X is not MOV DS,CS:[disp32]: %s"
                         % (GETDS, getds, code.initial[i:i + 7].hex()))
    if getds + 3 not in fx:
        raise ValueError("%s operand at 0x%X carries no fixup" % (GETDS, getds + 3))
    return fx[getds + 3][0]


def locate(exe: Path, ram: bytes, getds: int) -> tuple:
    """(Layout, checks) for one snapshot of `exe`; raises when the snapshot is not that EXE.
    getds: static address of __GETDS in this EXE."""
    blob = exe.read_bytes()
    fx = fixups(blob)
    objs = snapshot.le_objects(exe)
    code = objs[0]
    if code.number != 1:
        raise ValueError("LE object 1 is not first")
    votes = {o.number: Counter() for o in objs}
    locator = snapshot.Locator(objs)
    code_rt = locator.base(ram, 1)
    for s, (t, tobj) in fx.items():
        if code.base <= s < code.base + code.size - 3:
            v = struct.unpack_from("<I", ram, code_rt + s - code.base)[0]
            votes[tobj][v - (t - objs[tobj - 1].base)] += 1
    rbase = {}
    for n, c in votes.items():
        if len(c) != 1:
            raise ValueError("object %d runtime base not unanimous: %s"
                             % (n, [(hex(b), k) for b, k in c.most_common(4)]))
        rbase[n] = next(iter(c))
        sig = locator.base(ram, n)
        if sig != rbase[n]:
            raise ValueError("object %d: fixups say 0x%X, content signatures 0x%X"
                             % (n, rbase[n], sig))
    # relocate the code object from the EXE's own bytes and compare
    exp = bytearray(code.initial.ljust(code.size, b"\0"))
    for s, (t, tobj) in fx.items():
        if code.base <= s < code.base + code.size:
            val = rbase[tobj] + t - objs[tobj - 1].base
            for k in range(4):              # a fixup may straddle the object end
                if s - code.base + k < code.size:
                    exp[s - code.base + k] = (val >> (8 * k)) & 0xFF
    got = ram[rbase[1]:rbase[1] + code.size]
    diff = [code.base + i for i in range(code.size) if exp[i] != got[i]]
    ds = getds_word(code, fx, getds)
    allowed = {ds, ds + 1}
    if not set(diff) <= allowed:
        raise ValueError("code object differs from the relocated EXE at %s"
                         % [hex(a) for a in diff if a not in allowed][:16])
    layout = Layout([Obj(o.number, o.base, o.size, rbase[o.number]) for o in objs])
    checks = {"fixup_votes": {str(n): sum(c.values()) for n, c in votes.items()},
              "code_bytes": code.size, "code_diffs": [hex(a) for a in diff],
              "getds_word": hex(ds)}
    return layout, checks
