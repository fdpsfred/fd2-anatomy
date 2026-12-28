"""Tests for the data evidence list, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/data_evidence/test_data_evidence.py

Needs Ghidra with FD2.LE open (in the state of the committed ghidra_snapshot/) and serving on
127.0.0.1:8089, and the Python package capstone. Every run collects afresh into emptied directories
under workspace/data_evidence/test/ and only reads what it wrote itself. The facts are cross-checked
against data the tool does not use: the real game file fd2_game_files/FD2.LE (the independent LE
parser of tools/coverage/test_coverage.py, capstone), the committed Ghidra snapshot
ghidra_snapshot/ and the per-access rows of tools/evidence/. The checks must pass on the real
collection, and every injected error (made on a copy) must be caught by the named check alone
(overlapping items may also fail check 3).
"""
from __future__ import annotations

import bisect
import collections
import contextlib
import copy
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "coverage"))
sys.path.insert(0, str(HERE.parents[0] / "worklist"))
import data_evidence as D  # noqa: E402
from test_coverage import parse_le  # noqa: E402
from test_worklist import body_ranges, disassemble, le_image  # noqa: E402

WORK = D.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
SNAP = D.REPO / "ghidra_snapshot"
DOC = HERE / "_index.md"
CLASSIFICATION = {"class", "category", "target", "decision", "judge", "kind_of", "classification", "meaning",
                  "destination", "disposition"}


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def snapshot_rows(name: str) -> list[list[str]]:
    return [[c.strip() for c in l.split(" | ")] for l in (SNAP / name).read_text(encoding="utf-8").split("\n")
            if l and not l.startswith(("#", " "))]


def documented_columns(heading: str) -> dict[str, list[str]]:
    """file -> columns, from the backticked column lists of a table in _index.md."""
    text = DOC.read_text(encoding="utf-8")
    sec = text.split(heading, 1)[1].split("\n## ", 1)[0]
    out = {}
    for m in re.finditer(r"^\| `([a-z_]+\.tsv)` \| `([^`]+)`", sec, re.M):
        out[m.group(1)] = m.group(2).split()
    return out


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        a, b = fresh("run_a"), fresh("run_b")
        c = D.collect_fresh(a)
        ef, eres = D.load_evidence(a / "evidence", c[0], c[1])
        df = D.read_facts(a / "facts")
        res = D.join(ef, eres, df, f"{c[1]}; {c[2]}")
        D.write_all(res, a)
        with contextlib.redirect_stdout(io.StringIO()):
            rc_b = D.main(["--out", str(b)])
        data = GAME_LE.read_bytes()
        objs, fix = parse_le(data)
        shared = {"a": a, "b": b, "ef": ef, "eres": eres, "df": df, "res": res, "rc_b": rc_b,
                  "files_a": files_under(a), "files_b": files_under(b), "objs": objs, "le_fixups": fix,
                  "image": le_image(data), "ranges": body_ranges(fresh("bodies") / "bodies.tsv")}
        Base._shared = shared
        for k, v in shared.items():
            setattr(cls, k, v)

    def join(self, ef=None, eres=None, df=None):
        return D.join(ef or self.ef, eres or self.eres, df or self.df, "test")

    def only_check(self, fails: list[str], n: str, needle: str) -> None:
        self.assertTrue(fails, "the injected error was not caught")
        self.assertTrue(all(f.startswith(f"{n}. ") for f in fails), fails[:5])
        self.assertTrue(any(needle in f for f in fails), fails[:5])


class Collection(Base):
    def test_real_collection_passes(self):
        self.assertEqual(self.res.fails, [])
        self.assertEqual(self.rc_b, 0)
        self.assertTrue((self.a / "report.txt").read_text(encoding="utf-8").rstrip().endswith("failures 0"))

    def test_two_runs_byte_identical(self):
        self.assertEqual(self.files_a.keys(), self.files_b.keys())
        for k in self.files_a:
            self.assertEqual(self.files_a[k], self.files_b[k], k)

    def test_utf8_lf_final_newline(self):
        for k, v in self.files_a.items():
            v.decode("utf-8")
            self.assertNotIn(b"\r", v, k)
            self.assertTrue(v.endswith(b"\n"), k)

    def test_columns_as_documented_and_no_classification(self):
        out = documented_columns("## 輸出")
        facts = documented_columns("## 事實檔")
        self.assertEqual(set(out), {"items.tsv", "access.tsv"})
        self.assertEqual(set(facts), {f"{n}.tsv" for n in D.FACT_FILES})
        self.assertEqual(out["items.tsv"], list(D.ITEM_COLS))
        self.assertEqual(out["access.tsv"], list(D.ACCESS_COLS))
        for name, cols in list(out.items()) + [(f"facts/{k}", v) for k, v in facts.items()]:
            head = (self.a / name).read_text(encoding="utf-8").split("\n", 1)[0].split("\t")
            self.assertEqual(head, cols, name)
            self.assertFalse(set(head) & CLASSIFICATION, name)


class CrossChecks(Base):
    """The facts against data DataFacts.java and data_evidence.py do not use."""

    def test_items_equal_the_snapshot(self):
        # the snapshot writes a type by its category path, a symbol with its namespace and - for an
        # item without a symbol
        snap = {(r[0], int(r[1], 16), r[2].rsplit("/", 1)[-1], "" if r[3] == "-" else r[3].rsplit("::", 1)[-1])
                for r in snapshot_rows("data.txt")}
        mine = {(r["addr"], int(r["len"]), r["type"], r["name"]) for r in self.df["items"]}
        self.assertEqual(mine, snap)

    def test_labels_equal_the_snapshot_and_the_le_fixups(self):
        snap = {(r[0], r[4], r[2], r[3] == "primary") for r in snapshot_rows("labels.txt")}
        mine, fix = set(), set()
        for r in self.df["labels"]:
            full = r["name"] if r["namespace"] == "Global" else f"{r['namespace']}::{r['name']}"
            if re.fullmatch(r"fix_off32_[0-9a-f]{8}", r["name"]):
                fix.add(r["addr"])
                continue
            mine.add((r["addr"], full, r["source"], r["primary"] == "yes"))
        self.assertEqual(mine, snap)
        counts = dict(l.split(" = ") for l in (SNAP / "program.txt").read_text(encoding="utf-8").split("\n") if " = " in l)
        self.assertEqual(len(fix), int(counts["counts.excluded.loaderFixupLabels"]))
        sites = {s for s, _t in self.le_fixups}
        for r in self.df["labels"]:
            self.assertEqual(r["fixup"] == "yes", ("::" not in r["addr"] and int(r["addr"], 16) in sites), r["addr"])

    def test_fixups_equal_the_game_file(self):
        mine = {(int(r["site"], 16), int(r["stored"], 16)) for r in self.df["fixups"]}
        self.assertEqual(mine, self.le_fixups)
        self.assertEqual(len(mine), len(self.df["fixups"]))

    def test_blocks_equal_the_snapshot(self):
        lines = [l for l in (SNAP / "program.txt").read_text(encoding="utf-8").split("\n") if l.startswith("block ")]
        snap = set()
        for l in lines:
            name, rng = l[6:].split(" | ")[:2]
            lo, hi = rng.split("-")
            snap.add((name, lo, hi))
        self.assertEqual({(r["name"], r["start"], r["end"]) for r in self.df["blocks"]}, snap)
        for o in self.objs:
            self.assertTrue(any(r["start"] == f"{o['base']:08x}" for r in self.df["blocks"]), o)

    def test_code_and_insn_places_agree_with_capstone(self):
        starts, inside, body = set(), set(), []
        for f, spans in self.ranges.items():
            for lo, hi in spans:
                body.append((lo, hi))
                for ins in disassemble(self.image, lo, hi - lo + 1):
                    starts.add(ins.address)
                    inside.update(range(ins.address + 1, ins.address + ins.size))
        in_body = [r for r in self.df["labels"] if "::" not in r["addr"]
                   and any(lo <= int(r["addr"], 16) <= hi for lo, hi in body)]
        self.assertTrue(in_body)
        for r in in_body:
            a = int(r["addr"], 16)
            self.assertIn(a, starts | inside, r)
            self.assertEqual(r["where"], "code" if a in starts else "insn", r)

    def test_reference_fixup_columns_agree_with_the_game_file(self):
        sites = collections.defaultdict(set)
        for s, t in self.le_fixups:
            sites[s].add(t)
        insn = {}
        for f, spans in self.ranges.items():
            for lo, hi in spans:
                for ins in disassemble(self.image, lo, hi - lo + 1):
                    insn[ins.address] = ins.size
        checked = 0
        for r in self.df["refs"]:
            self.assertEqual(r["from_site"] == "yes", int(r["from"], 16) in sites, r)
            u = int(r["from_unit"], 16)
            if r["from_kind"] == "insn" and u in insn and "::" not in r["to"]:
                t = int(r["to"], 16)
                sup = any(t in sites.get(s, ()) for s in range(u, u + insn[u]))
                self.assertEqual(r["fixup"] == "yes", sup, r)
                checked += 1
        self.assertGreater(checked, 0)

    def test_access_places_agree_with_the_snapshot_items(self):
        items = sorted((int(r[0], 16), int(r[1], 16)) for r in snapshot_rows("data.txt") if "::" not in r[0])
        starts = [s for s, _ in items]
        for x in self.res.access:
            a = int(x["addr"], 16)
            k = bisect.bisect_right(starts, a) - 1
            hit = items[k] if k >= 0 and items[k][0] <= a < items[k][0] + items[k][1] else None
            self.assertEqual(x["item"], f"{hit[0]:08x}" if hit else "", x)
            if hit:
                self.assertEqual(int(x["ioff"], 16), a - hit[0], x)

    def test_direct_accesses_are_the_evidence_rows_one_to_one(self):
        want = collections.Counter((r["instr"], r["addr"], r["size"], "R" if r["kind"] == "ABSR" else "W")
                                   for r in self.ef["addr_raw"] if r["kind"] in ("ABSR", "ABSW"))
        got = collections.Counter((x["from"], x["addr"], x["size"], x["dir"]) for x in self.res.access
                                  if x["via"] == "direct")
        self.assertEqual(got, want)
        for x in self.res.access:
            if x["via"] in ("direct", "register"):
                self.assertTrue(re.fullmatch(rf"M:{x['from']}:{x['dir']}", x["key"]), x)

    def test_register_and_lea_rows_have_one_static_address(self):
        for x in self.res.access:
            if x["via"] in ("register", "lea"):
                terms, _c = D.evidence.parse_form(x["form"])
                a = [t for t in terms if t.startswith("A:")]
                self.assertEqual(a, [f"A:{x['addr']}"], x)
                self.assertEqual(terms[a[0]], 1)
                self.assertNotIn("STK", terms)

    def test_immediate_and_pointer_rows_point_at_data(self):
        fix_targets = {t for _s, t in self.le_fixups}
        for x in self.res.access:
            if x["via"] in ("imm", "ptr"):
                self.assertIn(int(x["addr"], 16), fix_targets, x)
        # every fixup immediate is an imm row, or its value lies in a function body (the snapshot's
        # function list: the address of code, not of a datum)
        bodies = [(int(r[0], 16), int(r[1], 16)) for r in snapshot_rows("functions.txt")]
        rows = {x["key"] for x in self.res.access if x["via"] == "imm"}
        for r in self.eres.imm:
            if r["fact"] != "fact_fixup":
                continue
            v = int(r["value"], 16)
            in_code = any(lo <= v < lo + n for lo, n in bodies)
            self.assertNotEqual(r["key"] in rows, in_code, r)

    def test_item_rows_cover_every_item_and_label(self):
        addrs = {r["addr"] for r in self.res.items}
        self.assertTrue({r["addr"] for r in self.df["items"]} <= addrs)
        for r in self.df["labels"]:
            if r["where"] == "data":
                row = next(i for i in self.res.items if i["addr"] == r["item"])
                self.assertIn(f"{r['name']}@+{int(r['ioff'], 16)}", row["labels"].split(","))
            elif r["where"] in ("undef", "unmapped"):
                self.assertIn(r["addr"], addrs)
        counted = collections.Counter(x["item"] or x["addr"] for x in self.res.access)
        for row in self.res.items:
            n = sum(int(row[c]) for c in ("direct_r", "direct_w", "register", "lea", "imm", "ref", "ptr"))
            self.assertEqual(n, counted.get(row["addr"], 0), row["addr"])


class InjectedErrors(Base):
    def test_upstream_failure(self):
        eres = copy.copy(self.eres)
        eres.fails = ["2. injected"]
        self.only_check(self.join(eres=eres).fails, "1", "injected")

    def test_items_overlap(self):
        df = copy.deepcopy(self.df)
        it = next(r for r in df["items"] if int(r["len"]) > 1 and "::" not in r["addr"])
        nxt = df["items"][df["items"].index(it) + 1]
        nxt_start = int(nxt["addr"], 16)
        it["len"] = str(nxt_start - int(it["addr"], 16) + 1)
        fails = self.join(df=df).fails
        self.assertTrue(any(f.startswith("2. items") and "overlap" in f for f in fails), fails[:5])
        self.assertTrue(all(f.startswith(("2. ", "3. ")) for f in fails), fails[:5])

    def test_item_outside_any_block(self):
        df = copy.deepcopy(self.df)
        end = max(int(b["end"], 16) for b in self.df["blocks"] if b["overlay"] == "no")
        df["items"].append({"addr": f"{end + 0x10:08x}", "len": "4", "type": "dword", "name": "x", "func": ""})
        self.only_check(self.join(df=df).fails, "2", "does not lie in one memory block")

    def test_label_place_disagrees(self):
        df = copy.deepcopy(self.df)
        r = next(r for r in df["labels"] if r["where"] == "data" and r["ioff"] == "0x0")
        r["ioff"] = "0x1"
        self.only_check(self.join(df=df).fails, "2", "disagrees with the items")

    def test_label_undef_inside_an_item(self):
        df = copy.deepcopy(self.df)
        r = next(r for r in df["labels"] if r["where"] == "data")
        r["where"], r["item"], r["ioff"] = "undef", "", ""
        self.only_check(self.join(df=df).fails, "2", "but inside item")

    def test_unmapped_inside_a_block(self):
        df = copy.deepcopy(self.df)
        # a label in undefined bytes of a block, marked as in no block
        r = next(r for r in df["labels"] if r["where"] == "undef")
        r["where"] = "unmapped"
        self.only_check(self.join(df=df).fails, "2", "place unmapped but inside a memory block")

    def test_unknown_place(self):
        df = copy.deepcopy(self.df)
        r = next(r for r in df["labels"] if r["where"] == "undef")
        r["where"] = "elsewhere"
        self.only_check(self.join(df=df).fails, "2", "unknown place")

    def test_fixup_place_disagrees(self):
        df = copy.deepcopy(self.df)
        r = next(r for r in df["fixups"] if r["where"] == "data")
        r["item"] = "00000000"
        self.only_check(self.join(df=df).fails, "2", "fixup at")

    def test_evidence_item_disagrees(self):
        ef = copy.deepcopy(self.ef)
        r = next(r for r in ef["addr_raw"] if r["kind"] == "ABSR" and r["item"] and "undefined" not in r["item"])
        r["item"] = r["item"].replace("+0x", "+0x1", 1)
        self.only_check(self.join(ef=ef).fails, "3", "tools/evidence/ item")

    def test_evidence_default_unit_where_a_defined_item_is(self):
        ef = copy.deepcopy(self.ef)
        r = next(r for r in ef["addr_raw"] if r["kind"] == "ABSR" and r["item"] and "undefined" not in r["item"]
                 and "+0x0/" in r["item"])
        r["item"] = f"{r['item'].split('@')[0]}@{r['addr']}+0x0/0x1:undefined"
        self.only_check(self.join(ef=ef).fails, "3", "tools/evidence/ item")

    def test_label_missing_from_the_evidence(self):
        ef = copy.deepcopy(self.ef)
        r = next(r for r in ef["addr_raw"] if r["kind"] == "ABSR" and r["labels"])
        r["labels"] = ""
        self.only_check(self.join(ef=ef).fails, "3", "not among tools/evidence/")

    def test_overlay_reference_not_from_a_fixup_site(self):
        df = copy.deepcopy(self.df)
        r = next(r for r in df["refs"] if "::" in r["to"])
        r["from_site"] = "no"
        self.only_check(self.join(df=df).fails, "4", "into an overlay")


class Guards(unittest.TestCase):
    def test_output_outside_workspace(self):
        with self.assertRaises(ValueError):
            D.collect_fresh(D.REPO / "tools")
        with self.assertRaises(ValueError):
            D.run_facts(D.REPO / "tools")

    def test_script_without_output_directory(self):
        resp = D.post_script("")
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn("output directory argument is required", console, console[-600:])

    def test_other_program_refused(self):
        req = urllib.request.Request(f"{D.universe.GHIDRA}/list_open_programs")
        with urllib.request.urlopen(req, timeout=60) as r:
            others = [p["name"] for p in json.loads(r.read().decode("utf-8"))["programs"]
                      if p["name"] != D.universe.PROGRAM]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("other")
        resp = D.post_script(out.as_posix(), program=others[0])
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", console, console[-600:])
        self.assertFalse(out.exists())

if __name__ == "__main__":
    unittest.main()
