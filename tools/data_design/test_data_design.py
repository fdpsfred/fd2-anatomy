"""Tests of tools/data_design/ against the running Ghidra (FD2.LE on 127.0.0.1:8089).

    python tools/data_design/test_data_design.py

Output goes to workspace/data_design/test/, emptied first; only what the tests wrote is read back.
Commits go only into a git repository the tests create there. Ghidra is not changed (the purge
script runs in check mode; the snapshot is exported into the test directory, or into
ghidra_snapshot/ only by the begin-check, which needs Ghidra to equal HEAD and then rewrites the
same bytes). The build test runs tools/fd2_build/build_fd2.py. The workflow scripts run in V8
(pip package mini-racer) with stand-ins for agent(), workflow(), log() and phase().
"""
from __future__ import annotations

import collections
import contextlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply as A  # noqa: E402
import consistency as C  # noqa: E402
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


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        rmtree(TEST)
        TEST.mkdir(parents=True)
        f = U.facts_for(TEST / "facts", TEST)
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
                           ("empty range", HEADER + "a\trange:0005202c-00052024\t\t\n"),
                           ("kind", HEADER + "a\tglobal:x\t\t\n"),
                           ("dup", HEADER + "a\tname:x\t\t\na\tname:y\t\t\n"),
                           ("name", HEADER + "1a\tname:x\t\t\n"),
                           ("follow-up", HEADER + "a\tname:x\t3x\t\n")):
            with self.subTest(name):
                with self.assertRaises(SystemExit):
                    PL.read_units(self.write(text))


class FactsCache(Base):
    def test_state_and_reuse(self):
        s1, s2 = U.ghidra_state(), U.ghidra_state()
        self.assertEqual(U.state_key(s1), U.state_key(s2))
        meta = TEST / "facts_cache" / "key.json"
        self.assertEqual(json.loads(meta.read_text(encoding="utf-8"))["key"], U.state_key(s1))
        before = meta.stat().st_mtime_ns
        f2 = U.facts_for(TEST / "facts2", TEST)                  # unchanged Ghidra: no new collection
        self.assertEqual(meta.stat().st_mtime_ns, before)
        self.assertEqual(len(f2.df["labels"]), len(self.f.df["labels"]))
        self.assertEqual((TEST / "facts2" / "facts" / "labels.tsv").read_bytes(),
                         (TEST / "facts" / "facts" / "labels.tsv").read_bytes())

    def test_state_keys(self):
        self.assertEqual(U.state_key({"changed": False, "saved": 5, "ident": 1, "mod": 2}), "saved-5")
        self.assertEqual(U.state_key({"changed": True, "saved": 5, "ident": 1, "mod": 2}), "live-1-2")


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
        # a longer identifier that starts with the type name is not the type
        self.assertEqual(PL.struct_fields({"k": {"target": "runtime_char_array_ptr +0x10", "class": "x"}}, ["k"],
                                          ["runtime_char"]), [])

    def test_every_defect_has_a_place(self):
        items = PL.ghidra_items(self.res)
        defects = [x for x in items if x["kind"] == "defect"]
        self.assertEqual(len(defects), len(self.res.defects))
        for x in defects:
            if x["label"].startswith("mid:"):
                self.assertEqual(x["_at"], None if "::" in x["label"] else int(x["label"].split(":")[1], 16), x)
            else:
                self.assertEqual(x["_key"], x["label"].split(":", 1)[1])
        # an overlay mid-item label parses (it used to crash the plan)
        fake = dr.Result(dests=[], defects=[{"defect": "mid:.image::0001abcd:x_y", "func": "", "detail": "",
                                             "exception": ""}])
        self.assertIsNone(PL.ghidra_items(fake)[0]["_at"])


class Plan(Base):
    def test_plan_files(self):
        d = fresh("plan_units")
        p = d / "units.tsv"
        # the committed units must be listed (the plan stops otherwise), plus a unit of only a key list
        real = (REPO / ".scratch" / "src-ghidra-refine-run" / "data_units.tsv").read_text(encoding="utf-8")
        p.write_text(real.rstrip("\n") + "\nkl\t\t\tkey list only\n", encoding="utf-8", newline="\n")
        bits, bgm = "data_fd2_battle_spell_bit_mask_lookup_table", "consts_bgm_track"
        # an orchestrator's key list: a key no seed finds
        key = next(k for k, r in sorted(self.recs.items()) if r["class"] == "named_const" and k not in self.res.claims)
        (d / PL.KEYS_DIR).mkdir()
        (d / PL.KEYS_DIR / "kl.tsv").write_text(f"key\tfrom\tnote\n{key}\tdata/x.md\ttest\n", encoding="utf-8")
        out = d / "plan"
        res, _ = quiet(PL.plan, p, out, ["kl", bgm])
        js = (out / "units.wf.js").read_text(encoding="utf-8").split("\n")
        self.assertTrue(js[0].startswith("export const meta"))
        self.assertTrue(js[1].startswith("return {"))
        self.assertEqual(sorted(u["unit"] for u in res["units"]), sorted(["kl", bgm]))
        self.assertEqual({u["unit"]: u["stage"] for u in res["units"]}, {"kl": "new", bgm: "reviewed"})
        self.assertEqual(set(res["done"]), set(U.committed()))
        self.assertNotIn(325, res["unassigned_followups"])
        g = R.universe.read_tsv(out / "units" / bits / "ghidra.tsv")
        self.assertIn(("label", "00052024", bits), {(r["kind"], r["addr"], r["label"]) for r in g})
        fu = R.universe.read_tsv(out / "units" / bits / "followups.tsv")
        self.assertEqual([r["n"] for r in fu], ["325"])
        recs = R.universe.read_tsv(out / "units" / bgm / "records.tsv")
        self.assertTrue(recs and all(r["required"] == ("yes" if r["class"] in dr.VOCAB_CLASSES else "no") for r in recs))
        self.assertEqual([(r["why"], r["key"]) for r in R.universe.read_tsv(out / "units" / "kl" / "records.tsv")],
                         [("keys:data/x.md", key)])
        # the data evidence the judges are told to read
        self.assertTrue((out / "facts" / "data_evidence" / "access.tsv").is_file())
        self.assertTrue((out / "facts" / "data_evidence" / "items.tsv").is_file())
        # what no unit covers: the key-listed key is covered; uncovered records are unclaimed vocabulary
        unc = R.universe.read_tsv(out / "uncovered_records.tsv")
        self.assertEqual(len(unc), res["uncovered"]["records"])
        listed = {r["key"] for u in PL.read_units(p) for r in R.universe.read_tsv(out / "units" / u["unit"] / "records.tsv")}
        want = {k for k, r in self.recs.items() if r["class"] in dr.VOCAB_CLASSES and k not in self.res.claims} - listed
        self.assertEqual({r["key"] for r in unc}, want)
        ug = R.universe.read_tsv(out / "uncovered_ghidra.tsv")
        self.assertEqual(len(ug), res["uncovered"]["ghidra"])
        self.assertNotIn(bits, {r["label"] for r in ug})
        uu = R.universe.read_tsv(out / "uncovered_uint32.tsv")
        self.assertEqual(len(uu), len(dr.uint32_base()) - len(dr.data_rollcall(self.f, dr.RECORDS, reviewed=False).gtypes))

    def test_plan_rejects(self):
        d = fresh("plan_rejects")
        p = d / "units.tsv"
        p.write_text(HEADER + "x\tname:a\t1\t\n", encoding="utf-8", newline="\n")
        with self.assertRaises(SystemExit):
            PL.plan(p, d / "plan", ["nope"])
        with self.assertRaises(ValueError):
            PL.plan(p, REPO / "tools" / "x", [])

    def test_key_lists(self):
        d = fresh("keylists")
        p = d / "units.tsv"
        p.write_text(HEADER + "a\tname:x\t\t\nb\tname:y\t\t\n", encoding="utf-8", newline="\n")
        units = PL.read_units(p)
        k1, k2 = sorted(self.recs)[:2]
        kd = d / PL.KEYS_DIR
        kd.mkdir()
        (kd / "a.tsv").write_text(f"key\tfrom\tnote\n{k1}\tdata/r.md\t\n", encoding="utf-8")
        self.assertEqual(PL.read_key_lists(p, units, self.recs), {"a": {k1: "data/r.md"}})
        for name, files in (("no unit", {"c.tsv": f"key\tfrom\tnote\n{k2}\tx\t\n"}),
                            ("unknown key", {"b.tsv": "key\tfrom\tnote\nI:ffffffff:9\tx\t\n"}),
                            ("twice", {"b.tsv": f"key\tfrom\tnote\n{k1}\tx\t\n"}),
                            ("no from", {"b.tsv": f"key\tfrom\tnote\n{k2}\t\t\n"}),
                            ("columns", {"b.tsv": f"key\tnote\n{k2}\t\n"})):
            with self.subTest(name):
                for x in kd.glob("*.tsv"):
                    if x.name != "a.tsv":
                        x.unlink()
                for n, t in files.items():
                    (kd / n).write_text(t, encoding="utf-8")
                with self.assertRaises(SystemExit):
                    PL.read_key_lists(p, units, self.recs)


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
        # what had no place at planning: everything open on the real state
        R.write_tsv(cls.open_items(), PL.OPEN_COLS, cls.plan_dir / PL.OPEN_ITEMS)
        cls.work = d / "work"

    @classmethod
    def open_items(cls) -> list[dict]:
        return [x for x in PL.ghidra_items(cls.res) if x["_open"]]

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
        (rc, _), out = quiet(U.cmd_check, "t_unit", stage, self.plan_dir, self.work, self.repo, self.f)
        return rc, out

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
        # the unit's Ghidra row with no place (judged from the destinations, not from messages)
        self.record(label=False)
        rc, out = self.check("final")
        self.assertIn(f"ghidra row still failing: label {self.lab['label']} at {self.lab['addr']}", out)
        # other units' working files do not take part
        self.record()
        (self.repo / "rebuild_info" / "records" / "data" / "other.md").write_text("garbage\n", encoding="utf-8")
        self.assertEqual(self.check("final")[0], 0)
        # an item without a place that the plan did not have (as an apply that renames a label to a
        # name nothing knows would make): taken out of open_items.tsv, it fails the final check only
        other = next(x for x in self.open_items() if x["kind"] == "label" and x["label"] != self.lab["label"])
        key = lambda x: (x["kind"], x["addr"], x["label"])  # noqa: E731
        kept = [x for x in self.open_items() if key(x) != key(other)]
        self.assertEqual(len(kept), len(self.open_items()) - 1)
        R.write_tsv(kept, PL.OPEN_COLS, self.plan_dir / PL.OPEN_ITEMS)
        try:
            rc, out = self.check("final")
            self.assertIn(f"was not there at planning (made by this apply?): label {other['label']} at {other['addr']}", out)
            self.assertEqual(self.check("design")[0], 0)
        finally:
            R.write_tsv(self.open_items(), PL.OPEN_COLS, self.plan_dir / PL.OPEN_ITEMS)

    def test_2_commit(self):
        self.record()
        rc, out = quiet(U.cmd_commit, "t_unit", 1, 3, "test", self.plan_dir, self.work, self.repo, export=False, f=self.f)
        self.assertEqual(rc, 0, out)
        head = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
        self.assertIn(f"committed {head}", out)
        show = subprocess.run(["git", "-C", str(self.repo), "show", "--name-only", "--format=%B", "HEAD"],
                              capture_output=True, text=True, encoding="utf-8").stdout
        self.assertIn("Data-Object: t_unit", show)
        self.assertIn("rebuild_info/records/data/t_unit.md", show)
        self.assertNotIn("other.md", show)
        self.assertEqual(U.committed(self.repo), {"t_unit": head})
        # a retried applier: the earlier commit is reported, nothing new
        rc, out = quiet(U.cmd_commit, "t_unit", 1, 3, "x", self.plan_dir, self.work, self.repo, export=False, f=self.f)
        self.assertEqual(rc, 0)
        self.assertIn(f"committed {head}", out)
        self.assertEqual(U.committed(self.repo), {"t_unit": head})
        with self.assertRaises(SystemExit):
            U.cmd_commit("t_unit", 4, 3, "x", self.plan_dir, self.work, self.repo, export=False, f=self.f)
        # a revision after a consistency verdict commits again; --redo of an uncommitted unit is refused
        self.record(claims=[(self.keys[0], "0x01", ""), (self.keys[1], "-", "owned by x")])
        rc, out = quiet(U.cmd_commit, "t_unit", 1, 3, "redo", self.plan_dir, self.work, self.repo, export=False,
                        f=self.f, redo=head)
        self.assertEqual(rc, 0, out)
        again = U.committed(self.repo)["t_unit"]
        self.assertNotEqual(again, head)
        self.assertIn("重看", subprocess.run(["git", "-C", str(self.repo), "log", "-1", "--format=%s"],
                                           capture_output=True, text=True, encoding="utf-8").stdout)
        # a retried applier of the same revision: the revision's commit is reported, nothing new
        rc, out = quiet(U.cmd_commit, "t_unit", 1, 3, "redo", self.plan_dir, self.work, self.repo, export=False,
                        f=self.f, redo=head)
        self.assertEqual(rc, 0, out)
        self.assertIn(f"committed {again}", out)
        self.assertEqual(U.committed(self.repo)["t_unit"], again)
        with self.assertRaises(SystemExit):
            U.cmd_commit("nope", 1, 3, "x", self.plan_dir, self.work, self.repo, export=False, f=self.f, redo=head)


class ApplyMaps(unittest.TestCase):
    MAP = ("Module: E:\\out\\obj\\a.obj(life\\main.c)\n0002:00000010  x\n0002:00000014  y\n0002:00000018  z\n"
           "0001:00000000  fd2_f\nModule: E:\\out\\obj\\b.obj(anim\\b.c)\n0002:00000020  p\n0002:00000024  q\n")

    def maps(self, after: str) -> tuple[dict, dict]:
        d = fresh("maps")
        (d / "b.map").write_text(self.MAP, encoding="latin-1")
        (d / "a.map").write_text(after, encoding="latin-1")
        return A.map_symbols(d / "b.map"), A.map_symbols(d / "a.map")

    def test_moved(self):
        b, a = self.maps(self.MAP.replace("00000010  x", "0000001c  x"))
        mv, gone, new = A.moved(b, a)
        self.assertEqual(mv, {"life/main.c": ["y", "z", "x"]})
        self.assertEqual((gone, new), ([], []))
        b, a = self.maps(self.MAP.replace("  q\n", "  r\n"))
        mv, gone, new = A.moved(b, a)
        self.assertEqual((mv, gone, new), ({}, ["q"], ["r"]))

    def test_real_map(self):
        """The map of a real build: every data_fd2_ global src/*.c defines is a data symbol of the
        module of its defining file."""
        r = subprocess.run([sys.executable, "tools/fd2_build/build_fd2.py"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])
        d = fresh("realmap")
        shutil.copyfile(A.OUT / "fd2.map", d / "fd2.map")
        syms = A.map_symbols(d / "fd2.map")
        where = {n: m for m, ns in syms.items() for n in ns}
        defined = {}
        for p in sorted((REPO / "src").rglob("*.c")):
            t = A.strip_comments(p.read_text(encoding="utf-8", errors="replace"))
            for m in re.finditer(r"^(?!extern)[A-Za-z_][^;(]*?\b(data_fd2_\w+)\s*(\[[^;]*\])?\s*[;=]", t, re.M):
                defined[m.group(1)] = p.relative_to(REPO / "src").as_posix()
        self.assertGreater(len(defined), 300)
        for n, f in defined.items():
            mod = where.get(n) or where.get("_" + n)
            self.assertIsNotNone(mod, n)
            self.assertEqual(mod.lower(), f.lower(), n)

    def test_address_uses_real(self):
        rows = A.address_uses(["data_fd2_battle_combat_speech_bubble_pos_pairs"])
        self.assertTrue(any("&data_fd2_battle_combat_speech_bubble_pos_pairs[2]" in r for r in rows), rows)

    def test_address_uses_forms(self):
        d = fresh("addr_src")
        (d / "include").mkdir()
        (d / "a.c").write_text(
            "uint8 tab[4];\n"                                   # 1 the definition: not a use
            "x = tab[1];\n"                                     # 2 indexing: not a use
            "memcpy(tab, y, 4);\n"                              # 3 array decays to a pointer
            "p = (uint8 *)&s;\n"                                # 4 cast of an address
            "q = &s;\n"                                         # 5 address
            "v = s;\n"                                          # 6 a scalar read: not a use
            "#pragma aux f = \\\n"                              # 7
            "  \"mov eax, s\" \\\n"                             # 8 inline assembly naming it
            "  modify [eax];\n"                                 # 9
            "w = s + 1;\n", encoding="utf-8")                   # 10 scalar arithmetic: not a use
        rows = A.address_uses(["tab", "s"], d)
        lines = sorted(int(r.split(":")[2]) for r in rows)
        self.assertEqual(lines, [3, 4, 5, 8])

    def test_function_changes(self):
        head = (REPO / "ghidra_snapshot" / "functions.txt").read_text(encoding="utf-8")
        first = next(ln for ln in head.split("\n") if ln and not ln.startswith(("#", " ")))
        now = head.replace(first, first.replace("__cdecl", "__stdcall", 1), 1)
        out = A.function_changes(head, now)
        self.assertEqual(len(out), 1)
        self.assertIn("__stdcall", out[0])


class ApplyState(unittest.TestCase):
    """apply.py's state checks, with its work directory in the test directory."""

    def setUp(self):
        self.saved = A.WORK, U.STATE_FILE
        A.WORK = fresh("apply")
        U.STATE_FILE = A.WORK / "ghidra_state.txt"

    def tearDown(self):
        A.WORK, U.STATE_FILE = self.saved

    def test_ghidra_equals_head(self):
        # no digest recorded: Ghidra (saved, snapshot equal to HEAD's) is taken as HEAD's state
        (ok, diff), out = quiet(A.ghidra_matches_head)
        self.assertTrue(ok, diff)
        self.assertIn("no digest recorded for HEAD", out)
        head, digest = U.recorded_state()
        self.assertEqual(head, U.head_commit())
        self.assertRegex(digest, r"^[0-9a-f]{64}$")
        # the same digest twice; recorded, the check passes silently
        self.assertEqual(U.ghidra_state(digest=True)["digest"], digest)
        (ok, diff), out = quiet(A.ghidra_matches_head)
        self.assertTrue(ok, diff)
        self.assertNotIn("no digest recorded", out)
        rc, out = quiet(A.cmd_ghidra)
        self.assertEqual(rc, 0, out)
        self.assertIn("snapshot files differing from HEAD: -", out)
        self.assertIn("the same as HEAD's", out)
        self.assertIn("error bookmarks 0", out)
        # references or equates that differ from HEAD's (a recorded digest that does not match)
        U.record_state(U.head_commit(), "0" * 64)
        (ok, diff), _ = quiet(A.ghidra_matches_head)
        self.assertFalse(ok)
        self.assertIn("references or equates", diff[0])
        self.assertEqual(quiet(A.refuse_ghidra, diff)[0], 3)

    def test_reset_needs_begin(self):
        with self.assertRaises(SystemExit):
            A.cmd_reset()

    def test_error_bookmarks(self):
        d = fresh("bookmarks")
        (d / "bookmarks.txt").write_text("# address | type | category | comment\n"
                                         "00010000 | Analysis | Found Code | x\n"
                                         "00010001 | Error | Bad Instruction | y\n", encoding="utf-8")
        self.assertEqual(len(U.error_bookmarks(d)), 1)


class Consistency(Base):
    def test_suspects(self):
        Cl = dr.Claim
        recs = {"I:1:1": {"_func": "f", "class": "named_const"}, "I:2:1": {"_func": "g", "class": "named_const"},
                "I:3:1": {"_func": "g", "class": "named_const"}}

        class Fx:
            imm = {"I:1:1": {"value": "0x10", "subject": "param:h#0"}, "I:2:1": {"value": "0x10", "subject": "param:h#0"},
                   "I:3:1": {"value": "0x11", "subject": "param:h#1"}}
        claims = [Cl("data/a.md", 1, "I:1:1", "X_TEN", ""), Cl("data/b.md", 1, "I:2:1", "0x10", ""),
                  Cl("data/b.md", 2, "I:3:1", "X_TEN", "")]
        idx = C.index_rows(claims, recs, Fx)
        sus = C.suspects(idx, {"Y": ["h1", "h2"], "Z": ["h1"]})
        kinds = sorted(s["kind"] for s in sus)
        self.assertEqual(kinds, ["enum_twice", "name_values", "value_names"])
        vn = next(s for s in sus if s["kind"] == "value_names")
        self.assertEqual(vn["keys"], "I:1:1,I:2:1")
        self.assertEqual(vn["units"], "a,b")
        # the id changes when a member joins
        self.assertNotEqual(vn["group"], C.group_id("value_names", "param:h#0=0x10", ["I:1:1", "I:2:1", "I:9:1"]))
        # an enum_twice group keeps its id when the enums move to other lines
        a = C.suspects([], {"Y": ["x.h:10 enum a", "x.h:20 enum b"]})
        b = C.suspects([], {"Y": ["x.h:12 enum a", "x.h:25 enum b"]})
        self.assertEqual(a[0]["group"], b[0]["group"])

    def test_judged_verdicts(self):
        d = fresh("judged")
        p = d / "units.tsv"
        p.write_text(HEADER, encoding="utf-8")
        (d / C.JUDGED).write_text("group\tkind\tverdict\tnote\ng1\tk\tconsistent\tok\ng2\tk\trevise\tfix\n"
                                  "g3\tk\tresolved\tredone\n", encoding="utf-8")
        self.assertEqual(C.read_judged(p), {"g1", "g3"})          # a revise group stays a suspect
        for bad in ("g4\tk\tmaybe\tx\n", "g4\tk\tconsistent\t\n"):
            with self.subTest(bad):
                (d / C.JUDGED).write_text("group\tkind\tverdict\tnote\n" + bad, encoding="utf-8")
                with self.assertRaises(SystemExit):
                    C.read_judged(p)

    def test_releases(self):
        Cl = dr.Claim
        recs = {k: {"_func": "f", "class": "named_const"} for k in ("K1", "K2", "K3", "K4", "K5")}
        claims = [Cl("data/a.md", 1, "K1", "-", "x"), Cl("data/a.md", 2, "K2", "-", "x"),
                  Cl("data/a.md", 3, "K3", "-", "x"), Cl("data/a.md", 4, "K4", "-", "x"),
                  Cl("data/a.md", 5, "K5", "-", "x")]
        owner = {"K1": Cl("data/b.md", 1, "K1", "B1", ""), "K2": Cl("data/c.md", 1, "K2", "C1", "")}
        rows = C.releases(claims, recs, owner, {"b": {"K2": "data/a.md"}, "d": {"K3": "data/a.md"}},
                          {"K4": {"e"}}, {"a", "b", "c"})
        st = {r["key"]: r["status"] for r in rows}
        self.assertEqual(st["K1"], "claimed")
        self.assertTrue(st["K2"].startswith("FAIL claimed by c"))
        self.assertEqual(st["K3"], "pending")
        self.assertEqual(st["K4"], "pending")
        self.assertTrue(st["K5"].startswith("FAIL no unit"))

    def test_naming_on_headers(self):
        d = fresh("naming_src")
        (d / "include").mkdir()
        (d / "include" / "x.h").write_text(
            "typedef struct good_s { uint8 hp; uint8 bFlag; } good_s;\n"
            "enum team { TEAM_PLAYER = 0, team_bad = 1 };\n"
            "enum other { TEAM_PLAYER2, TEAM_PLAYER };\n"
            "typedef uint8 thing_t;\n", encoding="utf-8")
        enums, naming = C.header_names(d)
        self.assertEqual(len(enums["TEAM_PLAYER"]), 2)
        self.assertEqual(sorted(n["name"] for n in naming), ["bFlag", "team_bad", "thing_t"])

    def test_real_run(self):
        d = fresh("consistency")
        p = REPO / ".scratch" / "src-ghidra-refine-run" / "data_units.tsv"
        s, _ = quiet(C.run, p, d / "noplan", d / "out", self.f)
        idx = R.universe.read_tsv(d / "out" / "index.tsv")
        committed = set(U.committed())
        self.assertEqual({r["unit"] for r in idx}, committed & {r["unit"] for r in idx})
        self.assertEqual(len(idx), s["claims"])
        self.assertTrue((d / "out" / "groups.wf.js").read_text(encoding="utf-8").split("\n")[1].startswith("return {"))


def run_wf(script: str, data: dict, args: dict) -> dict:
    """A workflow script in V8 with stand-ins: workflow() returns data, agent() fails the test."""
    from py_mini_racer import MiniRacer
    body = (HERE / script).read_text(encoding="utf-8").replace("export const meta", "const meta", 1)
    js = ("var __log = [];\n"
          "async function __run(args) {\n"
          f"  const workflow = async () => ({json.dumps(data)});\n"
          "  const agent = async () => { throw new Error('agent() called in a dry run') };\n"
          "  const log = (m) => __log.push(m);\n"
          "  const phase = () => {};\n"
          f"{body}\n}}\n"
          f"__run({json.dumps(args)}).then(r => JSON.stringify({{r: r, log: __log}}), e => JSON.stringify({{error: String(e)}}))")
    v8 = MiniRacer()                       # kept alive until the promise resolves (its loop closes with it)
    out = json.loads(v8.eval(js).get(timeout=60))
    v8.close()
    if "error" in out:
        raise AssertionError(out["error"])
    return out


class DesignWorkflowDry(unittest.TestCase):
    def data(self, n: int, done: tuple = (), stages: dict | None = None) -> dict:
        units = [{"n": i + 1, "unit": f"u{i + 1}", "seeds": [], "counts": {"records": 1, "required": 1, "ghidra": 0,
                                                                         "followups": 0},
                  "note": "", "stage": (stages or {}).get(f"u{i + 1}", "new")} for i in range(n)]
        return {"total": n, "dir": "x", "done": list(done), "done_commits": {u: "abc1234" for u in done},
                "units": units}

    def test_all_commit(self):
        o = run_wf("design.wf.js", self.data(8), {"plan": "x", "concurrency": 3, "dry": {}})["r"]
        self.assertEqual(o["committed"], 8)
        self.assertLessEqual(o["max_running"], 3)
        self.assertEqual(o["max_applying"], 1)
        self.assertEqual(o["failed"], [])

    def test_restart_waits_for_applier(self):
        # u7 designs while u1.. are being applied (dry durations grow with the unit number): without
        # the wait in restartGhidra this restart would begin under a running applier (checked by
        # removing the wait: restart_during_apply becomes 1)
        o = run_wf("design.wf.js", self.data(8), {"plan": "x", "concurrency": 4,
                                                  "dry": {"ghidra_down": ["u7"], "apply_down": ["u2"]}})["r"]
        self.assertEqual(o["committed"], 8)
        self.assertGreaterEqual(o["restarts"], 1)
        self.assertEqual(o["restart_during_apply"], 0)

    def test_outcomes(self):
        o = run_wf("design.wf.js", self.data(6), {"plan": "x", "concurrency": 2, "dry": {
            "revise": ["u1", "u2", "u2"], "blocked": ["u3"], "changed": ["u4"], "partial": ["u5"]}})["r"]
        got = {r["unit"]: r["rounds"] for r in o["results"]}
        self.assertEqual(got.get("u1"), 2)
        self.assertNotIn("u2", got)
        self.assertIn("3 輪", dict((x["unit"], x["why"]) for x in o["failed"])["u2"])
        self.assertIn("u3", [x["unit"] for x in o["failed"]])
        self.assertEqual([g["unit"] for g in o["full_gate"]], ["u4"])
        self.assertIn("u5", got)
        self.assertEqual(o["calls"].get("design:u5"), 2)

    def test_state_stops(self):
        o = run_wf("design.wf.js", self.data(4), {"plan": "x", "concurrency": 1, "dry": {"state": ["u1"]}})["r"]
        self.assertTrue(o["stopped"])
        self.assertEqual(o["committed"], 0)
        self.assertEqual([x["unit"] for x in o["failed"]], ["u1"])
        self.assertIn("狀態不一致", o["failed"][0]["why"])
        self.assertEqual(sorted(o["not_finished"]), ["u2", "u3", "u4"])   # stopped, not failed

    def test_restarts_in_two_generations(self):
        # u1 reports at once; u7 starts designing after that restart and reports again: two restarts
        o = run_wf("design.wf.js", self.data(8), {"plan": "x", "concurrency": 4, "dry": {"ghidra_down": ["u1", "u7"]}})["r"]
        self.assertEqual(o["restarts"], 2)
        self.assertEqual(o["committed"], 8)

    def test_limit_stage_and_redo(self):
        data = self.data(5, done=("u1",), stages={"u2": "reviewed"})
        o = run_wf("design.wf.js", data, {"plan": "x", "limit": 2, "dry": {}, "redo": {"u1": ["fix it"]}})["r"]
        self.assertEqual(sorted(r["unit"] for r in o["results"]), ["u1", "u2", "u3"])
        self.assertTrue(next(r for r in o["results"] if r["unit"] == "u1")["redo"])
        self.assertEqual(o["committed"], 3)                     # u1 was committed before; u2, u3 now
        self.assertEqual(next(r for r in o["results"] if r["unit"] == "u2")["rounds"], 0)
        with self.assertRaises(AssertionError):
            run_wf("design.wf.js", data, {"plan": "x", "dry": {}, "redo": {"u4": ["x"]}})


class ConsistencyWorkflowDry(unittest.TestCase):
    def test_redo_object(self):
        data = {"index": "x", "groups": [
            {"group": "g1", "kind": "value_names", "detail": "", "units": ["a", "b"], "keys": ["K"]},
            {"group": "g2", "kind": "name_values", "detail": "", "units": ["a"], "keys": ["K2"]}]}
        o = run_wf("consistency.wf.js", data, {"groups": "x", "dry": {"revise": ["g1"]}})["r"]
        self.assertEqual({j["group"]: j["verdict"] for j in o["judged"]}, {"g1": "revise", "g2": "consistent"})
        self.assertEqual(o["redo"], {"a": ["[g1] dry"], "b": ["[g1] dry"]})
        # a judge that cannot judge (Ghidra down) leaves the group unjudged
        o = run_wf("consistency.wf.js", data, {"groups": "x", "dry": {"unable": ["g2"]}})["r"]
        self.assertEqual([j["group"] for j in o["judged"]], ["g1"])
        self.assertEqual([u["group"] for u in o["unanswered"]], ["g2"])


class Purge(Base):
    def test_check_mode_changes_nothing(self):
        before = {(r["addr"], r["name"]) for r in self.f.df["labels"] if r["name"].startswith("fix_off32_")}
        self.assertEqual(quiet(P.purge, TEST / "purge", apply=False)[0], 0)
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
