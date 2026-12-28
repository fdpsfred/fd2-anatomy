"""Tests for the function-level emulation differential: symbols.py, layout.py, emu.py, EmuRun.java,
EmuSymbols.java.

    python tools/emu/test_emu.py

Needs DOSBox-X, Watcom, LLVM (the key injector) and the live Ghidra with FD2.LE open. Every run
builds the rebuild from src/ and snaps the CH02 battle-start save on both sides into an emptied
workspace/emu/test/; nothing is assumed to exist there.

What the tools produce is checked against data they do not use: the link addresses in the
src/include/ address comments, the RNG seed tools/wgd read from the same snapshot, the snapshot's own bytes
(every live-in byte must be what the RAM held), and a run repeated alone (runs are independent).
"""
from __future__ import annotations

import contextlib
import gzip
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import emu  # noqa: E402
import layout as L  # noqa: E402
import symbols as Y  # noqa: E402

snapshot = emu.snapshot
TEST = REPO / "workspace" / "emu" / "test"
SNAP = TEST / "snap"
CH = 2
LIVE = {}
MAGIC = """```emu
function fd2_calc_magic_damage
returns value
snapshots 2
arg 0-3
arg 0-3
seed 0-1
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
```
"""
SPELL_EFFECT = "data_fd2_battle_spell_effect_table"     # +0 power, +2 hit rate of spell 0


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    failed = emu.snap([CH], list(emu.SIDES), snap_dir=SNAP, jobs=2)
    if failed:
        raise RuntimeError("snap failed: %s" % failed)
    objs = {"orig": snapshot.le_objects(emu.dosrun.ORIGINAL_EXE),
            "rebuild": snapshot.le_objects(SNAP / "rebuild" / "FD2.EXE")}
    osyms = Y.from_ghidra((SNAP / "orig_symbols.tsv").read_text(encoding="utf-8"), objs["orig"])
    LIVE["objs"] = objs
    LIVE["syms"] = {"orig": osyms,
                    "rebuild": Y.load_map(SNAP / "rebuild" / "fd2.map", objs["rebuild"], osyms)}


def run_kept(*args, wait_s: float = 600, **kw) -> dict:
    """emu.run_function on one chapter, for a test of the kept original's output: nothing is kept
    while Ghidra has unsaved changes (origout.py), and another piece of work may have some, so the
    run is repeated until they are saved."""
    end = time.time() + wait_s
    while True:
        rep = emu.run_function(*args, **kw)[CH]
        if rep["original"] != "produced unsaved":
            return rep
        if time.time() > end:
            raise AssertionError("Ghidra still has unsaved changes after %d s: save FD2.LE" % wait_s)
        time.sleep(10)


def side(name: str, spec: emu.Spec) -> emu.Side:
    return emu.Side(name, CH, LIVE["syms"][name], spec, SNAP)


def ram(name: str) -> bytes:
    with gzip.open(emu.snap_path(SNAP, name, CH, ".ram.gz")) as f:
        return f.read()


class SymbolsTest(unittest.TestCase):
    def test_original_symbols_with_a_relative_path(self):
        # Ghidra writes the file: a relative path is this process's, not Ghidra's
        with tempfile.TemporaryDirectory() as d, contextlib.chdir(d):
            syms = emu.original_symbols(Path("orig_symbols.tsv"),
                                        snapshot.le_objects(emu.dosrun.ORIGINAL_EXE))
            self.assertTrue(Path(d, "orig_symbols.tsv").is_file())
        self.assertTrue(syms.addr("main"))

    OBJS = [snapshot.LEObject(1, 0x10000, 0x1000, b""), snapshot.LEObject(2, 0x50000, 0x100, b"")]

    def test_ghidra_dump(self):
        dump = "\n".join(["F\tf1\t10000", "F\tf2\t10010",
                          "D\tdata_fd2_a\t50000\t10", "L\tinner\t50004",     # inside a: a wins
                          "L\tdata_fd2_b\t50020",                            # to the next item
                          "D\tdata_fd2_c\t50030\t4", "L\tlast\t500f0"])      # to the object end
        s = Y.from_ghidra(dump, self.OBJS)
        self.assertEqual(s.name(0x50004), ("data_fd2_a", 4))
        self.assertEqual(s.name(0x5000F), ("data_fd2_a", 0xF))
        self.assertIsNone(s.name(0x50010))
        self.assertEqual(s.name(0x5002F), ("data_fd2_b", 0xF))
        self.assertIsNone(s.name(0x50034))
        self.assertEqual(s.name(0x500FF), ("last", 0xF))
        self.assertEqual(s.function(0x10015), ("f2", 5))
        self.assertEqual(s.addr("f1"), 0x10000)
        with self.assertRaises(KeyError):
            s.addr("inner")
        with self.assertRaises(ValueError):
            Y.from_ghidra("X\tq\t1", self.OBJS)

    def test_map(self):
        orig = Y.from_ghidra("D\tdata_fd2_t\t50000\t8", self.OBJS)
        text = "\n".join(["0001:00000020  fn_a", "0002:00000010  data_fd2_t",
                          "0002:00000040+ alias", "0002:00000040  data_fd2_t2",
                          "0000:00001234  _fltused_", "0002:00000080* tail"])
        s = Y.from_map(text, self.OBJS, Y.from_ghidra("D\tdata_fd2_t2\t50000\t40", self.OBJS))
        self.assertEqual(s.functions, {"fn_a": 0x10020})
        self.assertEqual(s.name(0x50040), ("data_fd2_t2", 0))           # the name the original has
        self.assertEqual(s.name(0x5007F), ("data_fd2_t2", 0x3F))
        self.assertEqual(s.name(0x500FF), ("tail", 0x7F))
        s = Y.from_map(text, self.OBJS, orig)
        self.assertEqual(s.name(0x50017), ("data_fd2_t", 7))            # the original's length
        self.assertIsNone(s.name(0x50018))
        self.assertEqual(s.name(0x5003F), None)

    def test_real_against_globals_h(self):
        decl = snapshot.declarations()
        for n, (width, va) in decl.items():
            with self.subTest(n):
                self.assertEqual(LIVE["syms"]["orig"].addr(n), va)
                self.assertEqual(LIVE["syms"]["orig"].name(va), (n, 0))
                ra = LIVE["syms"]["rebuild"].addr(n)
                self.assertEqual(LIVE["syms"]["rebuild"].name(ra), (n, 0))
                self.assertEqual(LIVE["syms"]["rebuild"].name(ra + width - 1), (n, width - 1))


class LayoutTest(unittest.TestCase):
    def locate(self, name, data):
        exe = emu.dosrun.ORIGINAL_EXE if name == "orig" else SNAP / "rebuild" / "FD2.EXE"
        return L.locate(exe, data, LIVE["syms"][name].addr(L.GETDS))

    def test_snapshot_relocates(self):
        for name in emu.SIDES:
            with self.subTest(name):
                info = json.loads(emu.snap_path(SNAP, name, CH, ".json").read_text(encoding="utf-8"))
                lay, checks = self.locate(name, ram(name))
                self.assertEqual(lay.to_json(), info["objects"])
                ds = int(checks["getds_word"], 16)
                self.assertTrue(set(checks["code_diffs"]) <= {hex(ds), hex(ds + 1)})
                # the seed read through this layout = the seed tools/wgd read from the snapshot
                a = lay.to_linear(LIVE["syms"][name].addr(emu.SEED))
                self.assertEqual(int.from_bytes(ram(name)[a:a + 2], "little"),
                                 info["game_state"][emu.SEED])
                self.assertEqual(info["game_state"][snapshot.CHAPTER], CH - 1)

    def test_corruption_refused(self):
        data = ram("orig")
        lay, _ = self.locate("orig", data)
        code = next(o for o in lay.objects if o.number == 1)
        bad = bytearray(data)
        bad[code.runtime_base + 0x100] ^= 0xFF                  # an instruction byte
        with self.assertRaises(ValueError):
            self.locate("orig", bytes(bad))
        fx = L.fixups(emu.dosrun.ORIGINAL_EXE.read_bytes())
        src = min(s for s in fx if code.static_base <= s < code.static_base + code.size)
        bad = bytearray(data)
        bad[code.runtime_base + src - code.static_base] ^= 0x10   # a relocated pointer
        with self.assertRaises(ValueError):
            self.locate("orig", bytes(bad))

    def test_wrong_exe_refused(self):
        with self.assertRaises((ValueError, LookupError)):
            L.locate(SNAP / "rebuild" / "FD2.EXE", ram("orig"),
                     LIVE["syms"]["rebuild"].addr(L.GETDS))


class SideTest(unittest.TestCase):
    def test_a_snapshot_is_checked_before_use(self):
        """The state is read again from the RAM and must be the chapter's idle state and the one
        recorded at snap time; the EXE must be this side's."""
        spec = emu.Spec("fd2_calc_magic_damage", snapshots=[CH])
        for name in emu.SIDES:
            src = SNAP / name
            self.assertEqual(side(name, spec).exe_sha1, emu.sha1(
                emu.dosrun.ORIGINAL_EXE if name == "orig" else src / "FD2.EXE"))
            info = json.loads((src / "idle_ch02.json").read_text(encoding="utf-8"))
            wrong_facts = dict(info, facts=dict(info["facts"], bios_tick=info["facts"]["bios_tick"] + 1))
            for what, state, ch, js, said in (
                    ("facts", "idle", CH, wrong_facts, "does not hold its state"),
                    ("another state", "range", CH, None, "does not hold its state"),
                    ("another chapter", "idle", CH + 1, info, "does not hold its state"),
                    ("another EXE", "idle", CH, dict(info, exe_sha1="0" * 40), "another EXE")):
                with self.subTest(side=name, what=what):
                    d = TEST / "side"
                    shutil.rmtree(d, ignore_errors=True)
                    (d / name).mkdir(parents=True)
                    if name != "orig":
                        shutil.copyfile(src / "FD2.EXE", d / name / "FD2.EXE")
                    base = d / name / ("idle_ch%02d" % ch)
                    shutil.copyfile(src / ("%s_ch02.ram.gz" % state), Path(str(base) + ".ram.gz"))
                    js = js or json.loads((src / ("%s_ch02.json" % state)).read_text(encoding="utf-8"))
                    Path(str(base) + ".json").write_text(json.dumps(js), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, said):
                        emu.Side(name, ch, LIVE["syms"][name], spec, d)


class SpecTest(unittest.TestCase):
    def test_committed_specs(self):
        specs = [p for p in sorted((REPO / "tests" / "emu").glob("*.md")) if p.name != "_index.md"]
        self.assertTrue(specs)
        for p in specs:
            with self.subTest(p.name):
                s = emu.parse_spec(p.read_text(encoding="utf-8"), p.name)
                self.assertEqual(s.function, p.stem)

    def test_parse(self):
        s = emu.parse_spec(MAGIC + "\n```emu\nfunction other\n```\n", "t")
        self.assertEqual((s.function, s.returns, s.snapshots), ("fd2_calc_magic_damage", "value", [2]))
        self.assertEqual(s.args, [[0, 1, 2, 3], [0, 1, 2, 3]])
        self.assertEqual(s.seeds, [0, 1])
        self.assertEqual(s.pointers, {("data_fd2_battle_runtime_char_array_ptr", 0)})
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1-3,30\narg buf\narg 0x10\n"
                           "patch *o+0x4=0a0b  # note\nowner o\npointer *o+8\nreturns void\n```", "t")
        self.assertEqual(s.snapshots, [1, 2, 3, 30])
        self.assertEqual(s.args, ["buf", [16]])
        self.assertEqual(s.patches, [(True, "o", 4, b"\x0a\x0b")])
        self.assertEqual(s.pointers, {("*o", 8)})
        # several ranges on one line, in the order written: small positive values together with
        # negative ones passed as uint32
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1\narg 0-2,0xFFFFFFFE-0xFFFFFFFF,7\n"
                           "seed 0, 0xFFFF\n```", "t")
        self.assertEqual(s.args, [[0, 1, 2, 0xFFFFFFFE, 0xFFFFFFFF, 7]])
        self.assertEqual(s.seeds, [0, 0xFFFF])
        # stubs: a call that is not executed, with what it returns
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1\narg buf\nstub a\nstub b eax=0x10\n"
                           "stub c eax=buf0\nstub d alloc\nstub e dat\n```", "t")
        self.assertEqual(s.stubs, [("a", "plain", None), ("b", "eax", 16), ("c", "eax", ("buf", 0)),
                                   ("d", "alloc", None), ("e", "dat", None)])
        for bad in ["```emu\nfunction f\nsnapshots 1\nstub\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a plain\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a eax\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a eax=1-2\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a eax=0x100000000\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a eax=buf0\n```",      # no `arg buf`
                    "```emu\nfunction f\nsnapshots 1\nstub a alloc 1\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub a\nstub a eax=1\n```",
                    "```emu\nfunction f\nsnapshots 1\nstub f\n```",                # the function itself
                    "```emu\nfunction f\nsnapshots 1\narg 0-2,2-3\n```",        # 2 twice
                    "```emu\nfunction f\nsnapshots 1\narg 0-2,\n```",
                    "```emu\nfunction f\nsnapshots 1\narg 0-0x100000000\n```",  # not 32 bits
                    "```emu\nfunction f\nsnapshots 1\narg -1\n```",
                    "```emu\nfunction f\nsnapshots 1\nseed 0,0x10000\n```",
                    "```emu\nfunction f\nsnapshots 1\nseed 0x10000,0\n```","no block", "```emu\nreturns void\n```", "```emu\nfunction f\n```",
                    "```emu\nfunction f\nsnapshots 31\n```", "```emu\nfunction f\nsnapshots 1\nfoo 1\n```",
                    "```emu\nfunction f\nsnapshots 1\nseed 0-65536\n```",
                    "```emu\nfunction f\nsnapshots 1\nreturns int\n```",
                    "```emu\nfunction f\nsnapshots 1\narg 3-1\n```",
                    "```emu\nfunction f\nsnapshots 1\npointer *o+0\n```",
                    "```emu\nfunction f\nsnapshots 1\npatch x=00\n```",
                    # a buffer patch names the buffer of an `arg buf` line and stays inside it
                    "```emu\nfunction f\nsnapshots 1\narg buf\npatch buf1+0=00\n```",
                    "```emu\nfunction f\nsnapshots 1\narg 3\npatch buf0+0=00\n```",
                    "```emu\nfunction f\nsnapshots 1\narg buf\npatch *buf0+0=00\n```",
                    "```emu\nfunction f\nsnapshots 1\narg buf\npatch buf0+0xfffff=0000\n```"]:
            with self.subTest(bad):
                with self.assertRaises(ValueError):
                    emu.parse_spec(bad, "t")

    def test_run_keys(self):
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1\narg 1-2\narg buf\nseed 5-6\n```", "t")
        keys = emu.run_keys(s)
        self.assertEqual([k for k, _, _ in keys], ["1,buf1,5", "1,buf1,6", "2,buf1,5", "2,buf1,6"])
        self.assertEqual(keys[0][1], [1, emu.RAM_SIZE + emu.BUF_STRIDE])
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1\n```", "t")
        self.assertEqual(emu.run_keys(s), [("-", [], None)])
        s = emu.parse_spec("```emu\nfunction f\nsnapshots 1\narg 1,0xFFFFFFFF\narg 0-1\n```", "t")
        self.assertEqual([(k, v) for k, v, _ in emu.run_keys(s)],
                         [("1,0,-", [1, 0]), ("1,1,-", [1, 1]),
                          ("ffffffff,0,-", [0xFFFFFFFF, 0]), ("ffffffff,1,-", [0xFFFFFFFF, 1])])

    def test_dat_files_are_identified_by_content(self):
        # the original's kept output must not depend on where a checkout keeps the DAT files
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a", Path(d) / "b"
            for x in (a, b):
                x.mkdir()
                (x / "X.DAT").write_bytes(b"content")
            job = lambda x: "entry 1\ndat X.DAT %s\nstub 1 0 0 dat=2\n" % (x / "X.DAT").as_posix()
            run_a, fp_a, restore = emu.dat_canonical(job(a))
            self.assertEqual(run_a, job(a))                     # what runs keeps the path
            self.assertEqual(restore("out"), "out")
            self.assertNotIn(a.as_posix(), fp_a)
            self.assertEqual(fp_a, emu.dat_canonical(job(b))[1])
            (b / "X.DAT").write_bytes(b"changed")
            self.assertNotEqual(fp_a, emu.dat_canonical(job(b))[1])
        plain = "entry 1\ncommon 2 00\nrun 0,- 0\n"
        self.assertEqual(emu.dat_canonical(plain)[1], plain)    # a job without stubs is unchanged

    def test_exceptions(self):
        self.assertIn("data_fd2_battle_pathfind_step_stack", emu.load_exceptions())
        with tempfile.TemporaryDirectory() as d:
            ex = Path(d) / "exceptions"
            ex.mkdir()
            (ex / "a.md").write_text("# a\n\n%s\n\n| 全域 |\n| --- |\n| `data_fd2_x` |\n\n## 其他\n"
                                     % emu.EXCEPTION_SECTION, encoding="utf-8")
            self.assertEqual(emu.load_exceptions(Path(d)), {"data_fd2_x": "a.md"})
            (ex / "b.md").write_text("%s\n\n| 全域 |\n| --- |\n| `_STACKLOW` |\n"
                                     % emu.EXCEPTION_SECTION, encoding="utf-8")
            with self.assertRaises(ValueError):
                emu.load_exceptions(Path(d))
            (ex / "b.md").write_text("%s\n\n| 區塊 |\n| --- |\n| x |\n" % emu.EXCEPTION_SECTION,
                                     encoding="utf-8")
            with self.assertRaises(ValueError):
                emu.load_exceptions(Path(d))


class CompareTest(unittest.TestCase):
    """compare() on hand-made runs over the real snapshots and layouts."""

    @classmethod
    def setUpClass(cls):
        cls.spec = emu.parse_spec(MAGIC, "t")
        cls.a, cls.b = side("orig", cls.spec), side("rebuild", cls.spec)

    def lin(self, s, name, off=0):
        return s.lin(name) + off

    def row(self, w=None, r=None, status="ok", eax="1"):
        return {"status": status, "eax": eax, "steps": 1, "w": w or {}, "r": r or {}}

    def test_classification(self):
        a = self.a
        seed = self.lin(a, emu.SEED)
        self.assertEqual(a.classify(seed), ("game", emu.SEED, 0))
        # outside the snapshot's RAM only what the tool put there is game data: this spec has neither a
        # buffer argument nor an allocating stub, so everything up there is a wild address, counted only
        for wild in (emu.RAM_SIZE, emu.RAM_SIZE + emu.BUF_STRIDE + 5, emu.ARENA + 5, 0x28092810, 0xFFFFFFFF):
            self.assertEqual(a.classify(wild), ("other", emu.WILD_NAME, 0), hex(wild))
        bufs = side("orig", emu.Spec("f", args=[[0], "buf", "buf"], owners=self.spec.owners))
        self.assertEqual(bufs.classify(emu.RAM_SIZE + emu.BUF_STRIDE + 5), ("game", "buf1", 5))
        self.assertEqual(bufs.classify(emu.RAM_SIZE + 3 * emu.BUF_STRIDE - 1), ("game", "buf2", emu.BUF_STRIDE - 1))
        self.assertEqual(bufs.classify(emu.RAM_SIZE + 5), ("other", emu.WILD_NAME, 0))        # argument 0 is a value
        self.assertEqual(bufs.classify(emu.RAM_SIZE + 3 * emu.BUF_STRIDE), ("other", emu.WILD_NAME, 0))
        self.assertEqual(bufs.classify(emu.ARENA + 5), ("other", emu.WILD_NAME, 0))
        blk = a.blocks[0]
        self.assertEqual(a.classify(blk[0] + 0x51), ("game", "*" + blk[2], 0x51))
        self.assertEqual(a.classify(a.lin("stack_low"))[0], "other")
        code = next(o for o in a.layout.objects if o.number == 1)
        self.assertEqual(a.classify(code.runtime_base)[0], "skip")
        self.assertEqual(a.classify(0x1000)[0], "other")

    def test_pointer_tokens_match_across_layouts(self):
        for s in (self.a, self.b):
            p = self.lin(s, "data_fd2_battle_runtime_char_array_ptr")
            raw = {p + k: s.ram[p + k] for k in range(4)}
            game, _ = s.normalise(raw)
            self.assertEqual(game, {("data_fd2_battle_runtime_char_array_ptr", 0):
                                    "&*data_fd2_battle_runtime_char_array_ptr+0"})
            # a partial pointer stays raw bytes
            game, _ = s.normalise({p + 1: s.ram[p + 1]})
            self.assertEqual(game, {("data_fd2_battle_runtime_char_array_ptr", 1): "%02X" % s.ram[p + 1]})

    def test_rules(self):
        a, b = self.a, self.b
        K = "0,0,1"                                             # target 0, spell 0, seed 1
        sa, sb = self.lin(a, emu.SEED), self.lin(b, emu.SEED)
        ha, hb = a.blocks[0][0], b.blocks[0][0]
        same = {K: self.row({sa: 1, ha + 0x40: 9}, {ha: a.ram[ha]})}
        same_b = {K: self.row({sb: 1, hb + 0x40: 9}, {hb + 7: b.ram[hb + 7]})}
        rep = emu.compare(self.spec, a, b, same, same_b, {})
        self.assertTrue(rep["ok"], rep)                         # one-sided reads, consistent
        rep = emu.compare(self.spec, a, b, same, {K: self.row({sb: 2, hb + 0x40: 9})}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        rep = emu.compare(self.spec, a, b, same, {K: self.row({sb: 1, hb + 0x40: 9}, eax="2")}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        void = emu.Spec("f", returns="void", owners=self.spec.owners, pointers=self.spec.pointers)
        rep = emu.compare(void, a, b, same, {K: self.row({sb: 1, hb + 0x40: 9}, eax="2")}, {})
        self.assertTrue(rep["ok"])
        byte = emu.Spec("f", returns="8", owners=self.spec.owners, pointers=self.spec.pointers)
        rep = emu.compare(byte, a, b, same, {K: self.row({sb: 1, hb + 0x40: 9}, eax="301")}, {})
        self.assertTrue(rep["ok"])                              # only AL is the value
        rep = emu.compare(byte, a, b, same, {K: self.row({sb: 1, hb + 0x40: 9}, eax="2")}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        rep = emu.compare(self.spec, a, b, same, {K: self.row({hb + 0x40: 9})}, {emu.SEED: "x.md"})
        self.assertTrue(rep["ok"])                              # the exception removes the seed
        self.assertEqual(rep["ignored"], {emu.SEED: 1})
        wrong = {K: self.row({sb: 1, hb + 0x40: 9}, {hb: (b.ram[hb] + 1) & 0xFF})}
        rep = emu.compare(self.spec, a, b, same, wrong, {})
        self.assertEqual(len(rep["input_inconsistent"]), 1)     # read a value a's snapshot lacks
        rep = emu.compare(self.spec, a, b, same, {K: self.row(status="maxsteps@1")}, {})
        self.assertEqual(len(rep["not_ok"]), 1)
        rep = emu.compare(self.spec, a, b, same, {}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)     # a run missing on one side
        other = {K: self.row({sb: 1, hb + 0x40: 9, b.lin("stack_low"): 0})}
        rep = emu.compare(self.spec, a, b, same, other, {})
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["other_out"], {"orig": 0, "rebuild": 1})

    def test_stubbed_calls_and_arena(self):
        a, b = self.a, self.b
        spec = emu.Spec("f", returns="void", stubs=[("malloc", "alloc", None), ("free", "plain", None)])
        a, b = side("orig", spec), side("rebuild", spec)        # the arena is there for a spec that allocates
        self.assertEqual(a.classify(emu.ARENA + 5), ("game", emu.ARENA_NAME, 5))
        self.assertEqual(a.classify(emu.ARENA + emu.ARENA_SIZE - 1), ("game", emu.ARENA_NAME, emu.ARENA_SIZE - 1))
        self.assertEqual(a.classify(emu.ARENA + emu.ARENA_SIZE), ("other", emu.WILD_NAME, 0))   # past the arena
        self.assertEqual(a.classify(emu.ARENA - 1), ("other", emu.WILD_NAME, 0))                 # no buffer argument
        # the extent is EmuRun.java's: it refuses a run that allocates more
        java = (Path(emu.__file__).parent / "EmuRun.java").read_text(encoding="utf-8")
        self.assertIn("ARENA_SIZE = 0x%XL;" % emu.ARENA_SIZE, java)
        K = "0,0,1"                 # a key of the sides' spec (its seed is read from it)
        row = lambda t, w=None, r=None: dict(self.row(w, r), t=t)
        ok = emu.compare(spec, a, b, {K: row("0,1*2")}, {K: row("0,1*2")}, {})
        self.assertTrue(ok["ok"], ok)
        rep = emu.compare(spec, a, b, {K: row("0,1*2")}, {K: row("0,1")}, {})   # one free less
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        self.assertIn("malloc, free*2 | malloc, free", rep["behaviour_mismatch"][0][1][0])
        rep = emu.compare(spec, a, b, {K: row("0,1")}, {K: row("1,0")}, {})     # another order
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        # what a run writes into a block is compared; a block byte only one side read is not
        # checkable (the block's content is not in the snapshot) and is counted
        w = {emu.ARENA + 0x20: 7}
        self.assertTrue(emu.compare(spec, a, b, {K: row("0", w)}, {K: row("0", w)}, {})["ok"])
        rep = emu.compare(spec, a, b, {K: row("0", w)}, {K: row("0", {emu.ARENA + 0x20: 8})}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        rep = emu.compare(spec, a, b, {K: row("0", r={emu.ARENA + 3: 9})}, {K: row("0")}, {})
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["unresolved"], {emu.ARENA_NAME: 1})
        self.assertEqual(emu.stub_trace(spec, ""), "-")
        self.assertEqual(emu.stub_trace(spec, "0,1,0", limit=2), "malloc, free ... (1 more)")

    def test_wild_writes_are_counted_not_compared(self):
        """A heap overrun of the original that ends in writes outside the snapshot's RAM (free() following a
        clobbered block header to an address made of tile coordinates): both sides write a block address of
        their own layout there. That is no game data; it is counted like any other heap byte."""
        a, b = self.a, self.b
        K = "0,0,1"
        sa, sb = self.lin(a, emu.SEED), self.lin(b, emu.SEED)
        wa = {sa: 1, 0x28092810: 0xE0, 0x28092811: 0xFC, 0x28092812: 0x19}
        wb = {sb: 1, 0x28092810: 0xD0, 0x28092811: 0x1C, 0x28092812: 0x20}
        rep = emu.compare(self.spec, a, b, {K: self.row(wa)}, {K: self.row(wb)}, {})
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["other_out"], {"orig": 3, "rebuild": 3})
        # a game byte that differs next to them is still a mismatch
        rep = emu.compare(self.spec, a, b, {K: self.row(wa)}, {K: self.row({**wb, sb: 2})}, {})
        self.assertEqual(len(rep["behaviour_mismatch"]), 1)
        # reads up there are counted too, never a live-in to check
        rep = emu.compare(self.spec, a, b, {K: self.row({sa: 1}, {0x28092810: 5})}, {K: self.row({sb: 1})}, {})
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["other_in"], {"orig": 1, "rebuild": 0})

    def test_one_sided_preset_reads(self):
        """A byte the run itself set before it started (seed, patch) counts at that value."""
        spec = emu.parse_spec(MAGIC.replace("seed 0-1\n", "seed 0-1\npatch %s+0x2=7f\n" % SPELL_EFFECT),
                              "t")
        a, b = side("orig", spec), side("rebuild", spec)
        sa, pa = a.lin(emu.SEED), a.lin(SPELL_EFFECT) + 2
        self.assertNotEqual(a.byte(pa), 0x7F)
        reads = {sa: 1, sa + 1: 0, pa: 0x7F}
        rep = emu.compare(spec, a, b, {"0,0,1": self.row(r=reads)}, {"0,0,1": self.row()}, {})
        self.assertTrue(rep["ok"], rep)
        rep = emu.compare(spec, a, b, {"0,0,0": self.row(r=reads)}, {"0,0,0": self.row()}, {})
        self.assertEqual(len(rep["input_inconsistent"]), 1)     # seed 0 was set, 1 was read

    def test_buffer_patch(self):
        """patch bufN+off gives an input array to a function that takes its address: both sides
        read the patched bytes from the buffer."""
        spec = emu.parse_spec("```emu\nfunction fd2_score_spell_candidate\nreturns value\nsnapshots %d\n"
                              "arg 0\narg 3\narg buf\npatch buf2+0=020001\npatch buf2+0xfffff=7e\n"
                              "owner data_fd2_battle_runtime_char_array_ptr\n"
                              "pointer data_fd2_battle_runtime_char_array_ptr+0\n```" % CH, "t")
        self.assertEqual(spec.patches, [(False, "buf2", 0, b"\x02\x00\x01"), (False, "buf2", 0xFFFFF, b"\x7e")])
        base = emu.RAM_SIZE + 2 * emu.BUF_STRIDE
        for name in emu.SIDES:
            self.assertEqual(side(name, spec).patch_bytes(),
                             {base: 2, base + 1: 0, base + 2: 1, base + 0xFFFFF: 0x7E})
        out = TEST / "out" / "bufpatch"
        rep = emu.run_function(spec, [CH], SNAP, out)[CH]
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["status"], {"orig ok": 1, "rebuild ok": 1})
        for name in emu.SIDES:
            (row,) = emu.read_output(out / ("ch%02d.%s.tsv" % (CH, name))).values()
            self.assertEqual({a - base: v for a, v in row["r"].items() if a >= emu.RAM_SIZE},
                             {0: 2, 1: 0, 2: 1}, name)
        # without the patch every target is unit 0: the buffer reads zero
        plain = emu.Spec(spec.function, snapshots=[CH], args=spec.args, owners=spec.owners,
                         pointers=spec.pointers)
        emu.run_function(plain, [CH], SNAP, TEST / "out" / "bufplain")
        (row,) = emu.read_output(TEST / "out" / "bufplain" / ("ch%02d.orig.tsv" % CH)).values()
        self.assertEqual({a - base: v for a, v in row["r"].items() if a >= emu.RAM_SIZE}, {0: 0, 1: 0, 2: 0})

    def test_token_block_boundary(self):
        s = self.a
        blk = s.blocks[0]
        self.assertEqual(s.token(blk[0] + 4), "&*%s+4" % blk[2])
        self.assertEqual(s.token(blk[1]), "&*%s+%x" % (blk[2], blk[1] - blk[0]))


class GhidraRunTest(unittest.TestCase):
    """EmuRun.java on the live Ghidra."""

    def test_magic_subset_and_mutation(self):
        spec = emu.parse_spec(MAGIC, "t")
        reps = emu.run_function(spec, [CH], SNAP, TEST / "out" / "plain")
        rep = reps[CH]
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["runs"], 32)
        self.assertEqual(rep["status"], {"orig ok": 32, "rebuild ok": 32})
        out = TEST / "out" / "plain"
        for name in emu.SIDES:
            rows = emu.read_output(out / ("ch%02d.%s.tsv" % (CH, name)))
            s = side(name, spec)
            seed = s.lin(emu.SEED)
            for key, r in rows.items():
                for lin, v in r["r"].items():
                    if lin in (seed, seed + 1):
                        self.assertEqual(v, int(key.split(",")[-1], 16) >> (8 * (lin - seed)) & 0xFF)
                    else:
                        self.assertEqual(v, s.byte(lin), "%s %s 0x%X" % (name, key, lin))
        # one run alone gives the same record as inside the batch (runs are independent)
        alone = emu.Spec(spec.function, snapshots=[CH], args=[[3], [3]], seeds=[1],
                         owners=spec.owners, pointers=spec.pointers)
        emu.run_function(alone, [CH], SNAP, TEST / "out" / "alone")
        for name in emu.SIDES:
            a = emu.read_output(TEST / "out" / "alone" / ("ch%02d.%s.tsv" % (CH, name)))
            b = emu.read_output(out / ("ch%02d.%s.tsv" % (CH, name)))
            self.assertEqual(a["3,3,1"], b["3,3,1"])
        # changing spell 0's power in the rebuild's table: only the runs that read the changed bytes may differ
        reb = side("rebuild", spec)
        t = reb.lin(SPELL_EFFECT)
        mut = [(False, SPELL_EFFECT, 0, bytes([(reb.byte(t) + 3) & 0xFF]))]
        rep = emu.run_function(spec, [CH], SNAP, TEST / "out" / "mut", mutate=mut)[CH]
        rows = emu.read_output(TEST / "out" / "mut" / ("ch%02d.rebuild.tsv" % CH))
        readers = {k for k, r in rows.items() if t in r["r"]}
        bad = {k for k, _ in rep["behaviour_mismatch"]} | {k for k, _ in rep["input_inconsistent"]}
        self.assertTrue(readers)
        self.assertTrue(bad)
        self.assertTrue(bad <= readers, (bad, readers))

    def test_stubs_allocate_and_load_real_dat(self):
        """fd2_load_chapter_background_layers in its chapter 18 branch: malloc, two
        fd2_load_dat_resource of FDOTHER.DAT decoded by the real fd2_rle_blit_sprite, free. The
        bytes the function read from the loaded blocks are the bytes of the real file, taken
        here by this test's own reading of the archive."""
        import struct
        hdr = lambda name: int(emu.re.search(r"\b%s\s*=\s*(0x[0-9A-Fa-f]+|\d+)" % name, "".join(
            p.read_text(encoding="utf-8") for p in (REPO / "src" / "include").glob("*.h"))).group(1), 0)
        ch18, top = hdr("CH18"), hdr("FDOTHER_CH18_BG_TOP")
        size = hdr("PARALLAX_BG_WIDTH_CH18_CH28") * hdr("PARALLAX_BG_HEIGHT_CH18")
        text = ("```emu\nfunction fd2_load_chapter_background_layers\nreturns void\nsnapshots %d\n"
                "patch data_fd2_chapter_current_chapter_id+0=%s\nstub malloc alloc\nstub free\n"
                "stub fd2_load_dat_resource dat\nmaxsteps 40000000\n```"
                % (CH, struct.pack("<I", ch18).hex()))
        spec = emu.parse_spec(text, "t")
        out = TEST / "out" / "stubs"
        rep = emu.run_function(spec, [CH], SNAP, out, both=True)[CH]
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["status"], {"orig ok": 1, "rebuild ok": 1})
        d = (emu.shared_cache.game_dir() / "FDOTHER.DAT").read_bytes()
        res = []
        for i in (top, top + 1):
            s, e = struct.unpack_from("<II", d, i * 4 + 6)
            res.append(d[s:e])
        al = lambda n: max(16, (n + 15) & ~15)
        b1 = emu.ARENA + al(size)                   # after the malloc'ed picture
        b2 = b1 + al(len(res[0]))
        for name in emu.SIDES:
            (row,) = emu.read_output(out / ("ch%02d.%s.tsv" % (CH, name))).values()
            self.assertEqual(row["status"], "ok")
            self.assertTrue(emu.stub_trace(spec, row["t"], 99).endswith(
                "malloc, fd2_load_dat_resource*2, free"), row["t"])
            read = {a: v for a, v in row["r"].items() if a >= emu.ARENA}
            self.assertGreater(len(read), 1000)
            for a, v in read.items():               # nothing but the two resources is read
                blk, base = (res[0], b1) if a < b2 else (res[1], b2)
                self.assertGreaterEqual(a, b1)
                self.assertEqual(v, blk[a - base], "%s arena+%x" % (name, a - emu.ARENA))
            self.assertIn(b1, read)
            self.assertIn(b2, read)
            wrote = [a for a in row["w"] if emu.ARENA <= a < b1]
            self.assertGreater(len(wrote), 1000)                    # the decoded picture
            lin = side(name, spec).lin(emu.DAT_SIZE)
            self.assertEqual(bytes(row["w"][lin + k] for k in range(4)), struct.pack("<I", len(res[1])))
        # the same job with no stubs cannot run: the real loader needs DOS
        bare = emu.parse_spec(text.replace("stub fd2_load_dat_resource dat\n", ""), "t")
        rep = emu.run_function(bare, [CH], SNAP, TEST / "out" / "nostub", both=True)[CH]
        self.assertFalse(rep["ok"])
        self.assertEqual(len(rep["not_ok"]), 1)

    def test_cached_original_equals_both(self):
        """Every tests/emu/ spec: with the original's output from the shared cache, the report
        and the original's output are the same as with both sides run."""
        for p in sorted((REPO / "tests" / "emu").glob("*.md")):
            if p.name == "_index.md":
                continue
            with self.subTest(p.name):
                spec = emu.parse_spec(p.read_text(encoding="utf-8"), p.name)
                chs = [c for c in spec.snapshots if c == CH]
                self.assertTrue(chs)
                got = {}
                for mode, both in (("both", True), ("first", False), ("cached", False)):
                    out = TEST / "out" / "cache" / mode / p.stem
                    rep = run_kept(spec, chs, SNAP, out, both=both)
                    self.assertTrue(rep["ok"], rep)
                    got[mode] = (rep.pop("original"), json.loads(json.dumps(rep)),
                                 (out / ("ch%02d.orig.tsv" % CH)).read_bytes())
                self.assertEqual(got["both"][0], "run")
                self.assertIn(got["first"][0], ("cached", "produced"))
                self.assertEqual(got["cached"][0], "cached")
                for mode in ("first", "cached"):
                    self.assertEqual(got[mode][1], got["both"][1], mode)
                    self.assertEqual(got[mode][2], got["both"][2], mode)


if __name__ == "__main__":
    unittest.main(verbosity=2)
