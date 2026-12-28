"""frames.py -- the call chain a snapshot was taken in, read from the game's stack in its guest RAM:
which functions were active, outermost first, and the stack arguments each was called with.

A snapshot holds RAM only, no registers, so the chain is rebuilt from return addresses. A dword
of the stack [stack_low, stack_top) is a candidate when it points into the code object right after
a CALL instruction. The stack also keeps stale return addresses below the live frames (left by
deeper calls that already returned), so candidates are linked, not just listed: the chain starts
at the highest candidate and each next frame is the highest candidate below the current one that
lies in the function the current CALL calls (its entry is the CALL's direct target). An indirect
CALL cannot be checked against its target, so the chain ends there; it also ends when no candidate
below lies in the called function. Every frame of the chain is thereby a CALL whose callee is the
function of the next frame. A snapshot has no ESP, so where the live frames end is not known: a
frame that already returned still links when its slot was not overwritten since and it lies in
the called function (typically the call the running function made last, or a deeper call of the
same function). The outer frames down to the loop the game rests in are normally live (only an old
return address left in an uninitialized local of a live frame could link instead); the deepest ones
may be such leftovers. A spec's checks name functions the game rests in, never the deepest ones.

The game's functions take their arguments on the stack (rebuild_info/equivalence/watcom_abi.md):
argument i of a frame's callee is the dword at slot + 4 + 4*i, as the CALL pushed it (a callee may
in principle overwrite its own arguments; the value is what the slot holds in the snapshot).
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

import capstone

# CALL encodings that end right before a return address: E8 rel32 (5), and FF /2 with its ModRM
# forms: 2 bytes (register, [reg]), 3 ([reg+disp8], [SIB]), 4 ([SIB+disp8], e.g. FF 54 24 08 =
# CALL [ESP+8]), 6 ([disp32], [reg+disp32]) or 7 ([SIB+disp32])
CALL_SIZES = (5, 2, 3, 4, 6, 7)


@dataclass(frozen=True)
class Frame:
    slot: int           # linear address of the return address on the stack
    ret: int            # the return address (linear)
    caller: str         # the function the return address lies in
    target: int | None  # linear entry the CALL before ret calls (None: indirect)
    callee: str | None  # the function at target


def _md() -> capstone.Cs:
    return capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)


def call_before(ram: bytes, ret: int, md=None):
    """(True, direct target or None) when the instruction ending at ret is a CALL, else (False,
    None)."""
    md = md or _md()
    for k in CALL_SIZES:
        if ret - k < 0:
            continue
        ins = next(md.disasm(ram[ret - k:ret], ret - k), None)
        if ins is not None and ins.size == k and ins.mnemonic == "call":
            return True, (int(ins.op_str, 16) if ins.op_str.startswith("0x") else None)
    return False, None


def chain(ram: bytes, layout, syms, lo: int, hi: int) -> list:
    """The validated call chain of a snapshot, outermost first. layout: tools/emu/layout.py
    Layout of the snapshot; syms: tools/emu/symbols.py Symbols of its EXE; [lo, hi): the stack."""
    code = next(o for o in layout.objects if o.number == 1)
    cb, ce = code.runtime_base, code.runtime_base + code.size
    md = _md()

    def fn_at(lin):
        st = layout.to_static(lin)
        if st is None or st[0] != 1:
            return None
        f = syms.function(st[1])
        return None if f is None else (f[0], layout.to_linear(syms.functions[f[0]]))
    cands = []
    for a in range((hi - 4) & ~3, ((lo + 3) & ~3) - 1, -4):
        v = struct.unpack_from("<I", ram, a)[0]
        if not cb <= v < ce:
            continue
        is_call, target = call_before(ram, v, md)
        f = fn_at(v)
        if is_call and f is not None:
            cands.append((a, v, f, target))
    out = []
    if not cands:
        return out
    k = 0
    while True:
        a, v, f, target = cands[k]
        callee = fn_at(target) if target is not None else None
        out.append(Frame(a, v, f[0], target, callee[0] if callee else None))
        if target is None:
            break
        nxt = next((j for j in range(k + 1, len(cands)) if cands[j][2][1] == target), None)
        if nxt is None:
            break
        k = nxt
    return out


def innermost(frames: list, function: str):
    """The innermost frame that called `function` (the frame whose callee it is), or None."""
    for fr in reversed(frames):
        if fr.callee == function:
            return fr
    return None


def on_stack(frames: list) -> list:
    """The functions active in the chain, outermost first: each frame's caller, then the last
    frame's callee (the function running when the snapshot was taken, or a deeper one)."""
    if not frames:
        return []
    out = [fr.caller for fr in frames]
    if frames[-1].callee:
        out.append(frames[-1].callee)
    return out


def arg(ram: bytes, frame: Frame, i: int) -> int:
    """Stack argument i of the call a frame made."""
    return struct.unpack_from("<I", ram, frame.slot + 4 + 4 * i)[0]
