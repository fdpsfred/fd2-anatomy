"""Shared facts for tools/compiler_id/: the original's game functions, the functions of a compiled
object, the normalised instruction sequence both are compared by, and the instruction-level
signatures counted on either side.

Nothing here is hard-coded from the knowledge base: the original's function list and __CHK come
from ghidra_snapshot/functions.txt, its bytes and fixups from the real FD2.LE.
"""
from __future__ import annotations

import bisect
import re
import sys
from pathlib import Path

import capstone
from capstone import x86

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
WORK = REPO / "workspace" / "compiler_id"
for _d in ("asm_align", "fd2_build", "shared_cache", "dosbox_slots"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import asm_align as AA  # noqa: E402
import build_fd2  # noqa: E402
import shared_cache  # noqa: E402

import omf  # noqa: E402

MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
MD.detail = True

FUNC_LINE = re.compile(r"^([0-9a-f]{8}) \| (0x[0-9a-f]+) \| .*?(\w+)\((?:[^()]|\([^()]*\))*\)\s*$")


class Code:
    """One function's machine code. code: the bytes; base: the address of code[0]; fix: offsets
    (relative to code[0]) of 4-byte fields a fixup fills; chk: the address the stack probe call
    goes to, or the set of offsets of CALL instructions whose fixup names __CHK."""

    def __init__(self, code: bytes, base: int, fix, chk_addr=None, chk_calls=()):
        self.code, self.base, self.fix = bytes(code), base, sorted(fix)
        self.chk_addr, self.chk_calls = chk_addr, set(chk_calls)
        self._ins = None

    def insns(self):
        if self._ins is None:
            self._ins = list(MD.disasm(self.code, self.base))
            if sum(i.size for i in self._ins) != len(self.code):
                self._ins_incomplete = True
        return self._ins

    def decoded_all(self) -> bool:
        self.insns()
        return not getattr(self, "_ins_incomplete", False)

    def masked(self) -> bytes:
        b = bytearray(self.code)
        for o in self.fix:
            b[o:o + 4] = b"\0\0\0\0"
        return bytes(b)

    def norm(self):
        """Instruction texts that do not depend on where things were linked: fixup fields are
        zeroed, jumps and calls keep only their mnemonic."""
        out = []
        for i in MD.disasm(self.masked(), self.base):
            mn = i.mnemonic
            if mn.startswith("j") or mn == "call" or mn.startswith("loop"):
                out.append(mn)
            else:
                out.append((mn + " " + i.op_str).strip())
        return out

    def is_chk_call(self, i) -> bool:
        if i.mnemonic != "call" or i.operands[0].type != x86.X86_OP_IMM:
            return False
        if self.chk_addr is not None:
            return i.operands[0].imm == self.chk_addr
        return i.address - self.base in self.chk_calls

    def probe(self):
        """n of the opening PUSH n / CALL __CHK, or None when the function does not open so."""
        ins = self.insns()
        if len(ins) < 2 or ins[0].mnemonic != "push" or ins[0].operands[0].type != x86.X86_OP_IMM:
            return None
        return ins[0].operands[0].imm if self.is_chk_call(ins[1]) else None


class Original:
    """The original FD2.LE with the function list of the Ghidra snapshot."""

    def __init__(self, le: Path = None, functions: Path = None):
        self.img = AA.Image(le or shared_cache.game_dir() / "FD2.LE")
        self.funcs = {}             # name -> (address, body size)
        entries = []
        path = functions or REPO / "ghidra_snapshot" / "functions.txt"
        for ln in path.read_text(encoding="utf-8").splitlines():
            m = FUNC_LINE.match(ln)
            if m:
                self.funcs[m.group(3)] = (int(m.group(1), 16), int(m.group(2), 16))
                entries.append(int(m.group(1), 16))
        self.entries = sorted(entries)
        if "__CHK" not in self.funcs:
            raise SystemExit("ghidra_snapshot/functions.txt has no __CHK")
        self.chk = self.funcs["__CHK"][0]
        self.fixes = sorted(self.img.fix)

    def game_functions(self):
        return sorted((n for n in self.funcs if AA.is_game_function(n)), key=lambda n: self.funcs[n][0])

    def extent(self, name):
        """(address, size) of the code a call to the function runs through: the snapshot's body
        size, cut at the next function's entry (a body with pieces elsewhere is longer than the
        gap to the next entry), and continued into the following function while the piece does
        not end in RET or JMP and that function starts right after it (the snapshot splits a
        compiled function in two where another function enters it after its first instruction)."""
        a, sz = self._piece(name)
        by_addr = self._by_addr()
        while True:
            last = None
            for last in MD.disasm(bytes(self.img.img[a:a + sz]), a):
                pass
            if last is None or last.address + last.size != a + sz or last.mnemonic in ("ret", "retf", "jmp", "iretd"):
                return a, sz
            nxt = by_addr.get(a + sz)
            if nxt is None:
                return a, sz
            sz += self._piece(nxt)[1]

    def _by_addr(self):
        if not hasattr(self, "_addr_names"):
            self._addr_names = {a: n for n, (a, _) in self.funcs.items()}
        return self._addr_names

    def _piece(self, name):
        a, sz = self.funcs[name]
        k = bisect.bisect_right(self.entries, a)
        o = self.img.obj_of(a)
        nxt = self.entries[k] if k < len(self.entries) else o["base_addr"] + o["virt_size"]
        return a, min(sz, nxt - a)

    def code(self, name) -> Code:
        a, sz = self.extent(name)
        lo = bisect.bisect_left(self.fixes, a)
        hi = bisect.bisect_left(self.fixes, a + sz)
        return Code(self.img.img[a:a + sz], a, [f - a for f in self.fixes[lo:hi]], chk_addr=self.chk)


LABEL_LINE = re.compile(r"^([0-9a-f]{8}) \| \w+ \| \w+ \| \w+ \| (?:Global::)?(\w+)\s*$")


def labels(path: Path = None) -> dict:
    """{address: first label listed there} of the Ghidra snapshot's labels in the loaded image
    (overlay-space labels, whose address carries a space prefix, do not match)."""
    out = {}
    path = path or REPO / "ghidra_snapshot" / "labels.txt"
    for ln in path.read_text(encoding="utf-8").splitlines():
        m = LABEL_LINE.match(ln)
        if m:
            out.setdefault(int(m.group(1), 16), m.group(2))
    return out


def plain_name(public: str):
    """The C name inside a public symbol: 'fd2_x' (WCC386, -3s) or 'W?fd2_x$n(...)...' (WPP386).
    None for a symbol that is not a game function."""
    if public.startswith("W?"):
        m = re.match(r"W\?(\w+)\$", public)
        name = m.group(1) if m else None
    else:
        name = public
    return name if name and AA.is_game_function(name) else None


def object_functions(path) -> dict:
    """{C name: Code} for every game function of an object's _TEXT segment."""
    o = omf.parse(path)
    out = {}
    if not o.has_seg("_TEXT"):
        return out
    si = o.seg_index("_TEXT")
    seg = o.segs[si]
    fx = sorted((f.off, f) for f in o.fixups if f.seg == si)
    for public, (lo, hi) in omf.functions(o).items():
        name = plain_name(public)
        if name is None:
            continue
        inside = [f for off, f in fx if lo <= off < hi]
        if any(f.width != 4 for f in inside):
            raise SystemExit("%s: %s has a fixup that is not 4 bytes wide" % (path, public))
        chk = {f.off - 1 - lo for f in inside if f.kind == "ext" and f.target == "__CHK"}
        out[name] = Code(seg.data[lo:hi], 0, [f.off - lo for f in inside], chk_calls=chk)
    return out


# ---------------------------------------------------------------- signatures

def lcs_len(a, b) -> int:
    """Length of the longest common subsequence (bit-parallel; exact)."""
    if not a or not b:
        return 0
    masks = {}
    for k, s in enumerate(a):
        masks[s] = masks.get(s, 0) | (1 << k)
    full = (1 << len(a)) - 1
    v = full
    for s in b:
        u = v & masks.get(s, 0)
        v = ((v + u) | (v - u)) & full
    return len(a) - bin(v).count("1")


def distance(a, b) -> int:
    """Instructions to delete plus instructions to insert to turn sequence a into b."""
    return len(a) + len(b) - 2 * lcs_len(a, b)


def _rel_jumps(c: Code):
    ins = c.insns()
    out = []
    for k, i in enumerate(ins):
        if i.mnemonic.startswith("j") and i.operands and i.operands[0].type == x86.X86_OP_IMM:
            out.append((k, i, i.operands[0].imm))
    return ins, out


def loop_heads(c: Code):
    """(P, C, J): indices of the forward JMP that enters each loop of a layout.
    P, a top-tested loop with the step before the test:  JMP T; L: step; T: test; Jcc exit; body; JMP L
       a forward JMP whose next instruction L is the target of a later backward unconditional
       JMP located after the first JMP's target T, with no jump or call between L and T (what
       lies between them is the step, not the body: WCC386 -ox lays a bottom-tested loop out as
       JMP T; L: body; step; T: test; Jcc exit; JMP L, which differs only in that).
    C, a bottom-tested loop entered by a jump to the test:  JMP T; L: body; step; T: test; Jcc L
       a forward JMP whose next instruction L is the target of a backward conditional jump
       located at or after T.
    J, P without the condition on what lies between L and T: any loop entered by a jump to its
       test and closed by a backward unconditional JMP."""
    ins, jumps = _rel_jumps(c)
    end = c.base + len(c.code)
    back_jmp, back_jcc = {}, {}
    for k, i, t in jumps:
        if c.base <= t <= i.address:
            (back_jmp if i.mnemonic == "jmp" else back_jcc).setdefault(t, []).append(i.address)
    p, q, loose = [], [], []
    for k, i, t in jumps:
        if i.mnemonic != "jmp" or not (i.address < t < end) or k + 1 >= len(ins):
            continue
        nxt = ins[k + 1].address
        if t == nxt:
            continue
        straight = not any(x.mnemonic.startswith(("j", "call", "loop", "ret"))
                           for x in ins[k + 1:] if x.address < t)
        if any(a > t for a in back_jmp.get(nxt, [])):
            loose.append(k)
            if straight:
                p.append(k)
        if any(a >= t for a in back_jcc.get(nxt, [])):
            q.append(k)
    return p, q, loose


def loops(c: Code):
    """(number of P loops, number of C loops) of loop_heads()."""
    p, q, _ = loop_heads(c)
    return len(p), len(q)


def byte_compares(c: Code):
    """(N, W, Z).
    N, narrow: CMP byte ptr [mem], imm with imm != 0
    W, wide:   MOVZX r32, byte ptr [mem] ; CMP that r32, imm with imm != 0
    Z:         MOVZX r32, byte ptr [mem] ; TEST that r32, that r32"""
    ins = c.insns()
    n = w = z = 0
    for k, i in enumerate(ins):
        ops = i.operands
        if i.mnemonic == "cmp" and ops[0].type == x86.X86_OP_MEM and ops[0].size == 1 \
                and ops[1].type == x86.X86_OP_IMM and ops[1].imm != 0:
            n += 1
        if i.mnemonic == "movzx" and ops[1].type == x86.X86_OP_MEM and ops[1].size == 1 \
                and ops[0].size == 4 and k + 1 < len(ins):
            j = ins[k + 1]
            jo = j.operands
            if j.mnemonic == "cmp" and jo[0].type == x86.X86_OP_REG and jo[0].reg == ops[0].reg \
                    and jo[1].type == x86.X86_OP_IMM and jo[1].imm != 0:
                w += 1
            if j.mnemonic == "test" and jo[0].type == x86.X86_OP_REG and jo[0].reg == ops[0].reg \
                    and jo[1].type == x86.X86_OP_REG and jo[1].reg == ops[0].reg:
                z += 1
    return n, w, z
