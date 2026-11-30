"""Tests for the block-coverage build (blockcov.py).

    python tools/wgd/test_blockcov.py [-k UnitHandler|UnitStarts|BuildChecks|Live]

Every run builds the reference and the coverage build afresh (blockcov.build(), needs DOSBox-X and
Watcom). Live also runs a short case (the CH01 battle-start save, load and one Esc) on the
coverage build into an emptied workspace/wgd/test_blockcov/; nothing is assumed to exist there.

What the tool produces is checked against data it does not use where there is such data: the
init routine and the handler are the very assembled machine code, run under the Unicorn
emulator (a flat GDT, the DPMI exception frame, int 31h answered by a hook) over the reference
build's real _TEXT bytes; the start table and the start bitmap are read back from the linked
EXE; the start rules are checked against code_compare's own walk and the jump-table bytes of
the image. Every check of build() and read_run() is shown to reject an injected error.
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


def fresh(which: str) -> B.CC.Build:
    """A Build of the same files whose image and fixups a test may change."""
    b = copy.copy(BUILT[which])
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

    def test_starts_within_code_compare_walk(self):
        """Every walked instruction of a function is one code_compare walks for it (which also
        starts at every fixup target of the window); the instructions only code_compare walks
        start at the one unreached target, the CRT routine check_unreached allows."""
        R, st = BUILT["R"], BUILT["starts"]
        extra = set()
        for fn in st["functions"]:
            _, order = B.function_blocks(R, fn)
            full = R.walk(fn)
            self.assertLessEqual(set(order), set(full), fn)
            extra |= set(full) - set(order)
        roots = {a for a, _, _ in st["unreached"]}
        self.assertTrue(roots)
        reach = set()
        for a, fn, _ in st["unreached"]:
            reach |= set(R.walk_from(R.functions[fn][0], [a]))
        self.assertEqual(extra, reach & extra)
        self.assertTrue(roots <= extra)

    def test_jump_table_targets_are_starts(self):
        """Read independently from the image: a dword at a fixup position whose own target is a
        fixup position starts a table; every entry of a table some walked instruction refers to
        is a start of that function."""
        R, st = BUILT["R"], BUILT["starts"]
        tables = 0
        for fn, leaders in st["functions"].items():
            _, order = B.function_blocks(R, fn)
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
        self.assertEqual(len(st["functions"]), len([n for n in R.functions if B.covread.is_game_function(n)]))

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
        self.assertEqual(out["bases"], B.reference_bases())

    def test_planted_bytes_in_the_snapshot(self):
        """Every start not yet run still holds INT 3, every start run holds its byte again."""
        hits = set(self.out["hits"])
        R = BUILT["R"]
        for a in sorted(BUILT["starts"]["owners"]):
            b = self.ram[self.reader.at(self.ram, a)]
            self.assertEqual(b, R.image.img[a] if a in hits else 0xCC, hex(a))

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

    def test_bases_checked(self):
        ref = B.reference_bases()
        B.check_bases(dict(ref), ref)
        moved = dict(ref)
        k = sorted(moved)[-1]
        moved[k] += 0x1000
        with self.assertRaisesRegex(B.BlockError, "physical object addresses"):
            B.check_bases(moved, ref)

    def test_other_exe_refused(self):
        keep = TEST / "other" / (B.TAG + "_exe")
        keep.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(B.REF_EXE, keep / "FD2.EXE")
        with self.assertRaisesRegex(B.BlockError, "is not the coverage build"):
            B.read_run(TEST / "other" / B.TAG)


if __name__ == "__main__":
    unittest.main()
