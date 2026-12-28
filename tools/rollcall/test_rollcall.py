"""Tests for the roll-call of the judges' records, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/rollcall/test_rollcall.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run collects afresh into emptied
directories under workspace/rollcall/test/ and only reads what it wrote itself.

Records used: the real records in rebuild_info/records/ and the judge-written classification records
of the trial (tools/rollcall/testdata/classify/, see tools/rollcall/_index.md). Untouched, they must
pass; each injected error (made on a copy) must be caught with the expected message and with no other
failure. The facts of RollcallFacts.java are cross-checked against data the tool does not use: the
real game file fd2_game_files/FD2.LE disassembled with capstone, the exits of tools/frame/, and the
per-access address facts of tools/evidence/.
"""
from __future__ import annotations

import collections
import contextlib
import copy
import csv
import io
import json
import re
import shutil
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

from capstone import x86

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "worklist"))
sys.path.insert(0, str(HERE.parents[0] / "frame"))
import rollcall as R  # noqa: E402
import frame  # noqa: E402
from test_worklist import body_ranges, disassemble, le_image  # noqa: E402

WORK = R.WORK / "test"
TESTDATA = HERE / "testdata"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
LEAF = "fd2_debug_print_ans_and_length"
INIT = "fd2_init_runtime_char_for_battle"
HIT = "fd2_calculate_combat_hit_outcome"
BASE = "fd2_get_char_base_entry"
STACK = {"ESP", "SP"}
GPR = {"EAX": "EAX", "AX": "EAX", "AL": "EAX", "AH": "EAX", "EBX": "EBX", "BX": "EBX", "BL": "EBX", "BH": "EBX",
       "ECX": "ECX", "CX": "ECX", "CL": "ECX", "CH": "ECX", "EDX": "EDX", "DX": "EDX", "DL": "EDX", "DH": "EDX",
       "ESI": "ESI", "SI": "ESI", "EDI": "EDI", "DI": "EDI", "EBP": "EBP", "BP": "EBP"}


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def run_main(args: list[str]) -> int:
    with contextlib.redirect_stdout(io.StringIO()):
        return R.main(args)


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def records_copy(name: str, with_testdata: bool = True) -> Path:
    """A records directory: the real records plus (optionally) the trial classification records."""
    d = fresh(name)
    shutil.copytree(R.RECORDS, d)
    if with_testdata:
        for p in (TESTDATA / "classify").glob("*.tsv"):
            shutil.copy(p, d / "classify" / p.name)
    return d


def load_tsv(p: Path) -> list[dict]:
    head, rows = R.read_tsv_exact(p)
    return [{c: r.get(c, "") for c in head} for r in rows]


def save_tsv(p: Path, rows: list[dict], cols=R.CLASSIFY_COLS) -> None:
    with p.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(r.get(c, "") for c in cols) + "\n")


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        # the real records are rolled as they stand after the vocabulary design: with --overlap
        a, b = fresh("run_a"), fresh("run_b")
        rc = run_main(["--out", str(a), "--overlap"])
        run_main(["--out", str(b), "--overlap"])
        shared = {"a": a, "rc": rc, "files_a": files_under(a), "files_b": files_under(b)}
        rep = (a / "evidence" / "report.txt").read_text(encoding="utf-8")
        esum = re.search(r"^script: (.*)$", rep, re.M).group(1)
        fsum = re.search(r"^collection: .*; (instrs=.*)$", (a / "report.txt").read_text(encoding="utf-8"), re.M).group(1)
        shared["fx"] = R.load(a, [], esum, fsum)
        shared["headers"] = R.header_identifiers()
        Base._shared = shared
        for k, v in shared.items():
            setattr(cls, k, v)

    def roll(self, rec: Path, complete=None, fx=None):
        return R.rollcall(fx or self.fx, rec, set(complete or ()), self.headers)


class Collection(Base):
    """The real collection and the facts of RollcallFacts.java."""

    def test_main_succeeds_on_the_real_records(self):
        self.assertEqual(self.rc, 0)
        self.assertTrue((self.a / "report.txt").read_text(encoding="utf-8").rstrip().endswith("failures 0"))

    def test_two_runs_are_byte_identical(self):
        self.assertEqual(sorted(self.files_a), sorted(self.files_b))
        for name in self.files_a:
            with self.subTest(file=name):
                self.assertEqual(self.files_a[name], self.files_b[name])

    def test_files_are_utf8_with_lf_only(self):
        mine = [n for n in self.files_a if not n.startswith("evidence/")]
        self.assertGreater(len(mine), 5)
        for name in mine:
            with self.subTest(file=name):
                data = self.files_a[name]
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_columns_are_the_documented_ones(self):
        doc = (HERE / "_index.md").read_text(encoding="utf-8")
        out = doc[doc.index("## 輸出"):doc.index("## 測試")]
        documented = {}
        for m in re.finditer(r"^\| `([a-z_/]+\.tsv)` \| `([a-z_]+(?: [a-z_]+)+)`", out, re.M):
            documented[m.group(1)] = m.group(2).split()
        want = {"closed_facts.tsv": R.CLOSED_COLS, "stack_copies.tsv": R.COPY_COLS,
                "shared_tails.tsv": R.TAIL_COLS, "facts/instrs.tsv": ("instr", "len", "func", "succs", "text"),
                "facts/stackcopy.tsv": ("func", "instr", "regs", "text")}
        self.assertEqual(sorted(documented), sorted(want))
        for name, cols in want.items():
            self.assertEqual(documented[name], list(cols))
            self.assertEqual(self.files_a[name].decode("utf-8").split("\n", 1)[0].split("\t"), list(cols))

    def test_the_real_leaf_record_is_complete_and_cites_its_stack_copies(self):
        res = R.rollcall(self.fx, R.RECORDS, set(), self.headers, overlap=True)
        self.assertEqual(res.fails, [])
        self.assertIn(LEAF, res.funcs_with_classify)
        self.assertIn(LEAF, res.judgments)
        mine = [c for c in res.copies if c["func"] == LEAF]
        self.assertTrue(mine)
        self.assertTrue(all(c["checked"] == "yes" and c["cited"] for c in mine))
        # a leaf: no direct call to a game function from its body
        body = [a for a, r in self.fx.instrs.items() if r["func"] == LEAF]
        for a in body:
            t = self.fx.instrs[a]["text"]
            m = re.match(r"CALL 0x([0-9a-f]+)$", t)
            if m:
                self.assertEqual(self.fx.instrs.get(int(m.group(1), 16), {}).get("func", ""), "", t)

    def test_closed_facts_match_an_independent_reading(self):
        res = self.roll(R.RECORDS)
        imm = {k: r["fact"] for k, r in self.fx.imm.items() if r["fact"]}
        self.assertEqual({k: v for k, v in res.closed.items() if k.startswith("I:")}, imm)
        # direct addresses: the three conditions per access, from addr_raw.tsv (one row per access)
        per_key = collections.defaultdict(list)
        for r in R.universe.read_tsv(self.a / "evidence" / "addr_raw.tsv"):
            if r["kind"] in ("ABSR", "ABSW"):
                per_key[f"M:{r['instr']}:{'R' if r['kind'] == 'ABSR' else 'W'}"].append(r)
        want = set()
        for k, rows in per_key.items():
            if self.fx.addr[k]["via"] != "direct":
                continue
            ok = True
            for r in rows:
                dyn = r["dynamic"].split(",") if r["dynamic"] else []
                label = r["labels"] != "" or any(d.split("@+")[-1] == "0" for d in dyn)
                alone = r["inner"] == "" and all(d.split("@+")[-1] == "0" for d in dyn)
                start = r["item"] == "" or r["item"].split("@")[-1].split("+")[1].split("/")[0] == "0x0"
                ok = ok and label and alone and start
            if ok:
                want.add(k)
        self.assertEqual({k for k, v in res.closed.items() if v == "fact_direct_addr"}, want)

    def test_body_instructions_match_capstone(self):
        image = le_image(GAME_LE.read_bytes())
        ranges = body_ranges(fresh("bodies") / "bodies.tsv")
        self.cap = {}
        for f, rs in ranges.items():
            for lo, hi in rs:
                for ins in disassemble(image, lo, hi - lo + 1):
                    self.cap[ins.address] = (f, ins)
        mine = {a: r["func"] for a, r in self.fx.instrs.items() if r["func"]}
        self.assertEqual(set(mine), set(self.cap))
        for a, f in mine.items():
            self.assertEqual(f, self.cap[a][0])
            self.assertEqual(int(self.fx.instrs[a]["len"]), self.cap[a][1].size, f"{a:08x}")
        Collection.capmap = self.cap

    def test_stack_copies_match_capstone(self):
        if not hasattr(Collection, "capmap"):
            self.test_body_instructions_match_capstone()
        cap = Collection.capmap
        ebp_frame = {f for f, ins in cap.values() if ins.mnemonic == "mov" and ins.op_str == "ebp, esp"}
        want = {}
        for a, (f, ins) in cap.items():
            ops = ins.operands
            if not ops or ops[0].type != x86.X86_OP_REG:
                continue
            dest = GPR.get(ins.reg_name(ops[0].reg).upper())
            if dest is None or not (ops[0].access & 2):            # CS_AC_WRITE
                continue
            stack = STACK | ({"EBP", "BP"} if f in ebp_frame else set())
            if ins.mnemonic in ("xor", "sub") and len(ops) == 2 and ops[1].type == x86.X86_OP_REG \
                    and ops[0].reg == ops[1].reg:
                continue                                           # x XOR x, x - x: always 0
            if ins.mnemonic in ("push", "pop", "call", "ret"):
                continue
            hit = False
            for i, o in enumerate(ops):
                if o.type == x86.X86_OP_REG and ins.reg_name(o.reg).upper() in stack and (i > 0 or o.access & 1):
                    hit = True
                if o.type == x86.X86_OP_MEM and ins.mnemonic == "lea":
                    regs = {ins.reg_name(r).upper() for r in (o.mem.base, o.mem.index) if r}
                    hit = hit or bool(regs & stack)
            if hit:
                want[a] = (f, dest)
        got = {int(c["instr"], 16): (c["func"], c["regs"]) for c in self.fx.copies}
        self.assertEqual(sorted(got), sorted(want))
        for a in got:
            self.assertEqual(got[a], want[a], f"{a:08x}")

    def test_shared_tails_cover_the_mid_body_exits_of_tools_frame(self):
        d = fresh("frame")
        frame.collect_fresh(d)
        exits = R.universe.read_tsv(d / "exits.tsv")
        game = set(self.fx.entries)
        targets = {r["to"] for r in exits if r["to_is_entry"] == "0" and r["to_host"] in game}
        res = self.roll(R.RECORDS)
        tails = {t["target"]: t for t in res.tails}
        self.assertTrue(targets)
        self.assertLessEqual(targets, set(tails))
        for t, row in tails.items():
            ti = int(t, 16)
            self.assertEqual(self.fx.instrs[ti]["func"], row["owner"])
            self.assertNotEqual(self.fx.entries[row["owner"]], ti)
            for e in row["entrants"].split(","):
                src = [a for a, r in self.fx.instrs.items() if r["func"] == e and t in r["succs"].split(",")]
                self.assertTrue(src, (t, e))
            self.assertEqual(row["only_closed_facts"] == "yes",
                             all(x.split("=")[1] != "open" for x in row["keys"].split(",") if x))
            self.assertIn(t, row["instrs"].split(","))


class Injecting(Base):
    """A clean copy of the records (real records plus the trial records) and the injection helpers.
    The real records of keys that the vocabulary design turned into direct-address closed facts
    (kept under --overlap) are taken out of the copy, so that it passes the roll-call without the
    option, as records written before any data definition changes do."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.clean = records_copy("clean")
        kept = R.rollcall(cls.fx, cls.clean, set(), cls.headers, overlap=True)
        assert kept.fails == [], kept.fails[:3]
        cls.dropped = sorted(o["key"] for o in kept.overlaps)
        for k in cls.dropped:
            q = cls.clean / "classify" / kept.recs[k]["_file"]
            lines = q.read_text(encoding="utf-8").split("\n")
            hit = [i for i, l in enumerate(lines) if l.split("\t")[0] == k]
            assert len(hit) == 1, k
            del lines[hit[0]]
            q.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        cls.trial = {f"{p.stem}" for p in (TESTDATA / "classify").glob("*.tsv")}
        init = load_tsv(cls.clean / "classify" / f"{INIT}.tsv")
        cls.mem = next(r["key"] for r in init if r["key"].startswith("M:") and r["class"] == "struct_field")
        res = R.rollcall(cls.fx, cls.clean, set(), cls.headers)
        cls.closed = res.closed

    def inject(self, name: str, fn, complete=None) -> list[str]:
        d = fresh(f"case_{name}")
        shutil.copytree(self.clean, d)
        fn(d)
        return self.roll(d, complete).fails

    def caught(self, fails, want, allow=()):
        hit = [f for f in fails if want in f]
        other = [f for f in fails if want not in f and not any(x in f for x in allow)]
        self.assertTrue(hit, f"expected {want!r} in {fails}")
        self.assertEqual(other, [])

    def edit(self, func, which, **chg):
        def f(d):
            p = d / "classify" / f"{func}.tsv"
            rows = load_tsv(p)
            hit = [r for r in rows if r["key"] == which]
            self.assertEqual(len(hit), 1, which)
            hit[0].update(chg)
            save_tsv(p, rows)
        return f

    def add(self, func, row):
        def f(d):
            p = d / "classify" / f"{func}.tsv"
            rows = load_tsv(p)
            rows.append({c: row.get(c, "") for c in R.CLASSIFY_COLS})
            save_tsv(p, rows)
        return f



class TrialRecords(Injecting):
    """The 19 injected errors of the trial (test_01 to test_19), on the trial records, and the other checks
    of the classification records."""

    def test_untouched_records_pass(self):
        self.assertEqual(self.roll(self.clean).fails, [])

    def test_01_empty_basis(self):
        self.caught(self.inject("01", self.edit(INIT, self.mem, basis="")), "empty basis")

    def test_02_basis_not_an_instruction_start(self):
        a = int(self.mem.split(":")[1], 16) + 1
        self.caught(self.inject("02", self.edit(INIT, self.mem, basis=f"{a:08x}")), "is not an instruction start")

    def test_03_basis_not_an_address(self):
        self.caught(self.inject("03", self.edit(INIT, self.mem, basis="see above")), "is not an address or range")

    def test_04_basis_range_descending(self):
        self.caught(self.inject("04", self.edit(INIT, self.mem, basis="00010c7f-00010c69")), "descending")

    def test_05_empty_target(self):
        self.caught(self.inject("05", self.edit(INIT, self.mem, target="")), "empty target")

    def test_06_empty_judge(self):
        self.caught(self.inject("06", self.edit(INIT, self.mem, judge="")), "empty judge")

    def test_07_unknown_class(self):
        self.caught(self.inject("07", self.edit(INIT, self.mem, **{"class": "pointer_global"})), "not in the vocabulary")

    def test_08_script_judge(self):
        self.caught(self.inject("08", self.edit(INIT, self.mem, judge="script")), "judge 'script'")

    def test_09_stale_key(self):
        a = int(self.mem.split(":")[1], 16) + 1
        self.caught(self.inject("09", self.edit(INIT, self.mem, key=f"M:{a:08x}:R")), "stale",
                    allow=("keys that are not closed facts unrecorded",))

    def test_10_duplicate_key(self):
        row = next(r for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["key"] == self.mem)
        self.caught(self.inject("10", self.add(HIT, row)), "duplicate", allow=(f"the key is in {INIT}, not {HIT}",))

    def test_11_missing_key(self):
        def f(d):
            p = d / "classify" / f"{INIT}.tsv"
            save_tsv(p, [r for r in load_tsv(p) if r["key"] != self.mem])
        self.caught(self.inject("11", f), "keys that are not closed facts unrecorded")

    def test_12_closed_fact_recorded(self):
        k = next(k for k, v in self.closed.items() if v == "fact_stack_adj" and self.fx.keys[k].func == INIT)
        self.caught(self.inject("12", self.add(INIT, {"key": k, "class": "plain_value", "target": "x",
                                                      "basis": k.split(":")[1], "judge": "agent"})),
                    "closed fact fact_stack_adj; closed facts are not recorded")

    def test_13_fixup_recorded(self):
        k = next(k for k, v in self.closed.items() if v == "fact_fixup" and self.fx.keys[k].func == BASE)
        self.caught(self.inject("13", self.add(BASE, {"key": k, "class": "global", "target": "x",
                                                      "basis": k.split(":")[1], "judge": "agent"})),
                    "closed fact fact_fixup; closed facts are not recorded")

    def test_14_fact_class_without_the_fact(self):
        self.caught(self.inject("14", self.edit(INIT, "I:00010c61:1", **{"class": "fact_stack_adj"})),
                    "class 'fact_stack_adj' not in the vocabulary")

    def test_15_fact_class_on_a_memory_key(self):
        self.caught(self.inject("15", self.edit(INIT, self.mem, **{"class": "fact_fixup"})),
                    "class 'fact_fixup' not in the vocabulary")

    def test_16_range_malformed(self):
        self.caught(self.inject("16", self.edit(INIT, "I:00010f73:1", range="6 bytes")), "malformed")

    def test_17_range_length_key_not_in_the_universe(self):
        self.caught(self.inject("17", self.edit(INIT, "I:00010f73:1", range="len=I:00010f6c:0")), "not in the universe")

    def test_18_range_length_key_pending(self):
        self.caught(self.inject("18", self.edit(INIT, "I:00010f73:1", range="len=I:00010ca3:0")), "still pending")

    def test_19_range_length_key_in_another_function(self):
        self.caught(self.inject("19", self.edit(INIT, "I:00010f73:1", range="len=I:00029fbe:1")),
                    f"is in {HIT}")

    # -- new checks on classification records ---------------------------------------------------

    def test_direct_address_fact_recorded(self):
        k = next(k for k, v in self.closed.items() if v == "fact_direct_addr" and self.fx.keys[k].func == INIT)
        self.caught(self.inject("direct", self.add(INIT, {"key": k, "class": "global", "target": "x",
                                                          "basis": k.split(":")[1], "judge": "agent"})),
                    "closed fact fact_direct_addr; closed facts are not recorded")

    # -- --overlap: a record of a key that became a direct-address closed fact -------------------

    def overlap(self, name: str, k: str, target: str, overlap: bool = True) -> R.Result:
        d = fresh(f"case_{name}")
        shutil.copytree(self.clean, d)
        func = self.fx.keys[k].func
        self.add(func, {"key": k, "class": "global", "target": target, "basis": k.split(":")[1], "judge": "agent"})(d)
        return R.rollcall(self.fx, d, set(), self.headers, overlap=overlap)

    def test_overlap_naming_the_object_passes(self):
        k = next(k for k, v in self.closed.items() if v == "fact_direct_addr" and self.fx.keys[k].func == INIT)
        objs = R.closed_fact_objects(self.fx, k)
        # the objects are the stored labels at the address and the item holding it (evidence columns)
        rows = self.fx.direct[k]
        want = {x for r in rows for x in r["labels"].split(",") if x} | {r["item"].split("@")[0] for r in rows if r["item"]}
        want |= {re.split(r"[\[+.]", d[:-3])[0] for r in rows for d in r["dynamic"].split(",") if d.endswith("@+0")}
        self.assertEqual(objs, want - {""})
        name = sorted(objs)[0]
        res = self.overlap("overlap_ok", k, f"`{name}` 的欄位")
        self.assertEqual(res.fails, [])
        self.assertEqual([(o["key"], o["named"]) for o in res.overlaps], [(k, name)])
        # a key both closed and recorded is one key: the report counts what is in neither
        rows = [re.fullmatch(r"(\S+)" + r"\s+(-?\d+)" * 6, ln) for ln in res.lines]
        left = {m[1]: int(m[7]) for m in rows if m}
        want = collections.Counter(key.kind for key_, key in self.fx.keys.items()
                                   if key_ not in res.closed and key_ not in res.recs)
        self.assertEqual({x: n for x, n in left.items() if n}, dict(want))

    def test_overlap_naming_another_object_fails(self):
        k = next(k for k, v in self.closed.items() if v == "fact_direct_addr" and self.fx.keys[k].func == INIT)
        res = self.overlap("overlap_bad", k, "`runtime_char` +0x3C")
        self.caught(res.fails, "overlaps the closed fact fact_direct_addr")

    def test_overlap_without_the_flag_is_a_closed_fact_recorded(self):
        k = next(k for k, v in self.closed.items() if v == "fact_direct_addr" and self.fx.keys[k].func == INIT)
        name = sorted(R.closed_fact_objects(self.fx, k))[0]
        res = self.overlap("overlap_noflag", k, f"`{name}`", overlap=False)
        self.caught(res.fails, "closed fact fact_direct_addr; closed facts are not recorded")
        self.assertEqual(res.overlaps, [])

    def test_overlap_does_not_admit_immediate_closed_facts(self):
        k = next(k for k, v in self.closed.items() if v == "fact_stack_adj" and self.fx.keys[k].func == INIT)
        res = self.overlap("overlap_imm", k, "`x`")
        self.caught(res.fails, "closed fact fact_stack_adj; closed facts are not recorded")

    def test_code_identifiers_cover_headers_and_sources(self):
        allc = R.code_identifiers()
        own = R.code_identifiers(R.SRC, ("*.h",))
        self.assertTrue(own <= allc)
        self.assertEqual(own | R.vendor_header_identifiers(), self.headers)
        only_c = allc - own
        self.assertIn("main", only_c)

    def test_vendor_header_identifiers(self):
        # the Watcom headers a src/ file includes with <...>, and the ones they include in turn
        d = fresh("vendor_headers") / "src"
        (d / "sub").mkdir(parents=True)
        (d / "sub" / "a.c").write_text("#include <dos.h>\nint f(void) { return 0; }\n", encoding="utf-8")
        (d / "b.h").write_text('#include "b2.h"\n#include <stddef.h>\n', encoding="utf-8")
        got = R.vendor_header_identifiers(d)
        hdir = R.watcom_h()
        want = set()
        for name in ("dos.h", "i86.h", "stddef.h"):                 # dos.h includes i86.h
            want |= R.text_identifiers(next(p for p in hdir.iterdir() if p.name.lower() == name).read_text(
                encoding="latin-1"))
        self.assertEqual(got, want)
        self.assertNotIn("FILE", got)                           # stdio.h is not included
        self.assertIn("offsetof", got)
        # a header src/ includes that the Watcom H directory does not have stops the roll-call
        (d / "c.c").write_text("#include <no_such_header.h>\n", encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "no_such_header.h"):
            R.vendor_header_identifiers(d)

    def test_overlap_flag_on_the_command_line(self):
        # the base run is made with --overlap: its report says so, and counts the real records that
        # the vocabulary design left on direct-address closed facts, each naming its object
        m = re.search(rb"records overlapping a direct-address closed fact \(--overlap\) (\d+), naming its object (\d+)",
                      self.files_a["report.txt"])
        self.assertTrue(m)
        self.assertEqual((int(m.group(1)), int(m.group(2))), (len(self.dropped), len(self.dropped)))
        # without the option those records are closed facts written into the records
        out = fresh("overlap_cli")
        self.assertEqual(run_main(["--out", str(out)]), 1 if self.dropped else 0)
        rep = (out / "report.txt").read_text(encoding="utf-8")
        self.assertNotIn("(--overlap)", rep)
        self.assertEqual(rep.count("closed fact fact_direct_addr; closed facts are not recorded"), len(self.dropped))

    # -- --transcribed: every named_const target is, as a whole, one src/ writing in backticks ------

    WHOLE_FAIL = re.compile(r"^4\. classify/\S+ (\S+): target .* is not, as a whole, one src/ writing in "
                            r"backticks \(--transcribed\)$", re.S)

    def whole(self, rec: Path, transcribed) -> tuple[R.Result, set[str]]:
        """The roll-call with the option, and the keys it fails for the rule; the option adds no
        other failure to the roll-call without it."""
        res = R.rollcall(self.fx, rec, set(), self.headers, transcribed=transcribed)
        mine = [f for f in res.fails if "(--transcribed)" in f]
        self.assertTrue(all(self.WHOLE_FAIL.match(f) for f in mine), mine[:3])
        self.assertEqual([f for f in res.fails if f not in mine], self.roll(rec).fails)
        keys = {self.WHOLE_FAIL.match(f).group(1) for f in mine}
        self.assertEqual(len(keys), len(mine))
        return res, keys

    def test_transcribed_real_records_conform_and_trial_records_do_not(self):
        # the real records are transcribed: every named_const target is one whole writing
        res = R.rollcall(self.fx, R.RECORDS, set(), self.headers, overlap=True, transcribed=True)
        nc = {k for k, r in res.recs.items() if r["class"] == "named_const"}
        self.assertTrue(nc)
        self.assertEqual(res.fails, [])
        self.assertEqual((res.whole_required, res.whole_written), (len(nc), len(nc)))
        # the trial records are neutral writings: every named_const of theirs fails, and only those
        res, keys = self.whole(self.clean, True)
        nc = {k for k, r in res.recs.items() if r["class"] == "named_const"}
        trial = {k for k in nc if res.recs[k]["_file"][:-4] in self.trial}
        self.assertTrue(trial and trial < nc)
        self.assertEqual(keys, trial)
        self.assertEqual((res.whole_required, res.whole_written), (len(nc), len(nc) - len(trial)))
        self.assertIn(f"(--transcribed) {len(nc)}, written so {len(nc) - len(trial)}", "\n".join(res.lines))
        plain = self.roll(self.clean)
        self.assertFalse(any("--transcribed" in x for x in plain.lines + plain.fails))
        self.assertEqual((plain.whole_required, plain.whole_written), (0, 0))

    def test_transcribed_whole_writings_pass(self):
        d = fresh("case_whole")
        shutil.copytree(self.clean, d)
        p = d / "classify" / f"{INIT}.tsv"
        rows = load_tsv(p)
        mine = {r["key"] for r in rows if r["class"] == "named_const"}
        self.assertTrue(mine)
        for n, r in enumerate(rows):
            if r["key"] in mine:                                 # a src/ expression, or a literal kept
                r["target"] = "`sizeof(runtime_char) * 0x10`" if n % 2 else "`8`"
        save_tsv(p, rows)
        res, keys = self.whole(d, mine)                          # the rule on these records only
        self.assertEqual(keys, set())
        self.assertEqual((res.whole_required, res.whole_written), (len(mine), len(mine)))
        res, keys = self.whole(d, True)                          # on every record: the other trial ones fail
        nc = {k for k, r in res.recs.items() if r["class"] == "named_const"}
        trial = {k for k in nc if res.recs[k]["_file"][:-4] in self.trial}
        self.assertTrue(mine < trial)
        self.assertEqual(keys, trial - mine)
        self.assertEqual((res.whole_required, res.whole_written), (len(nc), len(nc) - len(trial - mine)))
        # a key of another class in the collection is not held to the rule
        res, keys = self.whole(d, {self.mem})
        self.assertEqual((keys, res.whole_required), (set(), 0))

    def test_transcribed_rejects_what_is_not_one_whole_writing(self):
        k = next(r["key"] for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["class"] == "named_const")
        for name, target in (("two", "`1` `2`"), ("tail", "`8` 的值"), ("lead", " `8`"), ("trail", "`8` "),
                             ("empty", "``"), ("blank", "` `"), ("bare", "8"), ("inner", "`8``")):
            with self.subTest(target=target):
                d = fresh(f"case_whole_{name}")
                shutil.copytree(self.clean, d)
                self.edit(INIT, k, target=target)(d)
                res, keys = self.whole(d, {k})
                self.assertEqual(keys, {k})
                self.assertEqual((res.whole_required, res.whole_written), (1, 0))
        for target in ("`8`", "`0x13`", "`TEAM | 2`", "`offsetof(runtime_char, x)`"):
            self.assertTrue(R.WHOLE_WRITING.fullmatch(target), target)

    def test_transcribed_flag_on_the_command_line(self):
        out = fresh("transcribed_cli")
        self.assertEqual(run_main(["--out", str(out), "--overlap", "--transcribed"]), 0)
        nc = sum(1 for r in self.roll(R.RECORDS).recs.values() if r["class"] == "named_const")
        self.assertIn(f"named_const targets required to be one src/ writing in backticks (--transcribed) {nc}, "
                      f"written so {nc}", (out / "report.txt").read_text(encoding="utf-8"))
        self.assertNotIn(b"--transcribed", self.files_a["report.txt"])

    def test_range_length_key_may_be_a_closed_fact(self):
        rows = load_tsv(self.clean / "classify" / "fd2_save_block_loop.tsv")
        lk = [r["range"][4:] for r in rows if r["range"]]
        self.assertTrue(lk and all(self.closed.get(k) == "fact_direct_addr" for k in lk))

    def test_key_in_the_file_of_another_function(self):
        row = next(r for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["key"] == self.mem)

        def g(d):
            p = d / "classify" / f"{INIT}.tsv"
            save_tsv(p, [r for r in load_tsv(p) if r["key"] != self.mem])
            self.add(HIT, row)(d)
        self.caught(self.inject("wrongfile", g), f"the key is in {INIT}, not {HIT}",
                    allow=(f"6. {INIT}",))

    def test_file_of_no_game_function(self):
        def f(d):
            shutil.copy(d / "classify" / f"{BASE}.tsv", d / "classify" / "no_such_function.tsv")
        self.caught(self.inject("nofunc", f), "no_such_function is not a game function")

    def test_wrong_columns(self):
        def f(d):
            p = d / "classify" / f"{BASE}.tsv"
            save_tsv(p, load_tsv(p), cols=("key", "class", "target", "basis", "judge", "note"))
        self.caught(self.inject("cols", f), "differ from", allow=(f"6. {BASE}:",))

    def test_wrong_number_of_cells(self):
        def f(d):
            p = d / "classify" / f"{BASE}.tsv"
            p.write_text(p.read_text(encoding="utf-8").replace("\n", "\textra\textra\n").replace(
                "range\textra\textra\n", "range\n", 1), encoding="utf-8", newline="\n")
        self.caught(self.inject("cells", f), "cells, not 7")

    def test_named_const_identifier_missing_from_the_headers(self):
        k = next(r["key"] for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["class"] == "named_const")
        self.caught(self.inject("ident", self.edit(INIT, k, target="隊伍值 `NO_SUCH_IDENTIFIER_X + 2`")),
                    "identifier NO_SUCH_IDENTIFIER_X")

    def test_named_const_identifiers_in_the_headers_pass(self):
        k = next(r["key"] for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["class"] == "named_const")
        self.assertIn("runtime_char", self.headers)
        self.assertEqual(self.inject("ident_ok", self.edit(INIT, k, target="`sizeof(runtime_char) * 0x10`")), [])

    def test_named_const_unbalanced_backticks(self):
        k = next(r["key"] for r in load_tsv(self.clean / "classify" / f"{INIT}.tsv") if r["class"] == "named_const")
        self.caught(self.inject("tick", self.edit(INIT, k, target="`runtime_char")), "unbalanced backticks")

    def test_complete_classify_names_the_missing_functions(self):
        # take the classification record of one function away: --complete classify names it, and
        # nothing else of the complete records fails
        self.assertEqual(self.roll(self.clean, {"classify"}).fails, [])
        d = fresh("case_complete_classify")
        shutil.copytree(self.clean, d)
        (d / "classify" / f"{HIT}.tsv").unlink()
        self.assertEqual(self.roll(d).fails, [])                 # work in progress: not required
        fails = self.roll(d, {"classify"}).fails
        self.assertEqual(len(fails), 1, fails[:3])
        self.assertTrue(fails[0].startswith("10. ") and HIT in fails[0] and "no classification record" in fails[0])


class FunctionJudgments(Injecting):
    """Check 7 and 8 on copies of the real function-level judgment."""

    def md(self, fn):
        def f(d):
            p = d / "functions" / f"{LEAF}.md"
            p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        return f

    def test_missing_judge(self):
        self.caught(self.inject("fj_judge", self.md(lambda t: t.replace("判斷者：agent", "判斷者："))), "empty judge")

    def test_script_judge(self):
        self.caught(self.inject("fj_script", self.md(lambda t: t.replace("判斷者：agent", "判斷者：script"))),
                    "judge 'script'")

    def test_wrong_heading(self):
        self.caught(self.inject("fj_head", self.md(lambda t: t.replace(f"# {LEAF}", "# other"))),
                    f"the first line must be '# {LEAF}'")

    def test_missing_section(self):
        self.caught(self.inject("fj_sec", self.md(lambda t: re.sub(r"## 痕跡候選\n(- [^\n]*\n)+\n", "", t))),
                    "sections")

    def test_sections_out_of_order(self):
        def swap(t):
            a, b = t.index("## 時序敏感"), t.index("## 計算類函式")
            c = t.index("## 痕跡候選")
            return t[:a] + t[b:c] + t[a:b] + t[c:]
        self.caught(self.inject("fj_order", self.md(swap)), "sections")

    def test_item_without_basis(self):
        self.caught(self.inject("fj_nobasis", self.md(lambda t: re.sub(r"(## 計算類函式\n- [^\n]*?)依據：[^\n]*", r"\1", t))),
                    "no asm basis")

    def test_basis_not_an_instruction(self):
        self.caught(self.inject("fj_badbasis", self.md(lambda t: t.replace("依據：00016f0b\n", "依據：00016f0c\n", 1))),
                    "basis 00016f0c is not an instruction start")

    def test_yes_no_without_answer(self):
        self.caught(self.inject("fj_yesno", self.md(lambda t: t.replace("## 時序敏感\n- 否：", "## 時序敏感\n- 大概不是："))),
                    "must start with '是：' or '否：'")

    def test_two_items_in_a_yes_no_section(self):
        self.caught(self.inject("fj_two", self.md(lambda t: t.replace(
            "## 計算類函式\n", "## 計算類函式\n- 是：另一說。依據：00016f0b\n"))), "exactly one item")

    def test_empty_section(self):
        self.caught(self.inject("fj_empty", self.md(lambda t: re.sub(r"(## 痕跡候選\n)(- [^\n]*\n)+", r"\1", t))),
                    "has no item")

    def test_text_that_is_not_an_item(self):
        self.caught(self.inject("fj_text", self.md(lambda t: t.replace("## 參數\n", "## 參數\n說明文字\n"))),
                    "not an item")

    def test_file_of_no_game_function(self):
        def f(d):
            shutil.copy(d / "functions" / f"{LEAF}.md", d / "functions" / "no_such_function.md")
        self.caught(self.inject("fj_nofunc", f), "no_such_function is not a game function")

    def test_uncited_stack_copy(self):
        # drop the only citation of 0x16F2E (MOV EAX,ESP); the ranges of other items still cover it
        self.caught(self.inject("fj_cite", self.md(lambda t: t.replace(" 00016f2e,", ""))),
                    f"8. {LEAF} 00016f2e")

    def test_a_range_starting_at_a_stack_copy_does_not_cite_it(self):
        self.caught(self.inject("fj_cite_range", self.md(lambda t: t.replace(" 00016f2e, 00016f31,", " 00016f2e-00016f31,"))),
                    f"8. {LEAF} 00016f2e")

    def test_stack_copy_scope_follows_the_function_judgments(self):
        # a function whose only citation of a stack copy is in its function-level judgment: without
        # the judgment the copy is not checked, until --complete functions requires every judgment
        res = self.roll(self.clean)
        self.assertTrue(all(c["checked"] == "yes" for c in res.copies))
        own = lambda c: [x for x in c["cited"].split(";") if x]
        pick = next(c for c in res.copies if own(c) == [f"functions/{c['func']}.md"])
        d = fresh("case_fj_scope")
        shutil.copytree(self.clean, d)
        (d / "functions" / f"{pick['func']}.md").unlink()
        res = self.roll(d)
        self.assertEqual(res.fails, [])
        mine = [c for c in res.copies if c["func"] == pick["func"]]
        self.assertTrue(mine and all(c["checked"] == "no" for c in mine))
        self.assertTrue(any(c["instr"] == pick["instr"] and not c["cited"] for c in mine))
        fails = self.roll(d, {"functions"}).fails
        self.assertTrue(any(f.startswith(f"8. {pick['func']} {pick['instr']}") for f in fails), fails[:3])
        self.assertTrue(any(f.startswith("10. ") and pick["func"] in f and "no function-level judgment" in f
                            for f in fails))
        self.assertTrue(all(pick["func"] in f for f in fails), fails[:3])


class Reviews(Injecting):
    """Check 9 on synthetic review records of the leaf (coverage only; the cells' content is never read)."""

    def body(self, func):
        return sorted(a for a, r in self.fx.instrs.items() if r["func"] == func)

    def review(self, func, segs, header="| asm | src | 判斷 | 理由 |"):
        def f(d):
            (d / "review").mkdir(exist_ok=True)
            rows = "\n".join(f"| {s} | src/x.c:1 | 相同 | 測試 |" for s in segs)
            (d / "review" / f"{func}.md").write_text(
                f"# {func}\n\n判斷者：agent\n\n{header}\n| --- | --- | --- | --- |\n{rows}\n", encoding="utf-8", newline="\n")
        return f

    def halves(self, func):
        b = self.body(func)
        m = len(b) // 2
        return [f"{b[0]:08x}-{b[m - 1]:08x}", f"{b[m]:08x}-{b[-1]:08x}"]

    def test_full_cover_passes(self):
        self.assertEqual(self.inject("rv_ok", self.review(LEAF, self.halves(LEAF))), [])

    def test_uncovered_instruction(self):
        b = self.body(LEAF)
        self.caught(self.inject("rv_miss", self.review(LEAF, [f"{b[0]:08x}-{b[-2]:08x}"])), "in no segment")

    def test_overlap(self):
        b = self.body(LEAF)
        self.caught(self.inject("rv_over", self.review(LEAF, [f"{b[0]:08x}-{b[3]:08x}", f"{b[3]:08x}-{b[-1]:08x}"])),
                    "already in the segment")

    def test_end_not_an_instruction_of_the_body(self):
        b = self.body(LEAF)
        self.caught(self.inject("rv_end", self.review(LEAF, [f"{b[0]:08x}-{b[-1] + 1:08x}"])),
                    "does not start and end at instructions of the body", allow=("in no segment",))

    def test_descending(self):
        b = self.body(LEAF)
        self.caught(self.inject("rv_desc", self.review(LEAF, [f"{b[-1]:08x}-{b[0]:08x}"])), "descending",
                    allow=("in no segment",))

    def test_empty_cell(self):
        def f(d):
            self.review(LEAF, self.halves(LEAF))(d)
            p = d / "review" / f"{LEAF}.md"
            p.write_text(p.read_text(encoding="utf-8").replace("| 測試 |", "|  |", 1), encoding="utf-8", newline="\n")
        self.caught(self.inject("rv_cell", f), "empty 理由")

    def test_wrong_table_header(self):
        self.caught(self.inject("rv_head", self.review(LEAF, self.halves(LEAF), header="| asm | src | 理由 |")),
                    "a table with the columns")

    def test_segment_spanning_another_function(self):
        split = None
        for f in sorted(self.fx.entries):
            b = self.body(f)
            others = [a for a in self.fx.order if b[0] < a < b[-1] and self.fx.instrs[a]["func"] != f]
            if others:
                split = f
                break
        self.assertIsNotNone(split)
        b = self.body(split)
        self.caught(self.inject("rv_span", self.review(split, [f"{b[0]:08x}-{b[-1]:08x}"])),
                    "holds instructions outside the body")

    def test_complete_review(self):
        """--complete review names every game function without a review record: the ones the records
        lack, and one whose record is taken away here."""
        d = fresh("case_rv_complete")
        shutil.copytree(self.clean, d)
        gone = min(p.stem for p in (d / "review").glob("*.md") if p.stem in self.fx.entries)
        (d / "review" / f"{gone}.md").unlink()
        lacking = {f for f in self.fx.entries if not (d / "review" / f"{f}.md").is_file()}
        self.assertIn(gone, lacking)
        self.assertEqual(sorted(self.roll(d, {"review"}).fails),
                         sorted(f"10. {f}: no static review record (review/{f}.md)" for f in lacking))


class FactsAndGuards(Base):
    def test_body_instruction_missing_from_the_facts(self):
        fx = copy.copy(self.fx)
        a = next(a for a, r in self.fx.instrs.items() if r["func"] == LEAF)
        fx.instrs = {k: v for k, v in self.fx.instrs.items() if k != a}
        fx.__post_init__()
        fails = self.roll(R.RECORDS, fx=fx).fails
        self.assertTrue(any(f.startswith(f"1. {LEAF}: body instructions differ") for f in fails))

    def test_upstream_check_failure(self):
        fx = copy.copy(self.fx)
        fx.fails = ["1. tools/evidence/: injected"]
        self.assertIn("1. tools/evidence/: injected", self.roll(R.RECORDS, fx=fx).fails)

    def test_stack_copy_outside_its_function(self):
        fx = copy.copy(self.fx)
        fx.copies = [dict(c, func=BASE) if i == 0 else c for i, c in enumerate(self.fx.copies)]
        self.assertTrue(any("is not an instruction of" in f for f in self.roll(R.RECORDS, fx=fx).fails))

    def test_direct_key_with_disagreeing_accesses(self):
        # one access meets the three conditions, a second (empty item vs. one starting elsewhere) not
        fx = copy.copy(self.fx)
        k = next(k for k, rows in self.fx.direct.items() if R.direct_access_fact(rows[0]))
        bad = dict(self.fx.direct[k][0], item="x@00000000+0x1/0x4:dword")
        fx.direct = dict(self.fx.direct)
        fx.direct[k] = self.fx.direct[k] + [bad]
        fails = self.roll(R.RECORDS, fx=fx).fails
        self.assertTrue(any(f.startswith(f"2. {k}") and "undefined" in f for f in fails))

    def test_computed_jump_in_a_game_function(self):
        fx = copy.copy(self.fx)
        a = next(a for a, r in self.fx.instrs.items() if r["func"] == LEAF)
        fx.instrs = dict(self.fx.instrs)
        fx.instrs[a] = dict(self.fx.instrs[a], succs="?")
        fx.__post_init__()
        self.assertTrue(any(f.startswith(f"1. {LEAF} {a:08x}") and "computed jump" in f
                            for f in self.roll(R.RECORDS, fx=fx).fails))

    def test_output_outside_workspace_is_refused(self):
        with self.assertRaises(ValueError):
            R.collect_fresh(R.REPO / "tools" / "rollcall" / "no_such_dir")
        with self.assertRaises(ValueError):
            R.run_facts(R.REPO / "tools" / "rollcall" / "no_such_dir")

    def test_script_without_arguments_fails(self):
        resp = R.post_script("")
        self.assertFalse(resp.get("success") and "instrs=" in resp.get("console_output", ""))

    def test_unknown_complete_kind(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            R.main(["--complete", "nosuch"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
