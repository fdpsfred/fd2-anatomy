"""The kinds of instruction-level difference between WCC386 and WPP386 output, as detectors.

Each detector was named by a judge reading the hunks of `diffcat.py hunks`; it takes a cid.Code
and returns the indices of the instructions it fires on. DETECTORS maps a name to
(side, function, description): side is the compiler whose output shows the pattern ('WPP386',
'WCC386'), as observed on this source.
"""
from __future__ import annotations

from capstone import x86

import cid

REACH = 2       # a hunk also counts as explained when a detector fires this close after its end

DETECTORS = {}


def detector(name, side, doc):
    def wrap(fn):
        DETECTORS[name] = (side, fn, doc)
        return fn
    return wrap


def fire(c: cid.Code) -> dict:
    return {name: fn(c) for name, (_side, fn, _doc) in DETECTORS.items()}


def _mem(op, size):
    return op.type == x86.X86_OP_MEM and op.size == size


def _reg(op, size=None):
    return op.type == x86.X86_OP_REG and (size is None or op.size == size)


def _imm(op):
    return op.type == x86.X86_OP_IMM


def _same_reg(a, b):
    return _reg(a) and _reg(b) and a.reg == b.reg


def _low8(ins, wide, narrow):
    """narrow is the low byte register of the 32-bit register wide."""
    return _reg(narrow, 1) and ins.reg_name(narrow.reg) in ("al", "bl", "cl", "dl") \
        and ins.reg_name(wide.reg)[1] == ins.reg_name(narrow.reg)[0]


def _pairs(c):
    ins = c.insns()
    for k in range(len(ins) - 1):
        yield k, ins[k], ins[k + 1]


def _widen_then(c, src_size, ext, second):
    """MOVZX/MOVSX r32, <src_size> mem ; then `second(first insn, next insn)`."""
    out = []
    for k, i, j in _pairs(c):
        o = i.operands
        if i.mnemonic == ext and _reg(o[0], 4) and _mem(o[1], src_size) and second(i, j):
            out.append(k)
    return out


def _cmp_imm(nonzero):
    def f(i, j):
        o = j.operands
        return j.mnemonic == "cmp" and _same_reg(o[0], i.operands[0]) and _imm(o[1]) and (o[1].imm != 0) == nonzero
    return f


def _test_self(i, j):
    o = j.operands
    return j.mnemonic == "test" and _same_reg(o[0], i.operands[0]) and _same_reg(o[1], i.operands[0])


def _test_low_imm(i, j):
    o = j.operands
    return j.mnemonic == "test" and _imm(o[1]) and _low8(j, i.operands[0], o[0])


def _single(c, pred):
    return [k for k, i in enumerate(c.insns()) if pred(i, i.operands)]


@detector("loop_step_before_test", "WPP386",
          "JMP T; L: step; T: test; Jcc exit; body; JMP L (cid.loops P)")
def loop_p(c):
    return _loop_heads(c, 0)


@detector("loop_closed_by_backward_jmp", "WPP386",
          "JMP T; L: ...; T: test; ...; JMP L, whatever lies between L and T (cid.loop_heads J)")
def loop_j(c):
    return _loop_heads(c, 2)


@detector("loop_jump_to_bottom_test", "both",
          "JMP T; L: body; step; T: test; Jcc L (cid.loops C)")
def loop_c(c):
    return _loop_heads(c, 1)


def _loop_heads(c, which):
    return cid.loop_heads(c)[which]


@detector("byte_mem_cmp_imm_wide", "WPP386", "MOVZX r32, byte [mem]; CMP r32, imm (imm != 0)")
def byte_w(c):
    return _widen_then(c, 1, "movzx", _cmp_imm(True))


@detector("byte_mem_test_zero_wide", "WPP386", "MOVZX r32, byte [mem]; TEST r32, r32")
def byte_z(c):
    return _widen_then(c, 1, "movzx", _test_self)


@detector("byte_mem_cmp_imm_narrow", "WCC386", "CMP byte [mem], imm (imm != 0)")
def byte_n(c):
    return _single(c, lambda i, o: i.mnemonic == "cmp" and _mem(o[0], 1) and _imm(o[1]) and o[1].imm != 0)


@detector("byte_mem_cmp_zero_narrow", "both", "CMP byte [mem], 0")
def byte_n0(c):
    return _single(c, lambda i, o: i.mnemonic == "cmp" and _mem(o[0], 1) and _imm(o[1]) and o[1].imm == 0)


@detector("sbyte_mem_test_zero_wide", "WPP386", "MOVSX r32, byte [mem]; TEST r32, r32")
def sbyte_z(c):
    return _widen_then(c, 1, "movsx", _test_self)


@detector("word_mem_cmp_imm_wide", "WPP386", "MOVZX r32, word [mem]; CMP r32, imm (imm != 0)")
def word_w(c):
    return _widen_then(c, 2, "movzx", _cmp_imm(True))


@detector("word_mem_test_zero_wide", "WPP386", "MOVZX r32, word [mem]; TEST r32, r32")
def word_z(c):
    return _widen_then(c, 2, "movzx", _test_self)


@detector("word_mem_cmp_imm_narrow", "WCC386", "CMP word [mem], imm (any imm)")
def word_n(c):
    return _single(c, lambda i, o: i.mnemonic == "cmp" and _mem(o[0], 2) and _imm(o[1]))


@detector("byte_mem_test_mask_wide", "WPP386", "MOVZX r32, byte [mem]; TEST its low byte, imm")
def mask_w(c):
    return _widen_then(c, 1, "movzx", _test_low_imm)


@detector("byte_mem_test_mask_narrow", "WCC386", "TEST byte [mem], imm")
def mask_n(c):
    return _single(c, lambda i, o: i.mnemonic == "test" and _mem(o[0], 1) and _imm(o[1]))


@detector("reg8_test_zero_wide", "WPP386", "MOVZX r32, r8; TEST r32, r32")
def reg8_z(c):
    out = []
    for k, i, j in _pairs(c):
        o = i.operands
        if i.mnemonic == "movzx" and _reg(o[0], 4) and _reg(o[1], 1) and _test_self(i, j):
            out.append(k)
    return out


@detector("reg8_test_zero_narrow", "both", "TEST r8, r8 (same register)")
def reg8_n(c):
    return _single(c, lambda i, o: i.mnemonic == "test" and _reg(o[0], 1) and _same_reg(o[0], o[1]))


@detector("const_via_byte_reg", "WPP386", "MOV r8, imm; MOVZX r32, the same r8")
def const_byte(c):
    out = []
    for k, i, j in _pairs(c):
        o, p = i.operands, j.operands
        if i.mnemonic == "mov" and _reg(o[0], 1) and _imm(o[1]) and j.mnemonic == "movzx" \
                and _reg(p[0], 4) and _same_reg(p[1], o[0]):
            out.append(k)
    return out
