"""covread.py -- which game functions a run of the coverage build (covbuild.py) has entered, read
from one DOSBox-X snapshot.

Every function wcc386 compiled with -ep calls __PRO from its prologue; __PRO (fd2cov.obj,
tools/fd2_diff/make_pro_obj.py) sets bit (A >> 2) of fd2cov_bitmap for the return address A of
that call when A >> 2 < COV_BITS. The call sites are found here by disassembling the very EXE
that ran (capstone): for every code symbol of the map, the first `call __PRO` inside its body
(up to the next code symbol). A function's bit is that of its own return address, so a set bit
names exactly one function; the code below refuses a build in which two return addresses share
a bit, a game function (fd2_*, main) has no call site, a call site lies beyond the bitmap, or a
set bit belongs to no call site.

The game runs flat and unpaged under DOS/4GW (snapshot.py), so a return address is the physical
base of LE object 1 in the snapshot plus the call site's offset.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from capstone import CS_ARCH_X86, CS_MODE_32, Cs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "fd2_diff"))
import make_pro_obj  # noqa: E402
import snapshot as S  # noqa: E402

PRO = "__PRO"
BITMAP = "fd2cov_bitmap"
CODE_OBJECT = 1


def is_game_function(name: str) -> bool:
    return name.startswith("fd2_") or name == "main"


def is_coverage_map(map_text: str) -> bool:
    return any(m.group(3) == BITMAP for m in S.MAP_SYM.finditer(map_text))


@dataclass(frozen=True)
class Sites:
    ret: dict           # function name -> offset in object 1 of its __PRO call's return address
    bitmap: tuple       # (LE object, offset) of fd2cov_bitmap
    unprobed: tuple     # code symbols without a __PRO call (not compiled with -ep)


def call_sites(objects: list[S.LEObject], map_text: str) -> Sites:
    syms = {}
    for m in S.MAP_SYM.finditer(map_text):
        syms.setdefault((int(m.group(1), 16), int(m.group(2), 16)), m.group(3))
    code = sorted((off, name) for (obj, off), name in syms.items() if obj == CODE_OBJECT)
    by_name = {name: key for key, name in syms.items()}
    if PRO not in by_name or BITMAP not in by_name:
        raise ValueError("not a coverage build: the map has no %s / %s" % (PRO, BITMAP))
    pro_obj, pro = by_name[PRO]
    if pro_obj != CODE_OBJECT:
        raise ValueError("%s is not in LE object %d" % (PRO, CODE_OBJECT))
    obj = {o.number: o for o in objects}[CODE_OBJECT]
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    ret, unprobed = {}, []
    for i, (off, name) in enumerate(code):
        end = code[i + 1][0] if i + 1 < len(code) else len(obj.initial)
        site = None
        for insn in md.disasm(obj.initial[off:end], off):
            # a rel32 call within object 1 has no fixup, so the file bytes give its target
            if insn.mnemonic == "call" and insn.op_str.startswith("0x") \
                    and int(insn.op_str, 16) == pro:
                site = insn.address + insn.size
                break
        if site is None:
            unprobed.append(name)
        else:
            ret[name] = site
    missing = [n for n in unprobed if is_game_function(n)]
    if missing:
        raise ValueError("game functions without a __PRO call: %s" % ", ".join(missing[:10]))
    return Sites(ret, by_name[BITMAP], tuple(unprobed))


class CoverageReader:
    """Coverage of one coverage-build EXE; `locator` is the snapshot.Locator of the same run."""

    def __init__(self, objects: list[S.LEObject], map_text: str, locator: S.Locator):
        self.sites = call_sites(objects, map_text)
        self.locator = locator
        offsets = sorted(self.sites.ret.values())
        # two return addresses less than 4 bytes apart can share a bit at some base; read()
        # checks the actual bits of each snapshot
        for a, b in zip(offsets, offsets[1:]):
            if b - a < 4:
                raise ValueError("two __PRO return addresses 0x%X and 0x%X are closer than one "
                                 "bitmap bit" % (a, b))

    def read(self, ram: bytes) -> list[str]:
        """Every function (game or not) entered so far, sorted."""
        base = self.locator.base(ram, CODE_OBJECT)
        bm_obj, bm_off = self.sites.bitmap
        bm = self.locator.base(ram, bm_obj) + bm_off
        bitmap = ram[bm:bm + make_pro_obj.BITMAP_BYTES]
        bit_of = {}
        for name, off in self.sites.ret.items():
            bit = (base + off) >> 2
            if bit >= make_pro_obj.COV_BITS:
                raise ValueError("%s returns at 0x%X, beyond the bitmap" % (name, base + off))
            if bit in bit_of:
                raise ValueError("%s and %s share bitmap bit %d" % (bit_of[bit], name, bit))
            bit_of[bit] = name
        entered = []
        for i, byte in enumerate(bitmap):
            if not byte:
                continue
            for k in range(8):
                if byte >> k & 1:
                    bit = i * 8 + k
                    if bit not in bit_of:
                        raise ValueError("bitmap bit %d (address 0x%X) is no call site"
                                         % (bit, bit * 4))
                    entered.append(bit_of[bit])
        return sorted(entered)
