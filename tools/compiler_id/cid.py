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
import build_fd2  # noqa: E402, F401  (compile.py, datalay.py and others take it from here)
import shared_cache  # noqa: E402

import omf  # noqa: E402

MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
MD.detail = True

FUNC_LINE = re.compile(r"^([0-9a-f]{8}) \| (0x[0-9a-f]+) \| .*?(\w+)\((?:[^()]|\([^()]*\))*\)\s*$")


class Code:
    """One function's machine code. code: the bytes; base: the address of code[0]; fix: offsets
    (relative to code[0]) of 4-byte fields a fixup fills; chk: the address the stack probe call
    goes to, or the set of offsets of CALL instructions whose fixup names __CHK.

    A function laid out in several stretches (omf.pieces, Original.pieces) has them one after
    another in code, the one that holds the entry first; parts is [(offset in code, address of
    that stretch)]. Instructions are decoded stretch by stretch at their own addresses; off()
    and addr() convert between an address and its place in code, which is the order the
    signatures compare positions by."""

    def __init__(self, code: bytes, base: int, fix, chk_addr=None, chk_calls=(), parts=None):
        self.code, self.base, self.fix = bytes(code), base, sorted(fix)
        self.chk_addr, self.chk_calls = chk_addr, set(chk_calls)
        self.parts = sorted(parts) if parts else [(0, base)]
        if self.parts[0] != (0, base):
            raise ValueError("the first stretch of a function's code starts at its base")
        self._ins = None

    def spans(self):
        """[(offset in code, end offset, address)] of the stretches."""
        ends = [o for o, _ in self.parts[1:]] + [len(self.code)]
        return [(o, e, a) for (o, a), e in zip(self.parts, ends)]

    def off(self, address: int):
        """The offset in code of an address inside one of the stretches; None outside them."""
        for o, e, a in self.spans():
            if a <= address < a + e - o:
                return o + address - a
        return None

    def addr(self, offset: int) -> int:
        """The address of the byte at an offset in code."""
        for o, e, a in self.spans():
            if o <= offset < e:
                return a + offset - o
        raise ValueError("offset %#x is outside the code" % offset)

    def _decode(self, code: bytes):
        out, whole = [], True
        for o, e, a in self.spans():
            ins = list(MD.disasm(code[o:e], a))
            whole &= sum(i.size for i in ins) == e - o
            out += ins
        return out, whole

    def insns(self):
        if self._ins is None:
            self._ins, whole = self._decode(self.code)
            if not whole:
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
        for i in self._decode(self.masked())[0]:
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
        return self.off(i.address) in self.chk_calls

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
        """(address, size) of the stretch of code a call to the function starts in: the
        snapshot's body size, cut at the next function's entry (a body with stretches elsewhere
        is longer than the gap to the next entry: pieces() has them), and continued into the
        following piece while the stretch does not end in RET or JMP and that piece starts right
        after it (the snapshot splits a compiled function in two where another function enters it
        after its first instruction). It is not continued into a function that opens with its own
        stack probe: that is another compiled function, which the compiler put there because this
        one ends by calling it, and an object ends this one at its symbol too (omf.pieces)."""
        a, sz = self._piece(name)
        by_addr = self._by_addr()
        while True:
            last = None
            for last in MD.disasm(bytes(self.img.img[a:a + sz]), a):
                pass
            if last is None or last.address + last.size != a + sz or last.mnemonic in ("ret", "retf", "jmp", "iretd"):
                return a, sz
            nxt = by_addr.get(a + sz)
            if nxt is None or self.opens_with_probe(a + sz):
                return a, sz
            sz += self._piece(nxt)[1]

    def opens_with_probe(self, a: int) -> bool:
        """Whether PUSH n / CALL __CHK is at address a."""
        i = list(MD.disasm(bytes(self.img.img[a:a + 10]), a, 2))
        return (len(i) == 2 and i[0].mnemonic == "push" and i[0].operands[0].type == x86.X86_OP_IMM
                and i[1].mnemonic == "call" and i[1].operands[0].type == x86.X86_OP_IMM
                and i[1].operands[0].imm == self.chk)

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

    def _owned(self, a: int) -> bool:
        """Whether address a lies in the stretch some snapshot function starts with."""
        k = bisect.bisect_right(self.entries, a) - 1
        if k < 0:
            return False
        e = self.entries[k]
        return a < e + self._piece(self._by_addr()[e])[1]

    def elsewhere(self, name):
        """[(address, size)], ascending: the stretches of a game function's code that lie away
        from its entry (a compiler may lay a loop out behind the end of another function). The
        snapshot gives a body's total size and not its ranges, and the size of such a stretch
        is not always in its own function's (the loop of fd2_play_palette_fade_to_black is in
        the body size of the function that runs on into it), so they are found from the code:
        the instructions control flow from the entry reaches (omf.reach: relative jumps are
        followed, calls are not, and flow that arrives at another function's entry stops)
        outside the stretch every snapshot function starts with. Two functions reaching the
        same such instruction is an error. [] for a function that is not a game function."""
        if not hasattr(self, "_elsewhere"):
            self._elsewhere = {}
            claimed = {}
            entries = set(self.entries)
            for n in self.game_functions():
                a = self.funcs[n][0]
                o = self.img.obj_of(a)
                ins, _tables, _blind = omf.reach(
                    lambda x: bytes(self.img.img[x:x + 15]), o["base_addr"], o["base_addr"] + o["virt_size"],
                    a, entries - {a}, lambda x: x in self.img.fix, self._table)
                out = []
                for at in sorted(ins):
                    if self._owned(at):
                        continue
                    if claimed.setdefault(at, n) != n:
                        raise SystemExit("%#x lies in no function's first stretch and is reached from "
                                         "both %s and %s" % (at, claimed[at], n))
                    if out and out[-1][0] + out[-1][1] == at:
                        out[-1] = (out[-1][0], out[-1][1] + ins[at])
                    else:
                        out.append((at, ins[at]))
                self._elsewhere[n] = out
        return self._elsewhere.get(name, [])

    def _table(self, i):
        """omf.reach's table() for the original: the run of fixup sites from the displacement of
        JMP [disp32 + r*4] whose values are addresses in the same object."""
        m = i.operands[0].mem
        o = self.img.obj_of(i.address)
        if i.operands[0].type != x86.X86_OP_MEM or m.base != 0 or m.scale != 4:
            return None, []
        first = t = m.disp & 0xFFFFFFFF
        targets = []
        while t in self.img.fix and self.img.obj_of(self.img.fix[t]) is o:
            targets.append(self.img.fix[t])
            t += 4
        return (first if self.img.obj_of(first) is o else None), targets

    def pieces(self, name):
        """[(address, size)] of the function's code: extent() first, then its stretches
        elsewhere(), ascending."""
        return [self.extent(name)] + self.elsewhere(name)

    def holds(self, name, address: int) -> bool:
        return any(a <= address < a + sz for a, sz in self.pieces(name))

    def code(self, name) -> Code:
        code, fix, parts = bytearray(), [], []
        for a, sz in self.pieces(name):
            lo = bisect.bisect_left(self.fixes, a)
            hi = bisect.bisect_left(self.fixes, a + sz)
            fix += [len(code) + f - a for f in self.fixes[lo:hi]]
            parts.append((len(code), a))
            code += self.img.img[a:a + sz]
        return Code(code, parts[0][1], fix, chk_addr=self.chk, parts=parts)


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
    """{C name: Code} for every game function of an object's _TEXT segment: the stretches
    omf.pieces gives it, at their offsets in the segment."""
    o = omf.parse(path)
    out = {}
    if not o.has_seg("_TEXT"):
        return out
    for public, stretches in omf.pieces(o).items():
        name = plain_name(public)
        if name is not None:
            try:
                out[name] = object_code(o, stretches)
            except ValueError as e:
                raise SystemExit("%s: %s: %s" % (path, public, e))
    return out


def object_code(o, stretches, seg: str = "_TEXT") -> Code:
    """The Code of the stretches [(offset, end)] of an object's code segment, the first one
    first. A fixup that is not 4 bytes wide raises ValueError."""
    si = o.seg_index(seg)
    data = o.segs[si].data
    fx = sorted((f.off, f) for f in o.fixups if f.seg == si)
    code, fix, chk, parts = bytearray(), [], set(), []
    for lo, hi in stretches:
        for off, f in fx:
            if lo <= off < hi:
                if f.width != 4:
                    raise ValueError("a fixup at %#x is not 4 bytes wide" % off)
                fix.append(len(code) + off - lo)
                if f.kind == "ext" and f.target == "__CHK":
                    chk.add(len(code) + off - 1 - lo)
        parts.append((len(code), lo))
        code += data[lo:hi]
    return Code(code, parts[0][1], fix, chk_calls=chk, parts=parts)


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
       test and closed by a backward unconditional JMP.
    Forward, backward and "next" are places in the function's code (Code.off), so a loop laid
    out in another stretch than the JMP that enters it counts like any other."""
    ins, jumps = _rel_jumps(c)
    at = [c.off(i.address) for i in ins]
    back_jmp, back_jcc = {}, {}
    for k, i, t in jumps:
        t = c.off(t)
        if t is not None and t <= at[k]:
            (back_jmp if i.mnemonic == "jmp" else back_jcc).setdefault(t, []).append(at[k])
    p, q, loose = [], [], []
    for k, i, t in jumps:
        t = c.off(t)
        if i.mnemonic != "jmp" or t is None or not at[k] < t or k + 1 >= len(ins):
            continue
        nxt = at[k + 1]
        if t == nxt:
            continue
        straight = not any(ins[j].mnemonic.startswith(("j", "call", "loop", "ret"))
                           for j in range(k + 1, len(ins)) if at[j] < t)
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
