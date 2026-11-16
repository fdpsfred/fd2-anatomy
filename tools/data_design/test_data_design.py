"""Tests of tools/data_design/ against the running Ghidra (FD2.LE on 127.0.0.1:8089).

    python tools/data_design/test_data_design.py

Output goes to workspace/data_design/test/, emptied first; only what the tests wrote is read back.
Commits go only into a git repository the tests create there. Ghidra is not changed (the purge
script runs in check mode).
"""
from __future__ import annotations

import collections
import io
import contextlib
import os
import stat
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply as A  # noqa: E402
import fix_off32_purge as P  # noqa: E402
import plan as PL  # noqa: E402
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
REPO = U.REPO
TEST = REPO / "workspace" / "data_design" / "test"
HEADER = "unit\tseeds\tfollowups\tnote\n"


def rmtree(d: Path) -> None:
    """Removes d, including the read-only object files of a git repository (Windows)."""
    def onexc(func, path, _exc):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    if d.exists():
        shutil.rmtree(d, onexc=onexc)


def fresh(name: str) -> Path:
    d = TEST / name
    rmtree(d)
    d.mkdir(parents=True)
    return d


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        rmtree(TEST)
        facts = TEST / "facts"
        f = dr.load(facts, dr.collect_fresh(facts))
        res = dr.data_rollcall(f, dr.RECORDS, reviewed=False)
        Base._shared = {"f": f, "res": res, "recs": res.rres.recs}
        for k, v in Base._shared.items():
            setattr(cls, k, v)


class UnitList(unittest.TestCase):
    def write(self, text: str) -> Path:
        p = fresh("units") / "units.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return p

    def test_good(self):
        p = self.write(HEADER + "a\tstruct:runtime_char,range:00052024-0005202c\t325\tx\n"
                       "b\tparam:fd2_x#1,name:data_fd2_y\t\t\n")
        us = PL.read_units(p)
        self.assertEqual([(u["n"], u["unit"], u["followups"]) for u in us], [(1, "a", [325]), (2, "b", [])])

    def test_bad(self):
        for name, text in (("cols", "unit\tseeds\tnote\n"),
                           ("seed", HEADER + "a\tstruct:\t\t\n"),
                           ("range", HEADER + "a\trange:52024-5202c\t\t\n"),
                           ("kind", HEADER + "a\tglobal:x\t\t\n"),
                           ("dup", HEADER + "a\tname:x\t\t\na\tname:y\t\t\n"),
                           ("name", HEADER + "1a\tname:x\t\t\n")):
            with self.subTest(name):
                with self.assertRaises(SystemExit):
                    PL.read_units(self.write(text))


class Candidates(Base):
    def cand(self, seeds: list[str]) -> dict:
        return PL.candidates(self.f, self.recs, {"seeds": seeds})

    def test_param_seed_against_imm_tsv(self):
        want = set()
        for r in R.universe.read_tsv(TEST / "facts" / "rollcall" / "evidence" / "imm.tsv"):
            if "param:fd2_set_bgm_track_with_fade#0" in r["subject"].split("|") and r["key"] in self.recs \
                    and self.recs[r["key"]]["class"] in PL.CANDIDATE:
                want.add(r["key"])
        got = self.cand(["param:fd2_set_bgm_track_with_fade#0"])
        self.assertTrue(want)
        self.assertEqual(set(got), want)

    def test_range_seed_against_access_tsv(self):
        lo, hi = 0x52024, 0x5202C
        want = set()
        for r in self.f.dres.access:
            if r["key"] and "::" not in r["addr"] and lo <= int(r["addr"], 16) < hi and r["key"] in self.recs \
                    and self.recs[r["key"]]["class"] in PL.CANDIDATE:
                want.add(r["key"])
        self.assertTrue(want)
        self.assertEqual(set(self.cand([f"range:{lo:08x}-{hi:08x}"])), want)

    def test_struct_seed_finds_backticks_and_typed_fields(self):
        got = self.cand(["struct:item_effect"])
        for k in got:
            r = self.recs[k]
            subj = self.f.fx.imm.get(k, {}).get("subject", "")
            self.assertTrue("item_effect" in R.target_identifiers(r["target"]) or "m:f:item_effect." in subj, k)
            self.assertIn(r["class"], PL.CANDIDATE)
        for k, r in self.recs.items():
            if r["class"] in PL.CANDIDATE and "item_effect" in R.target_identifiers(r["target"]):
                self.assertIn(k, got)

    def test_fields_aid(self):
        keys = sorted(self.cand(["struct:runtime_char"]))
        rows = PL.struct_fields(self.recs, keys, ["runtime_char"])
        offs = [int(r["offset"].split("+")[1], 16) for r in rows]
        self.assertEqual(offs, sorted(offs))
        self.assertIn(0x3C, offs)
        self.assertIn(0x4E, offs)


class Plan(Base):
    def test_plan_files(self):
        d = fresh("plan_units")
        p = d / "units.tsv"
        p.write_text(HEADER + "bits\tname:data_fd2_battle_spell_bit_mask_lookup_table,range:00052024-0005202c\t325\tx\n"
                     "bgm\tparam:fd2_set_bgm_track_with_fade#0\t\t\n", encoding="utf-8", newline="\n")
        out = d / "plan"
        with contextlib.redirect_stdout(io.StringIO()):
            res = PL.plan(p, out, ["bgm"])
        js = (out / "units.wf.js").read_text(encoding="utf-8").split("\n")
        self.assertTrue(js[0].startswith("export const meta"))
        self.assertTrue(js[1].startswith("return {"))
        self.assertEqual([u["unit"] for u in res["units"]], ["bgm"])
        self.assertIn(325, set(range(1, 10000)) - set(res["unassigned_followups"]))
        g = R.universe.read_tsv(out / "units" / "bits" / "ghidra.tsv")
        self.assertIn(("label", "00052024", "data_fd2_battle_spell_bit_mask_lookup_table"),
                      {(r["kind"], r["addr"], r["label"]) for r in g})
        fu = R.universe.read_tsv(out / "units" / "bits" / "followups.tsv")
        self.assertEqual([r["n"] for r in fu], ["325"])
        recs = R.universe.read_tsv(out / "units" / "bgm" / "records.tsv")
        self.assertTrue(recs and all(r["required"] == ("yes" if r["class"] in dr.VOCAB_CLASSES else "no") for r in recs))

    def test_plan_rejects(self):
        d = fresh("plan_rejects")
        p = d / "units.tsv"
        p.write_text(HEADER + "x\tname:a\t1\t\n", encoding="utf-8", newline="\n")
        with self.assertRaises(SystemExit):
            PL.plan(p, d / "plan", ["nope"])
        with self.assertRaises(ValueError):
            PL.plan(p, REPO / "tools" / "x", [])


class UnitCheckAndCommit(Base):
    """unit.py in a git repository of its own holding a copy of rebuild_info/records/."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = fresh("repo")
        cls.repo = d / "repo"
        shutil.copytree(REPO / "rebuild_info" / "records", cls.repo / "rebuild_info" / "records")
        for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                  ["add", "-A"], ["commit", "-q", "-m", "base"]):
            subprocess.run(["git", "-C", str(cls.repo), *c], check=True, capture_output=True)
        # a plan with one unit: two required named_const candidates, one label row
        cls.plan_dir = d / "plan"
        u = cls.plan_dir / "units" / "t_unit"
        u.mkdir(parents=True)
        nc = sorted(k for k, r in cls.recs.items() if r["class"] == "named_const")[:2]
        cls.keys = nc
        R.write_tsv([{"key": k, "func": cls.recs[k]["_func"], "class": "named_const", "required": "yes",
                      "target": "", "note": "", "basis": "", "why": "", "also": ""} for k in nc],
                    PL.REC_COLS, u / "records.tsv")
        lab = next(x for x in cls.res.dests if x["kind"] == "label" and x["destination"] == "none")
        cls.lab = lab
        R.write_tsv([{"kind": "label", "addr": lab["addr"], "label": lab["label"], "place": lab["place"], "detail": ""}],
                    PL.GH_COLS, u / "ghidra.tsv")
        cls.work = d / "work"

    def record(self, review: bool = True, claims: list[tuple[str, str, str]] | None = None, label: bool = True) -> None:
        basis = f"{self.f.fx.order[0]:08x}"
        text = "# t_unit\n判斷者：agent-design\n" + ("審核者：agent-review\n審核結果：通過\n" if review else "")
        text += "\n## Ghidra 標籤\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
        if label:
            text += f"| {self.lab['addr']} | {self.lab['label']} | 對應 | test | {basis} |\n"
        text += "\n## 紀錄對應\n\n| key | src/ 寫法 | 說明 |\n| --- | --- | --- |\n"
        rows = claims if claims is not None else [(self.keys[0], "0x1", ""), (self.keys[1], "-", "owned by x")]
        text += "".join(f"| {k} | {s} | {n} |\n" for k, s, n in rows)
        p = self.repo / "rebuild_info" / "records" / "data" / "t_unit.md"
        p.write_text(text, encoding="utf-8", newline="\n")

    def check(self, stage: str) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc, _ = U.cmd_check("t_unit", stage, self.plan_dir, self.work, self.repo, self.f)
        return rc, buf.getvalue()

    def test_1_checks(self):
        self.record()
        self.assertEqual(self.check("final")[0], 0, self.check("final")[1])
        self.record(review=False)
        rc, out = self.check("final")
        self.assertEqual(rc, 1)
        self.assertIn("審核者", out)
        self.assertEqual(self.check("design")[0], 0)
        # a required candidate left out
        self.record(claims=[(self.keys[0], "0x1", "")])
        rc, out = self.check("final")
        self.assertIn(f"candidate {self.keys[1]}", out)
        self.assertEqual(self.check("design")[0], 0)
        # identifiers not yet in the headers fail only at the final stage
        self.record(claims=[(self.keys[0], "NO_SUCH_NAME_XYZ", ""), (self.keys[1], "-", "x")])
        self.assertEqual(self.check("design")[0], 0)
        rc, out = self.check("final")
        self.assertIn("NO_SUCH_NAME_XYZ", out)
        # the unit's Ghidra row with no place
        self.record(label=False)
        rc, out = self.check("final")
        self.assertIn(f"ghidra row still failing: 3. label {self.lab['label']}", out)
        # other units' working files do not take part
        self.record()
        (self.repo / "rebuild_info" / "records" / "data" / "other.md").write_text("garbage\n", encoding="utf-8")
        self.assertEqual(self.check("final")[0], 0)

    def test_2_commit(self):
        self.record()
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = U.cmd_commit("t_unit", 1, 3, "test", self.plan_dir, self.work, self.repo, export=False, f=self.f)
        self.assertEqual(rc, 0, buf.getvalue())
        show = subprocess.run(["git", "-C", str(self.repo), "show", "--name-only", "--format=%B", "HEAD"],
                              capture_output=True, text=True, encoding="utf-8").stdout
        self.assertIn("Data-Object: t_unit", show)
        self.assertIn("rebuild_info/records/data/t_unit.md", show)
        self.assertNotIn("other.md", show)
        self.assertEqual(U.committed_units(self.repo), ["t_unit"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(U.cmd_commit("t_unit", 1, 3, "x", self.plan_dir, self.work, self.repo, export=False,
                                          f=self.f), 1)
        with self.assertRaises(SystemExit):
            U.cmd_commit("t_unit", 4, 3, "x", self.plan_dir, self.work, self.repo, export=False, f=self.f)


class ApplyMaps(unittest.TestCase):
    MAP = ("Module: E:\\out\\obj\\a.obj(life\\main.c)\n0002:00000010  x\n0002:00000014  y\n0002:00000018  z\n"
           "0001:00000000  fd2_f\nModule: E:\\out\\obj\\b.obj(anim\\b.c)\n0002:00000020  p\n0002:00000024  q\n")

    def maps(self, after: str) -> tuple[dict, dict]:
        d = fresh("maps")
        (d / "b.map").write_text(self.MAP, encoding="latin-1")
        (d / "a.map").write_text(after, encoding="latin-1")
        return A.map_symbols(d / "b.map"), A.map_symbols(d / "a.map")

    def test_symbols(self):
        b, _ = self.maps(self.MAP)
        self.assertEqual(b, {"life/main.c": ["x", "y", "z"], "anim/b.c": ["p", "q"]})

    def test_moved(self):
        b, a = self.maps(self.MAP.replace("00000010  x", "0000001c  x"))
        mv, gone, new = A.moved(b, a)
        self.assertEqual(mv, {"life/main.c": ["y", "z", "x"]})
        self.assertEqual((gone, new), ([], []))
        b, a = self.maps(self.MAP.replace("  q\n", "  r\n"))
        mv, gone, new = A.moved(b, a)
        self.assertEqual((mv, gone, new), ({}, ["q"], ["r"]))

    def test_address_uses(self):
        rows = A.address_uses(["data_fd2_battle_combat_speech_bubble_pos_pairs"])
        self.assertTrue(any("&data_fd2_battle_combat_speech_bubble_pos_pairs[2]" in r for r in rows), rows)


class Purge(Base):
    def test_check_mode_changes_nothing(self):
        before = {(r["addr"], r["name"]) for r in self.f.df["labels"] if r["name"].startswith("fix_off32_")}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(P.purge(TEST / "purge", apply=False), 0)
        rows = R.universe.read_tsv(TEST / "purge" / "check" / "checked.tsv")
        self.assertEqual({(r["addr"], r["name"]) for r in rows}, before)
        self.assertTrue(all(r["deleted"] == "no" for r in rows))
        closed = {(r["addr"], r["name"]) for r in rows if r["closed"] == "yes"}
        self.assertEqual(closed, {(r["addr"], r["name"]) for r in self.f.df["labels"] if dr.fixup_closed(r)})
        after = {(r["addr"], r["name"]) for r in dr.de.read_facts(TEST / "purge" / "facts_before")["labels"]
                 if r["name"].startswith("fix_off32_")}
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
