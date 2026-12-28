"""Tests for the block-coverage build (blockcov.py).

    python tools/wgd/test_blockcov.py [-k UnitHandler|UnitStarts|FlatModule|BuildChecks|UnitChanged|Live]

Every run builds the reference and the coverage build afresh (blockcov.build(), needs DOSBox-X and
Watcom). Live also runs a short case (the CH01 battle-start save, load and one Esc) on the
coverage build into an emptied workspace/wgd/test_blockcov/; nothing is assumed to exist there.
FlatModule reads a build of HEAD whose ail/dllload.c is compiled for the flat memory model (the
variant build of tools/code_compare/test_code_compare.py, kept in the shared cache): data in the
code segment, in a game function's window.

What the tool produces is checked against data it does not use where there is such data: the
init routine and the handler are the very assembled machine code, run under the Unicorn
emulator (a flat GDT, the DPMI exception frame, int 31h answered by a hook) over the reference
build's real _TEXT bytes; the start table and the start bitmap are read back from the linked
EXE; the start rules are checked against code_compare's own walk and the jump-table bytes of
the image; the blocks an instruction belongs to are checked against the definition of a basic
block, the fingerprints against code_compare's own comparison, and the report of the changed
blocks against the planted bytes of a live snapshot. Every check of build(), read_run() and
changed_blocks() is shown to reject an injected error.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import shutil
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

from unicorn import UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_32, Uc
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_CX, UC_X86_REG_DS, UC_X86_REG_EAX,
                               UC_X86_REG_EDX, UC_X86_REG_EFLAGS, UC_X86_REG_EIP,
                               UC_X86_REG_ES, UC_X86_REG_ESP, UC_X86_REG_GDTR, UC_X86_REG_SS)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import blockcov as B  # noqa: E402
import snapshot as S  # noqa: E402
import wgd  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_blockcov"
CASE = "live"
BUILT = {}


def setUpModule():
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = B.build()
    assert rc == 0, out.getvalue()[-2000:]
    BUILT["R"] = B.CC.Build(B.REF_EXE, B.REF_MAP)
    BUILT["C"] = B.CC.Build(B.EXE, B.MAP)
    BUILT["starts"] = B.block_starts(BUILT["R"])
    BUILT["plan"] = B.plan(BUILT["starts"])
    BUILT["info"] = B.load_info()


def fresh(which) -> B.CC.Build:
    """A Build of the same files (BUILT's name for one, or a Build) whose image and fixups a
    test may change."""
    b = copy.copy(BUILT[which] if isinstance(which, str) else which)
    b.image = copy.copy(b.image)
    b.image.img = bytearray(b.image.img)
    b.fix = dict(b.fix)
    b.fix_sorted = sorted(b.fix)
    b.cache = {}
    return b


# --- Unicorn: the assembled init routine and handler -----------------------------------------

CODE_SEL, DATA_SEL, OTHER_SEL = 0x08, 0x10, 0x18
GDT = 0x1000
COVT = 0x080000               # where the emulation loads COVT (above the game code)
OLD_HANDLER = 0x7000          # the previous exception-3 handler (OTHER_SEL:OLD_HANDLER)
HOST_RET = 0x6000             # where the handler's RETF returns to (the DPMI host)
INIT_RET = 0x6100             # where the init routine's RET returns to
STACK = 0x070000
MEM = 0x200000


def descriptor(access: int) -> bytes:
    """A flat 4 GB descriptor (Intel SDM Vol. 3, 3.4.5): limit FFFFFh, G and D/B set."""
    return struct.pack("<HHBBBB", 0xFFFF, 0, 0, access, 0xCF, 0)


class Machine:
    """COVT of the real plan, linked at COVT, over the reference build's object-1 bytes."""

    def __init__(self, fail_0203: bool = False):
        p, lay = BUILT["plan"], BUILT["plan"]["lay"]
        R = BUILT["R"]
        self.lay, self.p = lay, p
        mu = Uc(UC_ARCH_X86, UC_MODE_32)
        mu.mem_map(0, MEM)
        gdt = bytes(8) + descriptor(0x9A) + descriptor(0x92) + descriptor(0x9A)
        mu.mem_write(GDT, gdt)
        mu.reg_write(UC_X86_REG_GDTR, (0, GDT, len(gdt) - 1, 0))
        mu.reg_write(UC_X86_REG_CS, CODE_SEL)
        for r in (UC_X86_REG_DS, UC_X86_REG_ES, UC_X86_REG_SS):
            mu.reg_write(r, DATA_SEL)
        # the game code as linked (object 1 of the reference build, flat at its linked address)
        self.code = bytes(R.image.img[R.code_lo:lay["base"] + lay["span"]])
        mu.mem_write(R.code_lo, self.code)
        head = bytearray(p["head"])
        for k, name in p["refs"]:                     # what wlink writes into the fields
            head[k:k + 4] = (COVT + lay[name]).to_bytes(4, "little")
        head[lay["BASE"]:lay["BASE"] + 4] = lay["base"].to_bytes(4, "little")
        mu.mem_write(COVT, bytes(head))
        mu.mem_write(OLD_HANDLER, b"\xf4")            # hlt: the emulation stops there
        self.mu, self.fail_0203, self.dpmi = mu, fail_0203, []
        mu.hook_add(UC_HOOK_INTR, self.int31)

    def int31(self, mu, intno, _):
        assert intno == 0x31, intno
        ax = mu.reg_read(UC_X86_REG_EAX) & 0xFFFF
        fl = mu.reg_read(UC_X86_REG_EFLAGS) & ~1
        if ax == 0x0202:
            mu.reg_write(UC_X86_REG_CX, OTHER_SEL)
            mu.reg_write(UC_X86_REG_EDX, OLD_HANDLER)
        elif ax == 0x0203:
            self.dpmi.append((mu.reg_read(UC_X86_REG_CX), mu.reg_read(UC_X86_REG_EDX)))
            if self.fail_0203:
                fl |= 1
        else:
            raise AssertionError("int 31h ax=%04X" % ax)
        mu.reg_write(UC_X86_REG_EFLAGS, fl)

    def u32(self, a):
        return int.from_bytes(self.mu.mem_read(a, 4), "little")

    def init(self):
        mu = self.mu
        mu.mem_write(STACK - 4, INIT_RET.to_bytes(4, "little"))
        mu.reg_write(UC_X86_REG_ESP, STACK - 4)
        mu.emu_start(COVT, INIT_RET, count=50_000_000)
        assert mu.reg_read(UC_X86_REG_ESP) == STACK, "init routine left the stack unbalanced"

    def trap(self, eip: int, cs: int = CODE_SEL) -> int:
        """Enter the handler on a DPMI exception frame for an INT 3 that left EIP = eip; -> where
        it went: HOST_RET (handled) or OLD_HANDLER (chained)."""
        mu = self.mu
        frame = struct.pack("<IIIIIIII", HOST_RET, CODE_SEL, 0, eip, cs, 0x202, STACK, DATA_SEL)
        sp = STACK - 0x100
        mu.mem_write(sp, frame)
        mu.reg_write(UC_X86_REG_ESP, sp)
        # DPMI enters the handler on the selector given to 0203h, with any DS
        mu.reg_write(UC_X86_REG_CS, CODE_SEL)
        mu.reg_write(UC_X86_REG_DS, OTHER_SEL)
        mu.emu_start(COVT + self.lay["handler"], HOST_RET, count=10_000)
        at = mu.reg_read(UC_X86_REG_EIP)
        if at == HOST_RET:
            self.frame_eip = self.u32(sp + 12)          # the frame's EIP slot
            assert mu.reg_read(UC_X86_REG_ESP) == sp + 8, "retf left the stack unbalanced"
            assert mu.reg_read(UC_X86_REG_CS) == CODE_SEL
        else:
            assert at == OLD_HANDLER + 1, hex(at)      # stopped past the hlt
            assert mu.reg_read(UC_X86_REG_CS) == OTHER_SEL
            assert mu.reg_read(UC_X86_REG_ESP) == sp, "the chained frame is not the original"
            return OLD_HANDLER
        return at

    def hit_bits(self) -> set:
        lay = self.lay
        bm = self.mu.mem_read(COVT + lay["HIT"], 4 * lay["hit_dwords"])
        return {8 * i + k for i, b in enumerate(bm) for k in range(8) if b >> k & 1}


class UnitHandler(unittest.TestCase):
    """The init routine and the handler, as assembled, under Unicorn."""

    def setUp(self):
        self.m = Machine()           # each test its own machine: the handler test changes it
        self.m.init()

    def test_init_plants_every_start_and_nothing_else(self):
        m, lay = self.m, self.m.lay
        base = lay["base"]
        starts = sorted(BUILT["starts"]["owners"])
        now = bytes(m.mu.mem_read(BUILT["R"].code_lo, len(m.code)))
        changed = {BUILT["R"].code_lo + i for i, (a, b) in enumerate(zip(m.code, now)) if a != b}
        orig = {a: m.code[a - BUILT["R"].code_lo] for a in starts}
        self.assertEqual(changed, {a for a in starts if orig[a] != 0xCC})
        self.assertTrue(all(now[a - BUILT["R"].code_lo] == 0xCC for a in starts))
        shadow = m.mu.mem_read(COVT + lay["SHADOW"], lay["span"])
        self.assertTrue(all(shadow[a - base] == orig[a] for a in starts))
        self.assertEqual(m.u32(COVT + lay["STATUS"]), B.PLANTED)
        self.assertEqual(m.dpmi, [(CODE_SEL, COVT + lay["handler"])])
        self.assertEqual(m.u32(COVT + lay["OLDOFF"]), OLD_HANDLER)
        self.assertEqual(m.u32(COVT + lay["OLDSEL"]) & 0xFFFF, OTHER_SEL)
        self.assertEqual(m.u32(COVT + lay["DSSEL"]) & 0xFFFF, DATA_SEL)
        self.assertEqual(m.hit_bits(), set())

    def test_handler(self):
        m, lay = self.m, self.m.lay
        base, R = lay["base"], BUILT["R"]
        starts = sorted(BUILT["starts"]["owners"])
        a = starts[len(starts) // 2]
        orig = m.code[a - R.code_lo]
        # a planted start: bit set, byte restored, EIP back on the start, returns to the host
        self.assertEqual(m.trap(a + 1), HOST_RET)
        self.assertEqual(m.frame_eip, a)
        self.assertEqual(m.mu.mem_read(a, 1)[0], orig)
        self.assertEqual(m.hit_bits(), {a - base})
        # the same start again (the byte is back, so an INT 3 there is a real one): chained
        m.mu.mem_write(a, b"\xcc")
        self.assertEqual(m.trap(a + 1), OLD_HANDLER)
        m.mu.mem_write(a, bytes([orig]))
        # inside the span but no start: chained, nothing written
        inner = next(x for x in range(a + 1, a + 64) if x not in BUILT["starts"]["owners"])
        before = bytes(m.mu.mem_read(inner, 1))
        self.assertEqual(m.trap(inner + 1), OLD_HANDLER)
        self.assertEqual(bytes(m.mu.mem_read(inner, 1)), before)
        # below and past the span, and another code selector: chained
        self.assertEqual(m.trap(base), OLD_HANDLER)
        self.assertEqual(m.trap(base + lay["span"] + 1), OLD_HANDLER)
        b = starts[len(starts) // 3]
        self.assertEqual(m.trap(b + 1, cs=OTHER_SEL), OLD_HANDLER)
        self.assertEqual(m.hit_bits(), {a - base})
        # the lowest and the highest start
        for x in (starts[0], starts[-1]):
            self.assertEqual(m.trap(x + 1), HOST_RET)
        self.assertEqual(m.hit_bits(), {a - base, 0, lay["span"] - 1})

    def test_dpmi_failure_plants_nothing(self):
        m = Machine(fail_0203=True)
        m.init()
        now = bytes(m.mu.mem_read(BUILT["R"].code_lo, len(m.code)))
        self.assertEqual(now, m.code)
        self.assertEqual(m.u32(COVT + m.lay["STATUS"]), 3)


# --- the starts, the .obj and the build checks -----------------------------------------------

class UnitStarts(unittest.TestCase):

    def assert_starts_within_walk(self, R, st) -> set:
        """Every walked instruction of a function is one code_compare walks for it (which also
        starts at every fixup target of the window); the instructions only code_compare walks
        start at an unreached target that is code, the CRT routine check_unreached allows. The
        other unreached targets are the data check_unreached allows: code_compare walks nothing
        there either. -> the unreached targets that are code"""
        extra, walked = set(), set()
        for fn in st["functions"]:
            _, order = B.function_blocks(R, fn)
            full = R.walk(fn)
            self.assertLessEqual(set(order), set(full), fn)
            extra |= set(full) - set(order)
            walked |= set(full)
        roots = {a for a, _, _ in st["unreached"]}
        reach = set()
        for a, fn, _ in st["unreached"]:
            reach |= set(R.walk_from(R.functions[fn][0], [a]))
        self.assertEqual(extra, reach & extra)
        self.assertFalse((roots - extra) & walked)
        return roots & extra

    def init_routines(self, R) -> dict:
        """{routine without a name: its fixup sites} the CRT's init and exit tables (XIB..XIE,
        YIB..YIE) refer to, from the map's segments and the fixup records alone."""
        segs = {n: (R.objs[o - 1]["base_addr"] + x, z) for n, o, x, z in
                B.map_segments(B.REF_MAP.read_text(encoding="latin-1"))}
        out = {}
        for first, last in (("XIB", "XIE"), ("YIB", "YIE")):
            lo, hi = segs[first][0], sum(segs[last])
            for s in R.fixups_in(lo, hi):
                t = R.fix[s]
                if R.code_lo <= t < R.code_hi and t not in R.entries:
                    out.setdefault(t, []).append(s)
        return out

    def test_starts_within_code_compare_walk(self):
        self.assert_starts_within_walk(BUILT["R"], BUILT["starts"])

    def test_init_routine_in_a_function_window(self):
        """An unnamed routine only the CRT's init table refers to is code: code_compare walks
        it, wherever the link put it, and never takes it for data. In the window of a game
        function it is an unreached target check_unreached allows. Which function comes before it
        is up to the link order, so the function there is taken for a game function here."""
        R = BUILT["R"]
        routines = self.init_routines(R)
        self.assertTrue(routines)
        walked = R.walk_all()
        for t in routines:
            self.assertIn(t, walked, "0x%X" % t)
            self.assertFalse(R.in_code_data(t), "0x%X" % t)
        owners = {t: next(n for n, (lo, hi) in R.functions.items() if lo <= t < hi) for t in routines}
        game = B.is_game_function
        with mock.patch.object(B, "is_game_function", lambda n: game(n) or n in owners.values()):
            st = B.block_starts(R)
        got = {a for a, _, _ in st["unreached"]}
        self.assertLessEqual(set(routines), got)
        self.assertLessEqual(set(routines), self.assert_starts_within_walk(R, st))
        only = {**st, "unreached": [u for u in st["unreached"] if u[0] in routines]}
        text = B.REF_MAP.read_text(encoding="latin-1")
        B.check_unreached(R, only, text)
        for a, fn, sites in only["unreached"]:      # the same routine referred to from code
            bad = {**st, "unreached": [(a, fn, sites + [R.functions[fn][0]])]}
            with self.assertRaisesRegex(B.BlockError, "reached by no walk"):
                B.check_unreached(R, bad, text)

    def test_game_code_never_enters_a_table(self):
        """The block walk follows a branch or a jump-table entry unless it goes to another
        function: the only other addresses follows() refuses are the named tables of the code
        object, and no game function has one of them as a target or walks into data."""
        R, st = BUILT["R"], BUILT["starts"]
        for fn in st["functions"]:
            entry = R.functions[fn][0]
            _, order = B.function_blocks(R, fn)
            targets = set()
            for a in order:
                d = R.decode(a)
                self.assertFalse(R.in_code_data(a) or R.in_code_data(a + d.size - 1),
                                 "%s 0x%X" % (fn, a))
                if d.kind in ("jmp", "jcc", "call"):
                    targets.add(d.target)
                for s in R.fixups_in(a, a + d.size):
                    if R.fix[s] != s:
                        targets |= {R.fix[k] for k in R.table_at(R.fix[s])}
            for t in targets:
                if R.code_lo <= t < R.code_hi and not R.follows(t, entry):
                    self.assertIn(t, R.entries, "%s -> 0x%X" % (fn, t))

    def test_jump_table_targets_are_starts(self):
        """Read independently from the image: a dword at a fixup position whose own target is a
        fixup position starts a table; every entry of a table some walked instruction refers to
        is a start of that function. The library functions that index a table are walked too: src/
        need not hold a switch the compiler makes a table of."""
        R, st = BUILT["R"], BUILT["starts"]
        tables = 0
        library = [fn for fn, (lo, hi) in R.functions.items() if fn not in st["functions"]
                   and any(R.table_at(R.fix[s]) for s in R.fixups_in(lo, hi) if R.fix[s] != s)]
        for fn in [*st["functions"], *library]:
            leaders, order = B.function_blocks(R, fn)
            if fn in st["functions"]:
                self.assertEqual(leaders, st["functions"][fn], fn)
            ls = set(leaders)
            for a in order:
                d = R.decode(a)
                for s in R.fixups_in(a, a + d.size):
                    t = R.fix[s]
                    k = t
                    while t != s and k in R.fix and R.code_lo <= k < R.code_hi:
                        c = int.from_bytes(R.image.img[k:k + 4], "little")
                        if c not in R.entries or c == R.functions[fn][0]:
                            self.assertIn(c, ls, "%s table 0x%X" % (fn, t))
                        k += 4
                        tables += 1
        self.assertGreater(tables, 0)

    def test_start_rules(self):
        R, st = BUILT["R"], BUILT["starts"]
        for fn, leaders in st["functions"].items():
            entry = R.functions[fn][0]
            self.assertEqual(leaders[0], entry, fn)
            _, order = B.function_blocks(R, fn)
            walked, ls = set(order), set(leaders)
            self.assertLessEqual(ls, walked)
            for a in order:
                d = R.decode(a)
                if d.kind == "jcc" or d.call:
                    if a + d.size in walked:
                        self.assertIn(a + d.size, ls, "%s after 0x%X" % (fn, a))
                if d.kind in ("jmp", "jcc", "call") and R.follows(d.target, entry):
                    self.assertIn(d.target, ls, "%s target of 0x%X" % (fn, a))
        self.assertEqual(len(st["functions"]),
                         len([n for n in R.functions if B.is_game_function(n)]))

    def test_int3_in_game_code_refused(self):
        R = fresh("R")
        fn = "fd2_game_main_loop"
        _, order = B.function_blocks(R, fn)
        R.image.img[order[3]] = 0xCC
        R.invalidate(order[3], order[3] + 1)       # the walk above decoded the old byte
        with self.assertRaisesRegex(B.BlockError, "INT 3 already"):
            B.function_blocks(R, fn)

    def test_unreached_outside_init_tables_refused(self):
        R, st = BUILT["R"], copy.deepcopy(BUILT["starts"])
        text = B.REF_MAP.read_text(encoding="latin-1")
        B.check_unreached(R, st, text)
        a, fn, sites = st["unreached"][0]
        st["unreached"][0] = (a, fn, sites + [R.functions[fn][0]])
        with self.assertRaisesRegex(B.BlockError, "reached by no walk"):
            B.check_unreached(R, st, text)

    def test_obj_tables_in_the_linked_exe(self):
        """The start table and the start bitmap read back from the coverage EXE."""
        C, lay, st = BUILT["C"], BUILT["info"]["layout"], BUILT["starts"]
        covt = BUILT["info"]["covt"]
        leaders = sorted(st["owners"])
        img = C.image.img
        tab = [int.from_bytes(img[covt + lay["TABLE"] + 4 * i:covt + lay["TABLE"] + 4 * i + 4],
                              "little") for i in range(lay["starts"])]
        self.assertEqual([lay["base"] + d for d in tab], leaders)
        bm = img[covt + lay["LEADER"]:covt + lay["LEADER"] + 4 * lay["hit_dwords"]]
        self.assertEqual({lay["base"] + 8 * i + k for i, b in enumerate(bm) for k in range(8)
                          if b >> k & 1}, set(leaders))
        self.assertEqual(C.fix[covt + lay["BASE"]], C.addr[lay["base_function"]])
        self.assertEqual(C.addr[lay["base_function"]], lay["base"])
        for k, name in BUILT["plan"]["refs"]:
            self.assertEqual(C.fix[covt + k], covt + lay[name], name)


class FlatModule(unittest.TestCase):
    """check_unreached on data in a game function's window: the two initial values in front of
    the first function of ail/dllload.c compiled for the flat memory model."""

    @classmethod
    def setUpClass(cls):
        import test_code_compare as V           # tools/code_compare/ is on the path (blockcov)
        cls.dir = V.model_variant_build(V.shared_cache.resolve_commit("HEAD"), "-mf")
        cls.R = R = B.CC.Build(cls.dir / "FD2.EXE", cls.dir / "fd2.map")
        cls.map = (cls.dir / "fd2.map").read_text(encoding="latin-1")
        cls.st = B.block_starts(R)
        cls.module = V.DLLLOAD
        own = [n for n in R.functions if R.module_of[n] == V.DLLLOAD]
        cls.first = min(R.functions[n][0] for n in own)
        # the fixup targets between the last instruction of the game function in front of the
        # module and the module's first function
        before = next(n for n, (lo, hi) in R.functions.items() if lo < cls.first == hi)
        last = max(B.function_blocks(R, before)[1])
        cls.values = [t for t in R.code_targets if last < t < cls.first]

    def starts_after(self, change):
        """(Build, block starts) of the flat build after change(build) edited it."""
        R = fresh(self.R)
        change(R)
        R.fix_sorted = sorted(R.fix)
        R.code_targets = sorted(t for t in set(R.fix.values()) if R.code_lo <= t < R.code_hi
                                and t not in R.fix and t not in R.entries)
        return R, B.block_starts(R)

    def site_of(self, pick) -> int:
        """The field pick(instruction) names in the first walked instruction of a game function
        (address order) for which it names one and that holds no fixup."""
        R = self.R
        for fn in sorted(self.st["functions"], key=lambda n: self.st["entries"][n]):
            for a in B.function_blocks(R, fn)[1]:
                d = R.decode(a)
                if R.fixups_in(a, a + d.size):
                    continue
                off = pick(next(B.CC.MD.disasm(d.bytes, a, 1)))
                if off is not None:
                    return a + off
        self.fail("no such instruction")

    def test_values_read_in_place_are_allowed(self):
        R, st = self.R, self.st
        found = {a: (fn, sites) for a, fn, sites in st["unreached"]}
        self.assertTrue(set(self.values) <= set(found))
        game = set(st["functions"])
        for a in self.values:
            fn, sites = found[a]
            self.assertIn(fn, game)
            self.assertEqual(R.functions[fn][1], self.first)
            self.assertEqual(len(sites), 1)
            # the reader is no game function: its own function is walked for the check
            reader = next(n for n, (lo, hi) in R.functions.items() if lo <= sites[0] < hi)
            self.assertNotIn(reader, game)
            self.assertEqual(R.module_of[reader], self.module)
        self.assertEqual(bytes(R.image.img[self.values[0]:self.first]),
                         bytes.fromhex("2020000020200000"))
        B.check_unreached(R, st, self.map)
        # no block start in them, and the game function in front has the starts it has without
        self.assertFalse([a for a in st["owners"] if self.values[0] <= a < self.first])
        fn = found[self.values[0]][0]
        small = BUILT["starts"]["functions"][fn]
        self.assertEqual([a - st["entries"][fn] for a in st["functions"][fn]],
                         [a - BUILT["R"].functions[fn][0] for a in small])

    def test_address_taken_refused(self):
        t = self.values[0]
        imm = self.site_of(lambda i: i.imm_offset if i.imm_size == 4 and i.mnemonic in ("mov", "push")
                           else None)
        lea = self.site_of(lambda i: i.disp_offset if i.id == B.CC.cx.X86_INS_LEA and i.disp_size == 4
                           else None)
        R = self.R
        lo = next(v[0] for k, v in sorted(R.data.items())
                  if R.seg_of.get(k, 0) > B.CODE_OBJ and v[1] - v[0] >= 4
                  and not R.fixups_in(v[0], v[0] + 4))
        for why, site in (("immediate", imm), ("lea", lea), ("pointer in a data object", lo)):
            def change(M, site=site):
                M.fix[site] = t
            M, st = self.starts_after(change)
            with self.assertRaisesRegex(B.BlockError, "0x%X in the window .* reached by no walk" % t,
                                        msg=why):
                B.check_unreached(M, st, self.map)
        # as an entry of a jump table that a game function indexes it is walked: a block start. The
        # table is one of the libraries', cut to one entry, and a game function's instruction that
        # reads a variable is made to read it
        table = next(s for s in R.fix_sorted if len(R.table_at(s)) > 1 and any(p != s for p in R.sites.get(s, [])))
        fn, site = next((fn, a + R.decode(a).mem) for fn in sorted(self.st["functions"])
                        for a in B.function_blocks(R, fn)[1]
                        if R.decode(a).mem is not None and a + R.decode(a).mem in R.fix)

        def change(M):
            M.fix[table] = t
            del M.fix[table + 4]
            M.fix[site] = table
        M, st = self.starts_after(change)
        self.assertIn(fn, st["owners"][t])
        self.assertNotIn(t, [a for a, _, _ in st["unreached"]])

    def test_reader_must_be_walked(self):
        """The reader's function made to return at once: the reading instruction is not reached
        by the walk of its function, so what the fixup refers to is not known to be data."""
        R = self.R
        (site,) = R.sites[self.values[1]]
        reader = next(n for n, (lo, hi) in R.functions.items() if lo <= site < hi)

        def change(M):
            e = M.functions[reader][0]
            M.image.img[e] = 0xC3
            M.invalidate(e, e + 1)
        M, st = self.starts_after(change)
        with self.assertRaisesRegex(B.BlockError, "0x%X in the window" % self.values[1]):
            B.check_unreached(M, st, self.map)

    def test_one_more_reader_allowed(self):
        """A game function's instruction that reads a variable made to read the first value."""
        R, t = self.R, self.values[0]
        fn = min(self.st["functions"], key=lambda n: self.st["entries"][n])
        a = next(a for a in B.function_blocks(R, fn)[1]
                 if R.decode(a).mem is not None and a + R.decode(a).mem in R.fix)

        def change(M):
            M.fix[a + M.decode(a).mem] = t
        M, st = self.starts_after(change)
        self.assertEqual(len(next(s for x, _, s in st["unreached"] if x == t)), 2)
        B.check_unreached(M, st, self.map)


class BuildChecks(unittest.TestCase):

    def test_text_mutations_refused(self):
        R, r_map = BUILT["R"], B.REF_MAP.read_text(encoding="latin-1")
        c_map = B.MAP.read_text(encoding="latin-1")
        B.check_text(R, BUILT["C"], r_map, c_map)
        fixed = set()
        for s in R.fix_sorted:
            fixed.update(range(s, s + 4))
        lo = R.code_lo + 0x100
        a = next(x for x in range(lo, lo + 64) if x not in fixed)
        C = fresh("C")
        C.image.img[a] ^= 0x01
        with self.assertRaisesRegex(B.BlockError, "byte 0x%X differs" % a):
            B.check_text(R, C, r_map, c_map)
        code_fx = next(s for s in R.fix_sorted if R.code_lo <= R.fix[s] < R.code_hi
                       and s < R.code_lo + B.text_end(B.REF_MAP))
        C = fresh("C")
        C.fix[code_fx] += 1
        with self.assertRaisesRegex(B.BlockError, "to code"):
            B.check_text(R, C, r_map, c_map)
        bss = {x[0]: x for x in B.map_segments(r_map)}["_BSS"]
        data_fx = next(s for s in R.fix_sorted if s < R.code_lo + B.text_end(B.REF_MAP)
                       and ("_BSS", R.fix[s] - R.objs[bss[1] - 1]["base_addr"] - bss[2])
                       in B.segment_place(R, B.map_segments(r_map), R.fix[s]))
        C = fresh("C")
        C.fix[data_fx] += 4
        with self.assertRaisesRegex(B.BlockError, "points to"):
            B.check_text(R, C, r_map, c_map)
        C = fresh("C")
        del C.fix[code_fx]
        C.fix_sorted = sorted(C.fix)
        with self.assertRaisesRegex(B.BlockError, "fixup positions differ"):
            B.check_text(R, C, r_map, c_map)
        # _TEXT placed or sized otherwise in the map
        lines = c_map.splitlines()
        i = next(k for k, ln in enumerate(lines) if ln.startswith("_TEXT "))
        size = lines[i].split()[-1]
        lines[i] = lines[i][:-len(size)] + "%08x" % (int(size, 16) + 4)
        with self.assertRaisesRegex(B.BlockError, "_TEXT differs"):
            B.check_text(R, BUILT["C"], r_map, "\n".join(lines))

    def test_segment_place_both_writings(self):
        R, r_segs = BUILT["R"], B.map_segments(B.REF_MAP.read_text(encoding="latin-1"))
        seg = {x[0]: x for x in r_segs}
        _, o, off, size = seg["_BSS"]
        end = R.objs[o - 1]["base_addr"] + off + size
        self.assertIn(("end of _BSS", 0), B.segment_place(R, r_segs, end))
        self.assertIn(("_BSS", 4), B.segment_place(R, r_segs, end - size + 4))

    def test_xi_mutations_refused(self):
        C, c_map = BUILT["C"], B.MAP.read_text(encoding="latin-1")
        B.check_xi(C, c_map)
        segs = B.map_segments(c_map)
        seg = {x[0]: x for x in segs}
        lo = C.objs[seg["XI"][1] - 1]["base_addr"] + seg["XI"][2]
        mine = next(a for a in range(lo, lo + seg["XI"][3], B.XI_ENTRY)
                    if C.fix.get(a + 2) == C.addr["fd2bb_start"])
        other = next(a for a in range(lo, lo + seg["XI"][3], B.XI_ENTRY) if a != mine)
        for addr, value, msg in ((mine + 1, B.XI_PRIORITY - 1, "is not"),
                                 (mine, 1, "is not"),
                                 (other + 1, B.XI_PRIORITY, "not below")):
            C2 = fresh("C")
            C2.image.img[addr] = value
            with self.assertRaisesRegex(B.BlockError, msg):
                B.check_xi(C2, c_map)
        C2 = fresh("C")
        del C2.fix[mine + 2]
        # its entry is then no longer told apart: refused as an entry of priority 0x40
        with self.assertRaisesRegex(B.BlockError, "not below|0 XI entries"):
            B.check_xi(C2, c_map)
        # XIE listed before XI: the CRT would scan an empty range
        lines = c_map.splitlines()
        i = next(k for k, ln in enumerate(lines) if ln.startswith("XI "))
        j = next(k for k, ln in enumerate(lines) if ln.startswith("XIE "))
        lines[i], lines[j] = lines[j], lines[i]
        with self.assertRaisesRegex(B.BlockError, "not consecutive"):
            B.check_xi(C, "\n".join(lines))

    def test_production_map_has_no_fd2bb(self):
        self.assertNotIn("fd2bb_start", BUILT["R"].addr)
        self.assertIn("fd2bb_start", BUILT["C"].addr)
        self.assertEqual(BUILT["info"]["sha256"], B.sha256(B.EXE))


# --- changed blocks --------------------------------------------------------------------------

def fake_compare(info: dict, **functions) -> dict:
    """A code_compare result whose newer build is the reference build (its sha256), with the
    given function lists (different, only_new, affected_by_data, only_old)."""
    out = {"new": {"sha256": info["reference"]["sha256"]}, "header": [],
           "functions": {"different": [], "only_new": [], "affected_by_data": [],
                         "only_old": [], "renamed": []},
           "data": {"different": [], "only_new": [], "only_old": [], "renamed": []},
           "changed_instructions": {}}
    out["functions"].update(functions)
    return out


class UnitChanged(unittest.TestCase):

    def test_block_members_are_basic_blocks(self):
        """Every walked instruction of every game function lies in one block; a block's
        instructions follow one another in address order, only the first is a start, and only
        the last may end the path, jump, branch or call."""
        R, st = BUILT["R"], BUILT["starts"]
        for fn, leaders in st["functions"].items():
            members = B.block_members(R, fn)
            _, order = B.function_blocks(R, fn)
            self.assertEqual(set(members), set(order), fn)
            self.assertEqual(set(members.values()), set(leaders), fn)
            ls = set(leaders)
            groups = {}
            for a, s in members.items():
                groups.setdefault(s, []).append(a)
            for s, xs in groups.items():
                xs.sort()
                self.assertEqual(xs[0], s, fn)
                for p, q in zip(xs, xs[1:]):
                    d = R.decode(p)
                    self.assertEqual(p + d.size, q, "%s block 0x%X" % (fn, s))
                    self.assertNotIn(q, ls, fn)
                    self.assertEqual(d.kind, "seq", "%s 0x%X" % (fn, p))
                    self.assertFalse(d.call, "%s 0x%X" % (fn, p))

    def test_fingerprints_are_code_compares(self):
        """blockcov.json's fingerprints are those code_compare gives the reference build."""
        R, info = BUILT["R"], BUILT["info"]
        r = B.CC.compare(R, R)
        self.assertTrue(r.identical)
        self.assertEqual({f: v for f, v in r.fingerprints["new"].items()
                          if B.is_game_function(f)}, info["fingerprints"])

    def test_changed_blocks(self):
        R, info, st = BUILT["R"], BUILT["info"], BUILT["starts"]
        fn = "fd2_game_main_loop"
        members = B.block_members(R, fn)
        starts = info["functions"][fn]
        # an instruction inside a block (not its start) and the start of another block
        inner = next(a for a, s in sorted(members.items()) if a != s)
        other = next(s for s in starts if s != members[inner])
        new_fn = "fd2_chapter_30_end"
        # a function with a data reference: the first symbol its walk names that is data
        data_fn = "fd2_pan_cursor_to_char"
        toks, order = R.function_tokens(data_fn)
        name = next(n for t in toks for n in sorted(B.CC.ref_names(t[1])) if n in R.data)
        want_data = {B.block_members(R, data_fn)[a] for t, a in zip(toks, order)
                     if name in B.CC.ref_names(t[1])}
        # an address of a game function's window that no block walk reaches
        crt, crt_fn, _ = st["unreached"][0]
        vendor = next(n for n in sorted(R.functions) if not B.is_game_function(n))
        # a deletion: reported at an instruction whose walk-order predecessor is in another block
        def deletion_point(f_):
            dm_ = B.block_members(R, f_)
            order_ = R.function_tokens(f_)[1]
            i = next((i for i in range(1, len(order_)) if order_[i] in dm_
                      and order_[i - 1] in dm_ and dm_[order_[i]] != dm_[order_[i - 1]]), None)
            return dm_, order_, i
        del_fn = next(f_ for f_ in sorted(info["functions"])
                      if f_ not in (fn, new_fn, data_fn, crt_fn)
                      and deletion_point(f_)[2] is not None)
        dm, dorder, di = deletion_point(del_fn)
        # a data segment no listed function refers to (as if only data pointed to it)
        listed = (fn, new_fn, data_fn, crt_fn, vendor, del_fn)
        refs = set()
        for f_ in listed:
            for t in R.function_tokens(f_)[0]:
                refs |= B.CC.ref_names(t[1])
        lone = next(n for n in sorted(R.data) if n not in refs and not n.startswith("obj"))
        cmp_ = fake_compare(info, different=[fn, crt_fn, vendor, del_fn], only_new=[new_fn],
                            affected_by_data=[data_fn], only_old=["fd2_gone"])
        cmp_["data"]["different"] = [name, lone]
        cmp_["data"]["only_old"] = ["data_fd2_gone"]
        cmp_["header"] = ["heap size: ('raw', 1) -> ('raw', 2)"]
        cmp_["changed_instructions"] = {
            fn: [{"addr": "%08x" % inner, "kind": "replace"},
                 {"addr": "%08x" % other, "kind": "insert"}],
            crt_fn: [{"addr": "%08x" % crt, "kind": "replace"}],
            vendor: [{"addr": "%08x" % R.functions[vendor][0], "kind": "replace"}],
            del_fn: [{"addr": "%08x" % dorder[di], "kind": "delete"}]}
        ch = B.changed_blocks(cmp_, info, R)
        f = ch["functions"]
        self.assertEqual(f[fn], {"why": "changed", "blocks": sorted({members[inner], other}),
                                 "outside": []})
        self.assertEqual(f[new_fn]["blocks"], sorted(info["functions"][new_fn]))
        self.assertEqual(f[data_fn]["why"], "data")
        self.assertTrue(want_data)
        self.assertEqual(set(f[data_fn]["blocks"]), want_data)
        self.assertEqual(f[crt_fn], {"why": "changed", "blocks": [], "outside": [crt]})
        self.assertEqual(f[del_fn]["blocks"], sorted({dm[dorder[di]], dm[dorder[di - 1]]}))
        self.assertEqual(ch["not_game"], [vendor])
        self.assertEqual(ch["other"], [
            {"item": "fd2_gone", "reason": B.REMOVED_FUNCTION},
            {"item": "data_fd2_gone", "reason": B.REMOVED_DATA},
            {"item": lone, "reason": B.UNREFERENCED_DATA},
            {"item": cmp_["header"][0], "reason": B.HEADER}])
        rep = B.changed_report(ch, info, {})
        self.assertEqual(rep["static_review"][-4:], [{"item": o["item"], "reason": o["reason"]}
                                                     for o in ch["other"]])
        # a result whose newer build is another EXE, or that does not say, is refused
        bad = copy.deepcopy(cmp_)
        bad["new"]["sha256"] = "1" * 64
        with self.assertRaisesRegex(B.BlockError, "not the reference build"):
            B.changed_blocks(bad, info, R)
        del bad["new"]["sha256"]
        with self.assertRaisesRegex(B.BlockError, "not the reference build"):
            B.changed_blocks(bad, info, R)
        # a listed function the reference build lacks is refused
        bad = fake_compare(info, different=["fd2_not_in_this_build"])
        with self.assertRaisesRegex(B.BlockError, "not a function"):
            B.changed_blocks(bad, info, R)

    def test_changed_report(self):
        info = BUILT["info"]
        fa, fc = "fd2_game_main_loop", "fd2_chapter_30_end"
        # sorts after fa and fc (the static-review list is in function order)
        fb = next(f for f in sorted(info["functions"])
                  if f > fa and len(info["functions"][f]) >= 4)
        sa, sb, sc = (info["functions"][f] for f in (fa, fb, fc))
        self.assertGreaterEqual(len(sa), 3)
        changed = {"functions": {
            fa: {"why": "changed", "blocks": [sa[0], sa[2]], "outside": []},
            fb: {"why": "changed", "blocks": [sb[1], sb[3]], "outside": [sb[0] + 1]},
            fc: {"why": "new", "blocks": [sc[0]], "outside": []}},
            "not_game": ["AIL_startup"], "other": []}
        hits = {"case1": [sa[0], sb[0], sb[1]], "case2": [sa[0], sa[2]]}
        rep = B.changed_report(changed, info, hits)
        f = rep["functions"]
        self.assertEqual(f[fa]["status"], "all")
        self.assertEqual(f[fa]["blocks"], [{"start": "%08x" % sa[0], "ordinal": 0,
                                            "cases": ["case1", "case2"]},
                                           {"start": "%08x" % sa[2], "ordinal": 2,
                                            "cases": ["case2"]}])
        self.assertEqual(f[fb]["status"], "partial")
        self.assertEqual(f[fc]["status"], "not entered")
        self.assertEqual(rep["static_review"], [
            {"function": fc, "start": "%08x" % sc[0], "ordinal": 0, "reason": B.NOT_RUN},
            {"function": fb, "start": "%08x" % sb[3], "ordinal": 3, "reason": B.NOT_RUN},
            {"function": fb, "address": "%08x" % (sb[0] + 1), "reason": B.NOT_WALKED},
            {"function": "AIL_startup", "reason": B.NOT_GAME}])
        lines = B.report_lines(rep)
        self.assertIn("not run: #3@%08x" % sb[3], next(ln for ln in lines if ln.startswith(fb)))


# --- where the loader puts the objects -------------------------------------------------------

class CheckPlacement(unittest.TestCase):
    """Placements as measured: the loader put the data object on the first page after the code
    object; the coverage build's code object is COVT longer."""

    REF = {"bases": {"1": 0x1C6000, "2": 0x205000}, "le": 0x1B6F08, "end": 0x1C5232, "above": 0x205000}
    COV = {"bases": {"1": 0x1C6000, "2": 0x242000}, "le": 0x1B6F08, "end": 0x1C535B, "above": 0x242000}

    def test_data_object_right_after_each_code_object(self):
        B.check_placement(self.COV, self.REF)

    def test_data_object_on_the_other_side_of_the_code_object(self):
        """Below in one build and above in the other, or above but not right after the code."""
        below = dict(self.COV, bases={"1": 0x1C6000, "2": 0x199000})
        ref_below = dict(self.REF, bases={"1": 0x1C6000, "2": 0x199000})
        gap = dict(self.COV, bases={"1": 0x1C6000, "2": 0x243000})
        same_address = dict(self.COV, bases=dict(self.REF["bases"]))
        for found, ref in ((below, self.REF), (self.COV, ref_below), (gap, self.REF), (same_address, self.REF)):
            with self.assertRaisesRegex(B.BlockError, "physical object addresses"):
                B.check_placement(found, ref)
        B.check_placement(below, ref_below)


# --- a live run ------------------------------------------------------------------------------

class Live(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        cls.saved_work = wgd.WORK
        wgd.WORK = TEST
        sched = TEST / "live.sched"
        sched.write_text(B.BASES_SCHED, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            cls.meta = wgd.run_side(CASE, B.TAG, B.BASES_SAV, sched, B.EXE, B.MAP,
                                    wgd.DEFAULT_CYCLES, True)
            cls.out = B.read_run(TEST / CASE / B.TAG)
        cls.run_dir = TEST / CASE / B.TAG
        cls.addClassCleanup(setattr, wgd, "WORK", cls.saved_work)
        cls.ram = S.guest_ram(cls.run_dir / "snap" / "last.sav")
        cls.reader = B.BlockReader(BUILT["info"], S.le_objects(B.EXE))

    def test_run_read(self):
        out, info = self.out, BUILT["info"]
        self.assertEqual(self.meta["ended"], "done")
        self.assertGreater(out["blocks"], 100)
        # a game run enters main and the main loop, and every block it ran is a start
        for fn in ("main", "fd2_game_main_loop"):
            self.assertIn(fn, out["functions"])
        starts = {a for v in info["functions"].values() for a in v}
        self.assertLessEqual(set(out["hits"]), starts)
        self.assertEqual(json.loads((self.run_dir / B.RUN_OUT).read_text(encoding="utf-8")),
                         out)
        # placed as the reference build is: the code object on the first page after the loader's
        # tables, which begin where the reference build's do, and the data object at the reference
        # build's address or, when that is the first page after the code object, on that page here
        ref = B.reference_placement()
        self.assertEqual(out["reference_bases"], ref["bases"])
        place = B.placement(B.EXE, self.ram, out["bases"])
        self.assertEqual(place["le"], ref["le"])
        after = {}
        for q, exe in ((place, B.EXE), (ref, B.REF_EXE)):
            code = S.le_objects(exe)[0]
            after[exe] = q["above"]
            self.assertEqual(q["above"], -(-(q["bases"]["1"] + code.size) // 0x1000) * 0x1000)
        self.assertEqual(out["bases"]["2"] - (after[B.EXE] if ref["bases"]["2"] == after[B.REF_EXE] else 0),
                         0 if ref["bases"]["2"] == after[B.REF_EXE] else ref["bases"]["2"])
        for q, exe in ((place, B.EXE), (ref, B.REF_EXE)):
            off, recs = B.fixup_records(exe)
            self.assertEqual(q["end"], q["le"] + off + len(recs))
            self.assertEqual(q["bases"]["1"], -(-q["end"] // 0x1000) * 0x1000)
        # the loader's copy is the file's table, found by this test's own search of the snapshot
        off, recs = B.fixup_records(B.EXE)
        d = B.EXE.read_bytes()
        le = struct.unpack_from("<I", d, 0x3C)[0]
        self.assertEqual(d[le + off:le + off + len(recs)], recs)
        self.assertEqual(self.ram[place["le"] + off:place["end"]], recs)
        self.assertGreater(len(recs), 0x1000)
        for exe in (B.EXE, B.REF_EXE):
            # the table's end, read another way: every fixup record of the last page that has
            # any ends there, and the import module name table (empty: the fixup section's one
            # last byte) begins there
            off, recs = B.fixup_records(exe)
            d = exe.read_bytes()
            le = struct.unpack_from("<I", d, 0x3C)[0]
            u32 = lambda o: struct.unpack_from("<I", d, le + o)[0]
            table = struct.unpack_from("<%dI" % (u32(0x14) + 1), d, le + u32(0x68))
            self.assertEqual(list(table), sorted(table))
            self.assertEqual(off, u32(0x6C))
            self.assertEqual(len(recs), table[-1])
            self.assertEqual(off + len(recs), u32(0x70))
            self.assertEqual(u32(0x68) + u32(0x30), u32(0x70) + 1)
            self.assertEqual(u32(0x74), 0)          # no imported modules

    def test_planted_bytes_in_the_snapshot(self):
        """Every start not yet run still holds INT 3, every start run holds its byte again."""
        hits = set(self.out["hits"])
        R = BUILT["R"]
        for a in sorted(BUILT["starts"]["owners"]):
            b = self.ram[self.reader.at(self.ram, a)]
            self.assertEqual(b, R.image.img[a] if a in hits else 0xCC, hex(a))

    def test_changed_report_against_planted_bytes(self):
        """The report on this run, every block of the main loop taken as changed: a block it says
        ran holds its own byte again in the snapshot, one it says did not still holds INT 3."""
        info, R = BUILT["info"], BUILT["R"]
        fn = "fd2_game_main_loop"
        starts = info["functions"][fn]
        changed = {"functions": {fn: {"why": "new", "blocks": list(starts), "outside": []}},
                   "not_game": [], "other": []}
        rep = B.changed_report(changed, info, {CASE: self.out["hits"]})
        r = rep["functions"][fn]
        self.assertEqual(r["status"], "partial")
        for b in r["blocks"]:
            a = int(b["start"], 16)
            self.assertEqual(self.ram[self.reader.at(self.ram, a)],
                             R.image.img[a] if b["cases"] else 0xCC, hex(a))
        self.assertEqual(len([s for s in rep["static_review"] if s["function"] == fn]),
                         len([b for b in r["blocks"] if not b["cases"]]))

    def test_cases_run_cov(self):
        """cases.run_cases with cov on the short case (the original run too, not cached): it
        agrees, its block list is written to the results directory from the run's blocks.json
        (and to no committed list), and the changed-block
        report on the main loop, taken as a new function, names this case for exactly the blocks
        the bitmap has."""
        import cases as CS
        with self.assertRaises(ValueError):
            CS.run_cases([], True, 1, rebuild=(B.EXE, B.MAP))
        info = B.load_info()
        fn = "fd2_game_main_loop"
        case = CS.Case("live_cases", B.BASES_SAV, TEST / "live.sched")
        results = TEST / "results"
        before = {p.name: p.read_bytes() for p in CS.BLOCKS.iterdir()}
        with contextlib.redirect_stdout(io.StringIO()) as out:
            summary = CS.run_cases([case], True, 2, results_dir=results, both=True,
                                   changes=fake_compare(info, only_new=[fn]))
        row = summary[0]
        self.assertTrue(row["cov"]["agree"], out.getvalue()[-2000:])
        self.assertEqual(row["result"], "list")
        self.assertEqual(sorted(p.name for p in results.iterdir()), [case.name + ".txt"])
        self.assertEqual({p.name: p.read_bytes() for p in CS.BLOCKS.iterdir()}, before)
        blocks = json.loads((TEST / case.name / "cov" / B.RUN_OUT).read_text(encoding="utf-8"))
        hits = set(blocks["hits"])
        lst = CS.read_block_list(results / (case.name + ".txt"))
        self.assertEqual(lst.entered(), frozenset(blocks["functions"]))
        self.assertEqual(lst.keys, blocks["keys_read"])
        starts = info["functions"][fn]
        self.assertEqual(lst.functions[fn], (info["fingerprints"][fn], frozenset(
            i for i, a in enumerate(starts) if a in hits)))
        rep = json.loads((TEST / CS.CHANGED).read_text(encoding="utf-8"))
        self.assertEqual(rep["cases"], [case.name])
        r = rep["functions"][fn]
        self.assertEqual(r["status"], "partial")
        self.assertEqual({int(b["start"], 16) for b in r["blocks"] if b["cases"] == [case.name]},
                         hits & set(starts))

    def test_stray_bit_refused(self):
        lay, covt, r = self.reader.lay, BUILT["info"]["covt"], self.reader
        starts = r.starts
        bit = next(b for b in range(1, lay["span"]) if lay["base"] + b not in starts)
        ram = bytearray(self.ram)
        p = r.at(ram, covt + lay["HIT"]) + bit // 8
        ram[p] |= 1 << (bit % 8)
        with self.assertRaisesRegex(B.BlockError, "is no block start"):
            r.read(bytes(ram))

    def test_status_and_start_bitmap_checked(self):
        lay, covt, r = self.reader.lay, BUILT["info"]["covt"], self.reader
        ram = bytearray(self.ram)
        p = r.at(ram, covt + lay["STATUS"])
        ram[p:p + 4] = (3).to_bytes(4, "little")
        with self.assertRaisesRegex(B.BlockError, "0203h"):
            r.read(bytes(ram))
        ram = bytearray(self.ram)
        p = r.at(ram, covt + lay["LEADER"])
        ram[p] ^= 0xFF
        with self.assertRaisesRegex(B.BlockError, "start bitmap"):
            r.read(bytes(ram))

    def test_placement_checked(self):
        ref = B.reference_placement()
        place = B.placement(B.EXE, self.ram, self.reader.bases(self.ram))
        B.check_placement(place, ref)
        # the coverage build's tables are the longer ones: its code object is where the reference
        # build's is, or one page above it
        self.assertGreater(place["end"], ref["end"])
        self.assertIn(place["bases"]["1"] - ref["bases"]["1"], (0, 0x1000))
        # the code object a page higher is no difference when its own tables end there ...
        after = 0x1000 if ref["bases"]["2"] == ref["above"] else 0      # the data object follows it
        up = {"bases": {"1": ref["bases"]["1"] + 0x1000, "2": ref["bases"]["2"] + after},
              "le": ref["le"], "end": ref["end"] + 0x1000, "above": ref["above"] + 0x1000}
        B.check_placement(up, ref)
        # ... the data object elsewhere, an object more, or the tables laid out from elsewhere is
        moved = dict(ref, bases=dict(ref["bases"], **{"2": ref["bases"]["2"] + 0x1000}))
        with self.assertRaisesRegex(B.BlockError, "physical object addresses"):
            B.check_placement(moved, ref)
        more = dict(ref, bases=dict(ref["bases"], **{"3": 0x300000}))
        with self.assertRaisesRegex(B.BlockError, "physical object addresses"):
            B.check_placement(more, ref)
        with self.assertRaisesRegex(B.BlockError, "laid out from"):
            B.check_placement(dict(ref, le=ref["le"] + 0x10), ref)
        # in the snapshot: a code object not on the first page after the tables, and tables that
        # are not there
        bases = self.reader.bases(self.ram)
        for wrong in (bases["1"] + 0x1000, bases["1"] - 0x1000, bases["2"] - 0x40000):
            with self.assertRaisesRegex(B.BlockError, "not on the first page after"):
                B.placement(B.EXE, self.ram, dict(bases, **{"1": wrong}))
        ram = bytearray(self.ram)
        ram[place["le"] + B.fixup_records(B.EXE)[0] + 0x100] ^= 0xFF
        with self.assertRaisesRegex(B.BlockError, "is not in the snapshot"):
            B.placement(B.EXE, bytes(ram), bases)
        # a copy that ends exactly on a page boundary has not been seen: refused, wherever the
        # code object is said to be
        off, recs = B.fixup_records(B.EXE)
        fake = bytes(-len(recs) % 0x1000 + 0x3000) + recs + bytes(0x2000)
        end = len(fake) - 0x2000
        self.assertEqual(end % 0x1000, 0)
        for code in (end, end + 0x1000):
            with self.assertRaisesRegex(B.BlockError, "exactly on a page boundary"):
                B.placement(B.EXE, fake, {"1": code, "2": 0})
        # the byte after the copy is not the table's: whatever it holds, the copy is found
        for v in (0x00, 0x5A):
            ram = bytearray(self.ram)
            ram[place["end"]] = v
            self.assertEqual(B.placement(B.EXE, bytes(ram), bases), place)
        ram = bytearray(self.ram)
        ram[place["end"] - 1] ^= 0xFF
        with self.assertRaisesRegex(B.BlockError, "is not in the snapshot"):
            B.placement(B.EXE, bytes(ram), bases)

    def test_other_exe_refused(self):
        keep = TEST / "other" / (B.TAG + "_exe")
        keep.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(B.REF_EXE, keep / "FD2.EXE")
        with self.assertRaisesRegex(B.BlockError, "is not the coverage build"):
            B.read_run(TEST / "other" / B.TAG)


if __name__ == "__main__":
    unittest.main()
