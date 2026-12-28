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
import assign_releases as AR  # noqa: E402
import consistency as C  # noqa: E402
import decisions as DEC  # noqa: E402
import draft_units as DU  # noqa: E402
import fix_off32_purge as P  # noqa: E402
import plan as PL  # noqa: E402
import unit as U  # noqa: E402

dr = U.dr
R = dr.rollcall
REPO = U.REPO
TEST = REPO / "workspace" / "data_design" / "test"
# commits end with attribution lines of the tests' own, not those of a run; outside what tests wipe
ATTRIBUTION = TEST.parent / "test_attribution.txt"
ATTRIBUTION.parent.mkdir(parents=True, exist_ok=True)
ATTRIBUTION.write_text("Co-Authored-By: Test Model <test@example.invalid>\n", encoding="utf-8", newline="\n")
os.environ["FD2_REWRITE_ATTRIBUTION"] = str(ATTRIBUTION)
HEADER = "unit\tseeds\tfollowups\tnote\n"
# the marker behind which a transcribed record's note keeps its neutral target (written here without
# tools/data_design/transcribe.py, whose own tests pin its value)
MARKER = chr(0x3010) + "中性寫法" + chr(0x3011)
TARGET, NOTE = R.CLASSIFY_COLS.index("target"), R.CLASSIFY_COLS.index("note")


def stage1(r: dict) -> str:
    """The stage-1 target of a classification record, read without the tool."""
    return r["note"].split(MARKER, 1)[1] if MARKER in r["note"] else r["target"]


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


def committed_list(d: Path) -> Path:
    """A unit list of the committed units only (their rows of the real list, in its order): what
    the real list was before any unit of the draft was appended."""
    real = REPO / ".scratch" / "src-ghidra-refine-run" / "data_units.tsv"
    done = set(U.committed())
    lines = real.read_text(encoding="utf-8").split("\n")
    p = d / "committed_units.tsv"
    p.write_text("\n".join([lines[0]] + [l for l in lines[1:] if l.split("\t")[0] in done]) + "\n",
                 encoding="utf-8", newline="\n")
    return p


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def unclaimed_copy(src: Path, dst: Path, keys: set[str]) -> Path:
    """A copy of the records directory src at dst in which no data record claims keys any more: their
    '## 紀錄對應' rows are deleted (the rows releasing a key, '-', are kept), and their classification
    records are given back the neutral target the transcription kept in the note (the state of a
    record no object has claimed yet), written without the tool."""
    rmtree(dst)
    shutil.copytree(src, dst)
    for p in sorted((dst / "data").glob("*.md")):
        lines = p.read_bytes().decode("utf-8").split("\n")
        keep, inside = [], False
        for ln in lines:
            if ln.startswith("## "):
                inside = ln.strip() == f"## {dr.CLAIM_HEAD}"
            cells = R.split_row(ln) if inside else []
            if len(cells) == 3 and cells[0] in keys and cells[1] != dr.RELEASE:
                continue
            keep.append(ln)
        if len(keep) != len(lines):
            p.write_bytes("\n".join(keep).encode("utf-8"))
    for p in sorted((dst / "classify").glob("*.tsv")):
        lines = p.read_bytes().decode("utf-8").split("\n")
        out = []
        for ln in lines:
            cells = ln.split("\t")
            if len(cells) > NOTE and cells[0] in keys and MARKER in cells[NOTE]:
                before, old = cells[NOTE].split(MARKER, 1)
                cells[TARGET], cells[NOTE] = old, before[:-1] if before.endswith(" ") else before
                ln = "\t".join(cells)
            out.append(ln)
        if out != lines:
            p.write_bytes("\n".join(out).encode("utf-8"))
    return dst


@contextlib.contextmanager
def records_from(src: Path):
    """plan.py and draft_units.py read the records directory src instead of HEAD's records."""
    orig = U.records_copy

    def copy(_unit: str, d: Path, *_a, **_k) -> Path:
        rmtree(d / "records")
        shutil.copytree(src, d / "records")
        return d / "records"
    U.records_copy = copy
    try:
        yield
    finally:
        U.records_copy = orig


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
        # the records committed in HEAD, as plan.py and unit.py read them: the half-written designs a
        # workflow leaves in the working tree take no part
        head = U.records_copy("_test_no_unit", TEST / "head")
        res = dr.data_rollcall(f, head, reviewed=False)
        Base._shared = {"f": f, "res": res, "recs": res.rres.recs, "head": head}
        for k, v in Base._shared.items():
            setattr(cls, k, v)

    @classmethod
    def free(cls) -> dict:
        """HEAD's records with the claims of some keys taken out (unclaimed_copy), built once: the
        state of the design while records were still to be claimed, for the tools that work on such
        records (HEAD may have none left: at the end of stage 2 every one is claimed). The keys,
        picked from HEAD's claims:
        - the named_const keys of the value with the most claimed named_const keys among the values
          used at DU.VALUE_POSITIONS or more uses (draft_units.py's values for the base-vocabulary
          judge need DU.VALUE_COUNT of them);
        - the keys a committed record released (each is claimed by the unit it was released to);
        - the keys of the parameter use (param:<func>#<k>) that no committed unit seeds with the
          most claimed keys (draft_units.py's param rule).
        Returns {"rec": the records copy, "res": its data roll-call, "recs": its classification
        records, "claims": its claims, "keys": the keys}."""
        if hasattr(Base, "_free"):
            return Base._free
        claims, imm = cls.res.claims, cls.f.fx.imm
        nc = [k for k, r in cls.recs.items() if r["class"] == "named_const" and k in claims and imm.get(k, {}).get("value")]
        per_value = collections.defaultdict(list)
        for k in nc:
            per_value[int(imm[k]["value"], 16)].append(k)
        wide = {v: ks for v, ks in per_value.items() if len({imm[k]["subject"] for k in ks}) >= DU.VALUE_POSITIONS}
        assert wide, f"no value of claimed named_const keys is used at {DU.VALUE_POSITIONS} or more uses"
        v_keys = max(wide.values(), key=lambda ks: (len(ks), -int(imm[ks[0]]["value"], 16)))
        assert len(v_keys) >= DU.VALUE_COUNT, f"the most claimed value has {len(v_keys)} keys, fewer than {DU.VALUE_COUNT}"
        released = {k for _, k in PL.released_pairs(cls.head)} & set(claims)
        assert released, "no released key is claimed by another unit"
        seeded = {s for u in PL.read_units(committed_list(fresh("free_list"))) for s in u["seeds"]}
        per_param = collections.defaultdict(set)
        for k in claims:
            for part in imm.get(k, {}).get("subject", "").split("|"):
                if DU.PARAM_USE.match(part) and part not in seeded and cls.recs.get(k, {}).get("class") in dr.VOCAB_CLASSES:
                    per_param[part].add(k)
        assert per_param, "no claimed key is used as a parameter that no committed unit seeds"
        p_keys = max(sorted(per_param.items()), key=lambda kv: len(kv[1]))[1]
        keys = set(v_keys) | released | p_keys
        rec = unclaimed_copy(cls.head, TEST / "free" / "records", keys)
        res = dr.data_rollcall(cls.f, rec, reviewed=False)
        assert not keys & set(res.claims), "the copy still claims some of the keys taken out"
        Base._free = {"rec": rec, "res": res, "recs": res.rres.recs, "claims": res.claims, "keys": keys}
        return Base._free


class UnitList(unittest.TestCase):
    def write(self, text: str) -> Path:
        p = fresh("units") / "units.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return p

    def test_good(self):
        p = self.write(HEADER + "a\tstruct:runtime_char,range:00052024-0005202c\t325\tx\n"
                       "b\tparam:fd2_x#1,name:data_fd2_y\t\t\n"
                       "c\tvalue:0x140,rest:gfx/blitspr.c,range:.image::00000000-00000010\t\t\n")
        us = PL.read_units(p)
        self.assertEqual([(u["n"], u["unit"], u["followups"]) for u in us], [(1, "a", [325]), (2, "b", []), (3, "c", [])])
        self.assertEqual(PL.ranges_of(us[0]), [("", 0x52024, 0x5202C)])
        self.assertEqual(PL.ranges_of(us[2]), [(".image", 0, 0x10)])

    def test_bad(self):
        for name, text in (("cols", "unit\tseeds\tnote\n"),
                           ("seed", HEADER + "a\tstruct:\t\t\n"),
                           ("range", HEADER + "a\trange:52024-5202c\t\t\n"),
                           ("empty range", HEADER + "a\trange:0005202c-00052024\t\t\n"),
                           ("kind", HEADER + "a\tglobal:x\t\t\n"),
                           ("value without 0x", HEADER + "a\tvalue:140\t\t\n"),
                           ("rest outside src", HEADER + "a\trest:../x.c\t\t\n"),
                           ("rest not a .c file", HEADER + "a\trest:gfx/x.h\t\t\n"),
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
        # the seed searches the stage-1 targets: of a transcribed record, the neutral writing its note
        # keeps (read here without the tool)
        for k in got:
            r = self.recs[k]
            subj = self.f.fx.imm.get(k, {}).get("subject", "")
            self.assertTrue("item_effect" in R.target_identifiers(stage1(r)) or "m:f:item_effect." in subj, k)
            self.assertIn(r["class"], PL.CANDIDATE)
        for k, r in self.recs.items():
            if r["class"] in PL.CANDIDATE and "item_effect" in R.target_identifiers(stage1(r)):
                self.assertIn(k, got)
        # among them, transcribed records whose src/ writing no longer names the type
        self.assertTrue(any(MARKER in self.recs[k]["note"] and "item_effect" in R.target_identifiers(stage1(self.recs[k]))
                            and "item_effect" not in R.target_identifiers(self.recs[k]["target"]) for k in got))
        # name: as well, on a data_fd2_ global that a transcribed candidate names only in its stage-1 target
        ident = next((i for k, r in sorted(self.recs.items()) if r["class"] in PL.CANDIDATE and MARKER in r["note"]
                      for i in sorted(R.target_identifiers(stage1(r)) - R.target_identifiers(r["target"]))
                      if i.startswith("data_fd2_")), None)
        self.assertIsNotNone(ident, "no transcribed candidate names a data_fd2_ global only in its stage-1 target")
        got = self.cand([f"name:{ident}"])
        for k, r in self.recs.items():
            if r["class"] in PL.CANDIDATE and ident in R.target_identifiers(stage1(r)):
                self.assertIn(k, got)

    def test_fields_aid(self):
        keys = sorted(self.cand(["struct:runtime_char"]))
        # the aid reads the stage-1 writings ("runtime_char +0x3C"), which a transcribed record keeps
        # at the end of its note (tools/data_design/transcribe.py)
        self.assertTrue(any(MARKER in self.recs[k]["note"] for k in keys))
        rows = PL.struct_fields(self.recs, keys, ["runtime_char"])
        offs = [int(r["offset"].split("+")[1], 16) for r in rows]
        self.assertEqual(offs, sorted(offs))
        self.assertIn(0x3C, offs)
        self.assertIn(0x4E, offs)
        # a longer identifier that starts with the type name is not the type
        self.assertEqual(PL.struct_fields({"k": {"target": "runtime_char_array_ptr +0x10", "note": "", "class": "x"}}, ["k"],
                                          ["runtime_char"]), [])

    def test_every_defect_has_a_place(self):
        access = PL.Access(self.f)
        # HEAD need not have a defect: to those it has are added one of an access, on the first
        # directly accessed key of each address space, and one of a mid-item label
        planted = {}
        for r in self.f.dres.access:
            if r["key"].startswith("M:") and r["via"] == "direct":
                planted.setdefault(PL.split_addr(r["addr"])[0], r["key"])
        self.assertIn("", planted)
        extra = [f"undef:{k}" for k in planted.values()] + ["mid:0005abcd:x_y"]
        res = dr.Result(dests=self.res.dests, defects=self.res.defects + [
            {"defect": d, "func": "", "detail": "", "exception": ""} for d in extra])
        items = PL.ghidra_items(res, access)
        defects = [x for x in items if x["kind"] == "defect"]
        self.assertEqual(len(defects), len(res.defects))
        # the addresses of the accesses, read independently from the data evidence
        direct = collections.defaultdict(set)
        for r in self.f.dres.access:
            if r["key"] and r["via"] == "direct":
                direct[r["key"]].add(r["addr"])
        for x in defects:
            if x["label"].startswith("mid:"):
                a = x["label"].split(":", 1)[1].rsplit(":", 1)[0]
                self.assertEqual(x["_at"], [PL.split_addr(a)], x)
            else:
                self.assertEqual(x["_key"], x["label"].split(":", 1)[1])
                self.assertTrue(x["_at"], x)                   # every defect of an access has a place
                self.assertEqual({(sp + "::" if sp else "") + f"{a:08x}" for sp, a in x["_at"]}, direct[x["_key"]])
                # the unit whose range holds the accessed address gets it, with no record on its key
                sp, a = x["_at"][0]
                seed = f"range:{sp + '::' if sp else ''}{a:08x}-{a + 1:08x}"
                self.assertIn(x, PL.ghidra_rows(items, {"seeds": [seed]}, set()))
        # an overlay mid-item label lies in its overlay space
        fake = dr.Result(dests=[], defects=[{"defect": "mid:.image::0001abcd:x_y", "func": "", "detail": "",
                                             "exception": ""}])
        it = PL.ghidra_items(fake)
        self.assertEqual(it[0]["_at"], [(".image", 0x1ABCD)])
        self.assertEqual(PL.ghidra_rows(it, {"seeds": ["range:.image::0001abcd-0001abce"]}, set()), it)
        self.assertEqual(PL.ghidra_rows(it, {"seeds": ["range:0001abcd-0001abce"]}, set()), [])

    def test_overlay_range_holds_the_overlay_labels(self):
        items = PL.ghidra_items(self.res, PL.Access(self.f))
        want = [x for x in items if x["kind"] == "label" and "::" in x["addr"]]
        self.assertTrue(want)
        blk = next(b for b in self.f.df["blocks"] if b["overlay"] == "yes")
        sp, lo = PL.split_addr(blk["start"])
        hi = PL.split_addr(blk["end"])[1] + 1
        got = PL.ghidra_rows(items, {"seeds": [f"range:{sp}::{lo:08x}-{hi:08x}"]}, set())
        self.assertEqual([x for x in got if x["kind"] == "label"], want)

    def test_value_seed_against_imm_tsv(self):
        counts = collections.Counter(int(r["value"], 16) for k, r in self.f.fx.imm.items()
                                     if k in self.recs and self.recs[k]["class"] in PL.CANDIDATE)
        v = counts.most_common(1)[0][0]
        want = set()
        for r in R.universe.read_tsv(TEST / "facts" / "rollcall" / "evidence" / "imm.tsv"):
            if r["key"] in self.recs and self.recs[r["key"]]["class"] in PL.CANDIDATE and int(r["value"], 16) == v:
                want.add(r["key"])
        self.assertEqual(set(self.cand([f"value:{v:#x}"])), want)

    def test_whole_address_space_range(self):
        # a range is searched, not walked address by address
        got = self.cand(["range:00000000-ffffffff"])
        want = {r["key"] for r in self.f.dres.access if r["key"] and "::" not in r["addr"] and r["key"] in self.recs
                and self.recs[r["key"]]["class"] in PL.CANDIDATE}
        self.assertEqual(set(got), want)

    def test_claimed_records_are_no_candidates_of_other_units(self):
        mine = {k for k, c in self.res.claims.items() if c.file == "data/runtime_char.md"}
        self.assertTrue(mine)
        u = {"unit": "another", "seeds": ["struct:runtime_char"]}
        self.assertFalse(mine & set(PL.candidates(self.f, self.recs, u, self.res.claims)))
        own = PL.candidates(self.f, self.recs, {"unit": "runtime_char", "seeds": ["struct:runtime_char"]}, self.res.claims)
        self.assertTrue(mine & set(own))
        # a released key stays a candidate of the others
        rel = {c.key for c in dr.read_claims(self.head, []) if c.src == dr.RELEASE} - set(self.res.claims)
        if rel:
            self.assertTrue(rel & set(PL.candidates(self.f, self.recs, {"unit": "another", "seeds": [
                f"value:{int(self.f.fx.imm[k]['value'], 16):#x}" for k in sorted(rel) if k in self.f.fx.imm][:1]},
                self.res.claims)))

    def test_rest_seed(self):
        # on the records with some claims taken out (Base.free): HEAD may have no record left to claim
        free = self.free()
        recs, claims = free["recs"], free["claims"]
        files = PL.function_files()
        path = collections.Counter(files[r["_func"]] for k, r in recs.items()
                                   if r["class"] in dr.VOCAB_CLASSES and k not in claims
                                   and r["_func"] in files).most_common(1)[0][0]
        text = (REPO / "src" / path).read_text(encoding="utf-8", errors="replace")
        units = [{"unit": "p", "seeds": ["value:0x140"]}, {"unit": "r", "seeds": [f"rest:{path}"]}]
        found = PL.find_candidates(self.f, recs, units, {"p": {}, "r": {}}, claims, PL.Access(self.f))
        got = set(found["r"])
        self.assertTrue(got)
        for k in got:
            r = recs[k]
            self.assertIn(r["class"], dr.VOCAB_CLASSES)
            self.assertNotIn(k, claims)
            self.assertNotIn(k, found["p"])
            self.assertRegex(text, r"\b" + re.escape(r["_func"]) + r"\s*\(")       # its function is in the file
            self.assertEqual(found["r"][k], {f"rest:{path}"})
        # every required unclaimed record of the file's functions is in one of the two units
        for k, r in recs.items():
            if files.get(r["_func"]) == path and r["class"] in dr.VOCAB_CLASSES and k not in claims:
                self.assertTrue(k in got or k in found["p"], k)
        # a key list takes a key out of the rest
        k0 = sorted(got)[0]
        found = PL.find_candidates(self.f, recs, units, {"p": {k0: "data/x.md"}}, claims, PL.Access(self.f))
        self.assertNotIn(k0, found["r"])
        for bad in ([{"unit": "r", "seeds": ["rest:no/such.c"]}],
                    [{"unit": "r", "seeds": [f"rest:{path}"]}, {"unit": "s", "seeds": [f"rest:{path}"]}]):
            with self.assertRaises(SystemExit):
                PL.find_candidates(self.f, recs, bad, {}, claims, PL.Access(self.f))

    def test_followup_suggestions(self):
        fu = {int(r["n"]): r for r in R.universe.read_tsv(PL.FOLLOWUPS)}
        blocks = [(PL.split_addr(b["start"])[1], PL.split_addr(b["end"])[1]) for b in self.f.df["blocks"]
                  if b["overlay"] == "no"]
        n, a = next((n, int(m.group(1), 16)) for n, r in sorted(fu.items())
                    for m in [re.search(r"\b0[xX]([0-9A-Fa-f]{4,8})\b", r["text"])]
                    if m and any(lo <= int(m.group(1), 16) <= hi for lo, hi in blocks))
        units = [{"unit": "hit", "seeds": [f"range:{a:08x}-{a + 1:08x}"]}, {"unit": "miss", "seeds": ["value:0x1"]}]
        rows = PL.followup_suggestions(units, [n], fu, self.f.df["labels"])
        self.assertEqual([(r["n"], r["units"]) for r in rows], [(str(n), "hit")])
        self.assertIn(f"0x{a:x}", rows[0]["why"])
        # an address in a block of instructions is asm the follow-up cites: it suggests nothing
        code = PL.code_blocks(self.f)
        self.assertTrue(code and all(any(lo <= x < hi for lo, hi in code) for x in self.f.fx.order))
        self.assertEqual(PL.followup_suggestions(units, [n], fu, self.f.df["labels"], [(a, a + 1)])[0]["units"], "")
        # a data_fd2_ name: the unit seeding the name, and the unit whose range holds its label
        lab = next(r for r in self.f.df["labels"] if r["name"].startswith("data_fd2_") and "::" not in r["addr"])
        fake = {1: {"text": f"see {lab['name']} here"}}
        a = int(lab["addr"], 16)
        units = [{"unit": "byname", "seeds": [f"name:{lab['name']}"]}, {"unit": "byrange", "seeds": [f"range:{a:08x}-{a + 4:08x}"]},
                 {"unit": "other", "seeds": ["name:data_fd2_other_thing"]}]
        self.assertEqual(PL.followup_suggestions(units, [1], fake, self.f.df["labels"])[0]["units"], "byname,byrange")
        self.assertEqual(PL.followup_suggestions(units, [1], {1: {"text": "nothing"}}, self.f.df["labels"])[0]["units"], "")


class Plan(Base):
    def test_plan_files(self):
        d = fresh("plan_units")
        p = d / "units.tsv"
        # the committed units must be listed (the plan stops otherwise), plus a unit of only a key list
        real = committed_list(d).read_text(encoding="utf-8")
        p.write_text(real.rstrip("\n") + "\nkl\t\t\tkey list only\n", encoding="utf-8", newline="\n")
        bits, bgm = "data_fd2_battle_spell_bit_mask_lookup_table", "consts_bgm_track"
        # the plan reads the records with some claims taken out (Base.free): HEAD may have no record
        # left to claim
        free = self.free()
        frecs, claims = free["recs"], free["claims"]
        # an orchestrator's key list: a key no committed record claims
        key = next(k for k, r in sorted(frecs.items()) if r["class"] == "named_const" and k not in claims)
        (d / PL.KEYS_DIR).mkdir()
        (d / PL.KEYS_DIR / "kl.tsv").write_text(f"key\tfrom\tnote\n{key}\tdata/x.md\ttest\n", encoding="utf-8")
        out = d / "plan"
        with records_from(free["rec"]):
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
        # every candidate carries its immediate's value and use; the groups are those of (use, value)
        for r in recs:
            imm = self.f.fx.imm.get(r["key"], {})
            self.assertEqual((r["value"], r["subject"]), (imm.get("value", ""), imm.get("subject", "")))
        groups = R.universe.read_tsv(out / "units" / bgm / "groups.tsv")
        self.assertEqual(sum(int(g["count"]) for g in groups),
                         sum(1 for r in recs if r["required"] == "yes" and r["subject"] and r["value"]))
        for g in groups:
            ks = g["keys"].split(",")
            self.assertEqual(len(ks), int(g["count"]))
            for k in ks:
                self.assertEqual((self.f.fx.imm[k]["subject"], int(self.f.fx.imm[k]["value"], 16)),
                                 (g["position"], int(g["value"], 16)))
            # the targets are the stage-1 writings: of a transcribed record, the one its note keeps
            ways = collections.Counter(" ".join(stage1(frecs[k]).split()) for k in ks)
            # (writings of the same count in no fixed order)
            self.assertEqual(sorted(g["targets"].split(" ;; ")), sorted(f"{n}x {w}" for w, n in ways.items()))
            self.assertEqual([int(x.split("x ", 1)[0]) for x in g["targets"].split(" ;; ")], sorted(ways.values(), reverse=True))
        self.assertEqual([(r["unit"], r["committed"]) for r in R.universe.read_tsv(out / PL.UNITS_FILE)],
                         [(u["unit"], "yes" if u["unit"] in res["done"] else "no") for u in PL.read_units(p)])
        sg = R.universe.read_tsv(out / "followup_suggestions.tsv")
        self.assertEqual([int(r["n"]) for r in sg], res["unassigned_followups"])
        self.assertEqual([(r["why"], r["key"]) for r in R.universe.read_tsv(out / "units" / "kl" / "records.tsv")],
                         [("keys:data/x.md", key)])
        # the data evidence the judges are told to read
        self.assertTrue((out / "facts" / "data_evidence" / "access.tsv").is_file())
        self.assertTrue((out / "facts" / "data_evidence" / "items.tsv").is_file())
        # what no unit covers: the key-listed key is covered; uncovered records are unclaimed vocabulary
        unc = R.universe.read_tsv(out / "uncovered_records.tsv")
        self.assertEqual(len(unc), res["uncovered"]["records"])
        # ... by a unit that has not released it: released keys that no other unit lists here (this
        # list has no key lists of them) are uncovered
        rel = PL.released_pairs(free["rec"])
        self.assertEqual(rel, PL.released_pairs(self.head))
        listed = {r["key"] for u in PL.read_units(p) for r in R.universe.read_tsv(out / "units" / u["unit"] / "records.tsv")
                  if (u["unit"], r["key"]) not in rel}
        self.assertTrue({k for _, k in rel} & {r["key"] for r in unc})
        want = {k for k, r in frecs.items() if r["class"] in dr.VOCAB_CLASSES and k not in claims} - listed
        self.assertEqual({r["key"] for r in unc}, want)
        ug = R.universe.read_tsv(out / "uncovered_ghidra.tsv")
        self.assertEqual(len(ug), res["uncovered"]["ghidra"])
        self.assertNotIn(bits, {r["label"] for r in ug})
        uu = R.universe.read_tsv(out / "uncovered_uint32.tsv")
        typed = set(free["res"].gtypes) | set(free["res"].gmapped)        # typed, or written another way in src/
        self.assertEqual(len(uu), sum(1 for _, a in dr.uint32_base() if a not in typed))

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
        # the records with some claims taken out (Base.free): HEAD may have no record left to claim,
        # and the unit's candidates are keys no committed record claims
        free = cls.free()
        shutil.copytree(free["rec"], cls.repo / "rebuild_info" / "records")
        # labels without a place: the committed records may leave none, so the test repository's copy
        # of one committed record drops some of its '對應' rows; the labels whose place was only that
        # row (not also a name in src/) have no place there
        rows = collections.defaultdict(list)
        for x in free["res"].dests:
            if x["kind"] == "label" and x["destination"] == "對應" and x["record"]:
                rows[x["record"].rsplit(" line ", 1)[0]].append(x)
        rec_file, picked = max(rows.items(), key=lambda kv: len(kv[1]))
        picked = picked[:12]
        p = cls.repo / "rebuild_info" / "records" / rec_file
        lines = p.read_text(encoding="utf-8").split("\n")
        drop = {int(x["record"].rsplit(" line ", 1)[1]) for x in picked}
        p.write_text("\n".join(l for n, l in enumerate(lines, 1) if n not in drop), encoding="utf-8", newline="\n")
        cls.res_t = dr.data_rollcall(cls.f, cls.repo / "rebuild_info" / "records", reviewed=False)
        unplaced = [x for x in cls.res_t.dests if x["kind"] == "label" and x["destination"] == "none"]
        assert len(unplaced) >= 2, f"fewer than two labels lost their place in the test copy of {rec_file}"
        for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                  ["add", "-A"], ["commit", "-q", "-m", "base"]):
            subprocess.run(["git", "-C", str(cls.repo), *c], check=True, capture_output=True)
        # a plan with one unit: two required named_const candidates, one label row
        cls.plan_dir = d / "plan"
        u = cls.plan_dir / "units" / "t_unit"
        u.mkdir(parents=True)
        seen, nc = set(), []
        for k in sorted(k for k, r in cls.recs.items() if r["class"] == "named_const"):
            imm = cls.f.fx.imm.get(k, {})
            g = (imm.get("subject"), imm.get("value"))
            # two groups of one member each, among the keys no committed record claims
            if g[0] and g not in seen and len(nc) < 2 and k not in free["claims"]:
                seen.add(g)
                nc.append(k)
        assert len(nc) == 2, "fewer than two unclaimed named_const keys of different uses in the test copy"
        cls.keys = nc
        R.write_tsv([{"key": k, "func": cls.recs[k]["_func"], "class": "named_const", "required": "yes",
                      "target": "", "note": "", "basis": "", "why": "", "also": "",
                      "value": cls.f.fx.imm[k]["value"], "subject": cls.f.fx.imm[k]["subject"]} for k in nc],
                    PL.REC_COLS, u / "records.tsv")
        lab = unplaced[0]
        cls.lab = lab
        R.write_tsv([{"kind": "label", "addr": lab["addr"], "label": lab["label"], "place": lab["place"], "detail": ""}],
                    PL.GH_COLS, u / "ghidra.tsv")
        # what had no place at planning: everything open on the test repository's state
        R.write_tsv(cls.open_items(), PL.OPEN_COLS, cls.plan_dir / PL.OPEN_ITEMS)
        R.write_tsv([{"n": "1", "unit": "t_unit", "committed": "no"}, {"n": "2", "unit": "other_unit", "committed": "no"}],
                    PL.UNITS_COLS, cls.plan_dir / PL.UNITS_FILE)
        cls.work = d / "work"

    @classmethod
    def open_items(cls) -> list[dict]:
        return [x for x in PL.ghidra_items(cls.res_t) if x["_open"]]

    def record(self, review: bool = True, claims: list[tuple[str, str, str]] | None = None, label: bool = True,
               tables: str = "", disp: str = "對應") -> None:
        basis = f"{self.f.fx.order[0]:08x}"
        text = "# t_unit\n判斷者：agent-design\n" + ("審核者：agent-review\n審核結果：通過\n" if review else "")
        text += "\n## Ghidra 標籤\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
        if label:
            text += f"| {self.lab['addr']} | {self.lab['label']} | {disp} | test | {basis} |\n"
        text += "\n## 紀錄對應\n\n| key | src/ 寫法 | 說明 |\n| --- | --- | --- |\n"
        rows = claims if claims is not None else [(self.keys[0], "0x1", ""), (self.keys[1], "-", "→ other_unit：owned by x")]
        text += "".join(f"| {k} | {s} | {n} |\n" for k, s, n in rows)
        self.path.write_text(text + tables, encoding="utf-8", newline="\n")

    @property
    def path(self) -> Path:
        return self.repo / "rebuild_info" / "records" / "data" / "t_unit.md"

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
        self.record(claims=[(self.keys[0], "NO_SUCH_NAME_XYZ", ""), (self.keys[1], "-", "→ other_unit")])
        self.assertEqual(self.check("design")[0], 0)
        rc, out = self.check("final")
        self.assertIn("NO_SUCH_NAME_XYZ", out)
        # a disposition Ghidra has not carried out yet (the apply deletes the label) fails only at the
        # final stage; every message unit.py leaves out at the design stage is one data_rollcall.py writes
        self.record(disp="刪除")
        self.assertEqual(self.check("design")[0], 0, self.check("design")[1])
        rc, out = self.check("final")
        self.assertEqual(rc, 1)
        self.assertIn(f"{self.lab['label']} at {self.lab['addr']} is to be deleted but is still in Ghidra", out)
        rollcall_src = (REPO / "tools" / "data_rollcall" / "data_rollcall.py").read_text(encoding="utf-8")
        for m in U.PENDING_APPLY:
            self.assertIn(m, rollcall_src)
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

    def test_1_release_destinations(self):
        for note, want in (("owned by x", "must begin with"), ("→ nowhere", "is not a unit of the list"),
                           ("→ t_unit", "released to its own unit")):
            with self.subTest(note):
                self.record(claims=[(self.keys[0], "0x1", ""), (self.keys[1], "-", note)])
                for stage in ("design", "final"):
                    rc, out = self.check(stage)
                    self.assertEqual(rc, 1)
                    self.assertIn(want, out)
        for note in ("→ other_unit", "→ new:brand_new_unit 理由", "→other_unit：x"):
            with self.subTest(note):
                self.record(claims=[(self.keys[0], "0x1", ""), (self.keys[1], "-", note)])
                self.assertEqual(self.check("final")[0], 0, self.check("final")[1])

    def test_1_decision_tables(self):
        """A record with decision tables: unit.py expand writes '## 紀錄對應', and the check compares."""
        basis = f"{self.f.fx.order[0]:08x}"
        cand = R.universe.read_tsv(self.plan_dir / "units" / "t_unit" / "records.tsv")
        subj = {r["key"]: (r["subject"], r["value"]) for r in cand}
        k0, k1 = self.keys

        def tables(dec: list[tuple], one: list[tuple]) -> str:
            return "\n" + DEC.render_tables(dec, one)
        good = tables([(subj[k0][0], subj[k0][1], "1", "0x1", basis, "")], [(k1, "-", "→ other_unit")])
        self.record(claims=[], tables=good)
        rc, out = self.check("design")
        self.assertIn("is not the expansion of the decision tables", out)       # not expanded yet
        self.assertEqual(quiet(U.cmd_expand, "t_unit", self.plan_dir, self.repo)[0], 0)
        self.assertEqual(DEC.claim_rows(self.path.read_text(encoding="utf-8"), "", []),
                         sorted([(k0, "0x1", ""), (k1, "-", "→ other_unit")], key=lambda r: DEC.order(r[0])))
        self.assertEqual(self.check("final")[0], 0, self.check("final")[1])
        # expanding again changes nothing
        before = self.path.read_bytes()
        quiet(U.cmd_expand, "t_unit", self.plan_dir, self.repo)
        self.assertEqual(self.path.read_bytes(), before)
        # the table edited by hand no longer is the expansion
        self.path.write_text(self.path.read_text(encoding="utf-8").replace(f"| {k0} | 0x1 |", f"| {k0} | 0x2 |"),
                             encoding="utf-8", newline="\n")
        self.assertIn("is not the expansion", self.check("design")[1])
        # a member no decision covers fails at both stages (and expand reports it)
        self.record(claims=[], tables=tables([(subj[k0][0], subj[k0][1], "1", "0x1", basis, "")], []))
        rc, out = quiet(U.cmd_expand, "t_unit", self.plan_dir, self.repo)
        self.assertEqual(rc, 1)
        self.assertIn(f"candidate {k1}", out)
        for stage in ("design", "final"):
            self.assertIn(f"candidate {k1}", self.check(stage)[1])
        # a group decided twice; a decision of no member; a key listed twice; a bad basis
        for name, dec, one, want in (
                ("twice", [(subj[k0][0], subj[k0][1], "1", "0x1", basis, ""), (subj[k0][0], subj[k0][1], "1", "0x2", basis, "")],
                 [(k1, "0x3", "")], "already decided"),
                ("no member", [(subj[k0][0], subj[k0][1], "1", "0x1", basis, ""), ("param:no_such_function#0", "0x1", "1", "0x1", basis, "")],
                 [(k1, "0x3", "")], "no required candidate"),
                ("all single", [(subj[k0][0], subj[k0][1], "1", "0x1", basis, "")], [(k0, "0x1", ""), (k1, "0x3", "")],
                 "decides nothing"),
                ("key twice", [(subj[k0][0], subj[k0][1], "1", "0x1", basis, "")], [(k1, "0x3", ""), (k1, "0x4", "")],
                 "listed twice"),
                ("count", [(subj[k0][0], subj[k0][1], "2", "0x1", basis, "")], [(k1, "0x3", "")],
                 "has 1 members, the decision was written for '2'"),
                ("basis", [(subj[k0][0], subj[k0][1], "1", "0x1", "zz", "")], [(k1, "0x3", "")], "basis token")):
            with self.subTest(name):
                self.record(claims=[], tables=tables(dec, one))
                quiet(U.cmd_expand, "t_unit", self.plan_dir, self.repo)
                rc, out = self.check("design")
                self.assertEqual(rc, 1)
                self.assertIn(want, out)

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
        self.record(claims=[(self.keys[0], "0x01", ""), (self.keys[1], "-", "→ other_unit：owned by x")])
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

    def test_3_also(self):
        """A committed record that the unit's apply list edits (--also): checked with the unit and
        committed with it; without --also neither."""
        data = self.repo / "rebuild_info" / "records" / "data"
        tracked = set(subprocess.run(["git", "-C", str(self.repo), "ls-files", "rebuild_info/records/data/"],
                                     capture_output=True, text=True, encoding="utf-8").stdout.split())
        # a committed record with a claim row written as a plain identifier, found at run time
        other, old = None, ""
        for c in dr.read_claims(self.repo / "rebuild_info" / "records", []):
            p = data / c.file.split("/", 1)[1]
            if (f"rebuild_info/records/{c.file}" in tracked and re.fullmatch(r"[A-Z][A-Z0-9_]+", c.src)
                    and p.read_text(encoding="utf-8").count(f"| {c.key} | {c.src} |") == 1
                    and not DEC.has_tables(p.read_text(encoding="utf-8"))):
                other, old = c, f"| {c.key} | {c.src} |"
                break
        self.assertIsNotNone(other, "no committed record with a plain identifier claim")
        name = other.file.split("/", 1)[1][:-3]
        path = data / f"{name}.md"
        text = path.read_text(encoding="utf-8")
        try:
            path.write_text(text.replace(old, f"| {other.key} | NO_SUCH_NAME_ALSO_XYZ |"), encoding="utf-8",
                            newline="\n")
            self.record()
            # without --also the edited record takes no part
            self.assertEqual(self.check("final")[0], 0, self.check("final")[1])
            (rc, _), out = quiet(U.cmd_check, "t_unit", "final", self.plan_dir, self.work, self.repo, self.f, (name,))
            self.assertEqual(rc, 1)
            self.assertIn("NO_SUCH_NAME_ALSO_XYZ", out)
            self.assertIn(f"data/{name}.md", out)
            # both of the record's files take part, the exceptions file also when it does not exist
            # (an apply may add or delete it)
            self.assertEqual([p.relative_to(self.repo).as_posix() for p in U.also_files("t_unit", (name,), self.repo)],
                             [f"rebuild_info/records/data/{name}.md", f"rebuild_info/records/exceptions/data_{name}.md"])
            # the unit and the record it names that are refused
            for bad in ("t_unit", "no_such_record_xyz", "bad name"):
                with self.subTest(bad), self.assertRaises(SystemExit):
                    U.cmd_check("t_unit", "final", self.plan_dir, self.work, self.repo, self.f, (bad,))
            (data / "untracked_also.md").write_text("# untracked_also\n", encoding="utf-8")
            try:
                with self.assertRaises(SystemExit):
                    U.cmd_check("t_unit", "final", self.plan_dir, self.work, self.repo, self.f, ("untracked_also",))
            finally:
                (data / "untracked_also.md").unlink()
            # a correct edit is committed with the unit
            # a sentence in the record's first section (a table runs to the next heading)
            first = text.index("\n## ", text.index("\n## ") + 1)
            path.write_text(text[:first] + "\n測試用的一句。\n" + text[first:], encoding="utf-8", newline="\n")
            before = U.committed(self.repo).get("t_unit")
            rc, out = quiet(U.cmd_commit, "t_unit", 1, 3, "also", self.plan_dir, self.work, self.repo, export=False,
                            f=self.f, redo=before or "", also=(name,))
            self.assertEqual(rc, 0, out)
            show = subprocess.run(["git", "-C", str(self.repo), "show", "--name-only", "--format=", "HEAD"],
                                  capture_output=True, text=True, encoding="utf-8").stdout.split()
            self.assertIn(f"rebuild_info/records/data/{name}.md", show)
            self.assertIn("rebuild_info/records/data/t_unit.md", show)
            self.assertEqual(subprocess.run(["git", "-C", str(self.repo), "status", "--porcelain", "--", str(path)],
                                            capture_output=True, text=True).stdout.strip(), "")
        finally:
            if path.read_text(encoding="utf-8") != text:
                path.write_text(text, encoding="utf-8", newline="\n")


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

    def test_cxx_static_line(self):
        """A static the C++ compiler named stands in the map as a declaration (the two lines are
        from a WPP386 build's map): it is listed by its identifier, in address order."""
        cxx = ("0002:00000022s char unsigned near * near g_ani_cursor\n"
               "0002:0000001es char unsigned const near cutscene_event_script_data[]\n")
        b, a = self.maps(self.MAP + cxx)
        self.assertEqual(a["anim/b.c"], ["cutscene_event_script_data", "p", "g_ani_cursor", "q"])
        self.assertEqual(A.moved(b, a), ({}, [], ["cutscene_event_script_data", "g_ani_cursor"]))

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
        # a line of src/ that takes the address of an array element, found independently (which
        # global that is changes as src/ is rewritten): the scan lists it
        hit = None
        for p in sorted((REPO / "src").rglob("*.c")):
            text = A.strip_comments(p.read_text(encoding="utf-8", errors="replace"))
            m = re.search(r"&(data_fd2_\w+)\[[^\]]+\]", text)
            if m:
                hit = m
                break
        self.assertIsNotNone(hit, "no src/ line takes the address of a data_fd2_ array element")
        rows = A.address_uses([hit.group(1)])
        self.assertTrue(any(hit.group(0) in r for r in rows), (hit.group(0), rows))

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
            "typedef uint8 thing_t;\n"
            "enum pos { POS_A = ADDR(0, PITCH, (1, 2), 5), POS_B = ADDR(0, PITCH, 3, 4) };\n", encoding="utf-8")
        enums, naming = C.header_names(d)
        self.assertEqual(len(enums["TEAM_PLAYER"]), 2)
        # the arguments of a function-like macro in a member's value are not members
        self.assertEqual([n for n, at in enums.items() if any(a.endswith("enum pos") for a in at)], ["POS_A", "POS_B"])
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


class Decisions(Base):
    """decisions.py on the committed per-key tables: derive() then expand() gives them back."""

    def test_round_trip_of_committed_records(self):
        d = fresh("decisions")
        quiet(PL.plan, committed_list(d), d / "plan")
        for unit in ("runtime_char", "consts_bgm_track"):
            with self.subTest(unit):
                text = subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:rebuild_info/records/data/{unit}.md"],
                                      capture_output=True, text=True, encoding="utf-8", check=True).stdout
                rows = DEC.claim_rows(text, unit, [])
                cand = R.universe.read_tsv(d / "plan" / "units" / unit / "records.tsv")
                self.assertTrue({k for k, _, _ in rows} >= {r["key"] for r in cand if r["required"] == "yes"})
                dec, one = DEC.derive(rows, cand, {k: self.recs[k]["basis"] for k, _, _ in rows})
                self.assertTrue(dec)
                self.assertLess(len(dec) + len(one), len(rows))
                again, errs = DEC.expand(DEC.render_tables(dec, one), cand, unit,
                                         lambda b: dr.basis_errors(b, self.f.fx, dr.de.blocks_of(self.f.df["blocks"])))
                self.assertEqual(errs, [])
                # row for row; the expansion is in address order (as runtime_char's table was written)
                in_order = sorted(rows, key=lambda r: DEC.order(r[0]))
                self.assertEqual(again, in_order)
                if unit == "runtime_char":
                    self.assertEqual(rows, in_order)
                # the record rewritten from its tables holds the same table
                self.assertEqual(DEC.claim_rows(DEC.rewrite(text, again), unit, []), in_order)

    def test_rewrite_keeps_the_other_sections(self):
        text = "# u\n判斷者：a\n\n## 設計\nx\n\n## 紀錄對應\n\n| key | src/ 寫法 | 說明 |\n| --- | --- | --- |\n| old | 1 | |\n\n## 後面\ny\n"
        out = DEC.rewrite(text, [("I:00010000:0", "A|B", "n")])
        self.assertIn("## 設計\nx\n", out)
        self.assertTrue(out.endswith("## 後面\ny\n"))
        self.assertNotIn("| old |", out)
        self.assertEqual(DEC.claim_rows(out, "", []), [("I:00010000:0", "A|B", "n")])      # '|' survives the table
        out = DEC.rewrite("# u\n判斷者：a\n", [("I:00010000:0", "1", "")])
        self.assertEqual(DEC.claim_rows(out, "", []), [("I:00010000:0", "1", "")])
        self.assertEqual(DEC.destination("→ new:abc 理由"), (True, "abc"))
        self.assertEqual(DEC.destination(" → abc：理由"), (False, "abc"))
        self.assertIsNone(DEC.destination("屬於 abc"))


class AssignReleases(Base):
    def test_destinations(self):
        Cl = dr.Claim
        claims = [Cl("data/a.md", 1, "K1", "-", "→ b"), Cl("data/a.md", 2, "K2", "-", "→ new:c 理由"),
                  Cl("data/a.md", 3, "K3", "-", "屬於 b"), Cl("data/a.md", 4, "K4", "-", "→ b"),
                  Cl("data/b.md", 1, "K4", "-", "→ d"), Cl("data/a.md", 5, "K5", "-", "→ b"),
                  Cl("data/d.md", 1, "K5", "-", "→ e"), Cl("data/a.md", 6, "K6", "-", "→ b"),
                  Cl("data/b.md", 2, "K6", "-", "→ a"), Cl("data/a.md", 7, "K7", "X", "")]
        f = AR.final_destinations(claims, {"a", "b", "d", "e"})
        st = {k: (v["status"], v["destination"], v["released_by"]) for k, v in f.items()}
        self.assertEqual(st["K1"], ("assign", "b", "a"))
        self.assertEqual(st["K2"], ("proposal", "c", "a"))
        typo = AR.final_destinations([Cl("data/a.md", 1, "K9", "-", "→ nosuchunit")], {"a", "b"})
        self.assertEqual(typo["K9"]["status"], "unknown unit")       # not a proposal: it lacks 'new:'
        self.assertEqual(st["K3"][0], "no destination")
        self.assertEqual(st["K4"], ("assign", "d", "b"))            # released on: the chain's end
        self.assertEqual(st["K5"][0], "two destinations")
        self.assertEqual(st["K6"][0], "circle")
        self.assertNotIn("K7", st)
        self.assertEqual(AR.final_destinations(claims[1:2], {"a", "c"})["K2"]["status"], "assign")   # c was added

    def test_write_key_lists(self):
        """In a repository of its own: the committed record's destinations become key lists."""
        d = fresh("assign")
        repo = d / "repo"
        (repo / "rebuild_info" / "records" / "data").mkdir(parents=True)
        (repo / "rebuild_info" / "records" / "exceptions").mkdir()
        ks = sorted(self.recs)[:5]
        rows = [(ks[0], "-", "→ b：x"), (ks[1], "-", "→ new:c"), (ks[2], "-", "no arrow"), (ks[3], "-", "→ b"),
                (ks[4], "-", "→ b")]
        (repo / "rebuild_info" / "records" / "data" / "a.md").write_text(
            "# a\n判斷者：x\n\n" + "\n".join(DEC.render(rows)) + "\n", encoding="utf-8", newline="\n")
        for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"], ["add", "-A"],
                  ["commit", "-q", "-m", "base"]):
            subprocess.run(["git", "-C", str(repo), *c], check=True, capture_output=True)
        units = d / "units.tsv"
        units.write_text(HEADER + "a\t\t\t\nb\t\t\t\nz\t\t\t\n", encoding="utf-8", newline="\n")
        (d / PL.KEYS_DIR).mkdir()
        # ks[3] is already listed for b; ks[4] sits in the list of z, which did not release it
        (d / PL.KEYS_DIR / "b.tsv").write_text(f"key\tfrom\tnote\n{ks[3]}\tdata/a.md\t\n", encoding="utf-8")
        (d / PL.KEYS_DIR / "z.tsv").write_text(f"key\tfrom\tnote\n{ks[4]}\tfollow-up\t\n", encoding="utf-8")
        before = (d / PL.KEYS_DIR / "b.tsv").read_bytes()
        r = AR.assign(units, TEST / "assign_out", False, repo)
        st = {x["key"]: x["status"] for x in r["rows"]}
        self.assertEqual(st[ks[0]], "to add")
        self.assertEqual(st[ks[1]], "proposal")
        self.assertEqual(st[ks[2]], "no destination")
        self.assertEqual(st[ks[3]], "listed")
        self.assertTrue(st[ks[4]].startswith("conflict"))
        self.assertEqual(r["proposals"], {"c": 1})
        self.assertEqual((d / PL.KEYS_DIR / "b.tsv").read_bytes(), before)          # nothing written without --write
        r = AR.assign(units, TEST / "assign_out", True, repo)
        self.assertEqual({x["key"]: x["status"] for x in r["rows"]}[ks[0]], "added")
        got = PL.read_key_lists(units, PL.read_units(units), self.recs)
        self.assertEqual(got["b"], {ks[3]: "data/a.md", ks[0]: "data/a.md"})
        self.assertEqual(got["z"], {ks[4]: "follow-up"})                           # the conflict is left alone
        # the second run finds it listed and writes nothing
        after = (d / PL.KEYS_DIR / "b.tsv").read_bytes()
        r = AR.assign(units, TEST / "assign_out", True, repo)
        self.assertEqual({x["key"]: x["status"] for x in r["rows"]}[ks[0]], "listed")
        self.assertEqual((d / PL.KEYS_DIR / "b.tsv").read_bytes(), after)


class DraftUnits(Base):
    def test_pieces(self):
        self.assertEqual(DU.cut_out(0, 100, [(10, 20), (90, 200), (300, 400)]), [(0, 10), (20, 90)])
        self.assertEqual(DU.cut_out(0, 10, [(0, 10)]), [])
        # a name the list has gets the first suffix neither the list nor another proposal has
        ps = [{"unit": "params_a_b"}, {"unit": "params_a_b_2"}, {"unit": "rest_a_b"}, {"unit": "x"}]
        DU.name_proposals(ps, {"params_a_b", "params_a_b_3", "x", "x_2"})
        self.assertEqual([p["unit"] for p in ps], ["params_a_b_4", "params_a_b_2", "rest_a_b", "x_3"])
        for bad in ([{"unit": "y"}, {"unit": "y"}], [{"unit": "1y"}]):
            with self.assertRaises(SystemExit):
                DU.name_proposals(bad, set())
        self.assertEqual(DU.atoms_at([(10, ["a"]), (30, ["b"]), (30, ["c"]), (99, ["out"])], 5, 50),
                         [(5, 10, []), (10, 30, ["a"]), (30, 50, ["b", "c"])])

        class W:                                           # 3 records and 1 item per atom
            def keys(self, lo, hi, names):
                return {(lo, i) for i in range(3)}

            def ghidra(self, lo, hi):
                return {lo}
        saved = PL.MAX_REQUIRED, PL.MAX_GHIDRA
        try:
            PL.MAX_REQUIRED, PL.MAX_GHIDRA = 7, 100
            self.assertEqual(DU.runs([(0, 1, ["a"]), (1, 2, ["b"]), (2, 3, ["c"]), (3, 4, [])], W()),
                             [(0, 2, ["a", "b"]), (2, 4, ["c"])])
            PL.MAX_REQUIRED, PL.MAX_GHIDRA = 100, 1
            self.assertEqual(len(DU.runs([(0, 1, []), (1, 2, []), (2, 3, [])], W())), 3)
        finally:
            PL.MAX_REQUIRED, PL.MAX_GHIDRA = saved

    def test_param_rule(self):
        # made-up facts: big_fn has more candidates than MAX_REQUIRED, mid_fn at least PARAM_OWN,
        # small_fn and lib_fn fewer; a param: seed a unit already has is not proposed again
        saved = PL.MAX_REQUIRED, DU.PARAM_OWN
        try:
            PL.MAX_REQUIRED, DU.PARAM_OWN = 6, 3
            imm, n = {}, 0

            def add(subject: str, count: int) -> None:
                nonlocal n
                for _ in range(count):
                    imm[f"k{n}"] = {"subject": subject}
                    n += 1
            add("param:big_fn#0", 4)
            add("param:big_fn#2", 4)
            add("param:mid_fn#1", 2)
            add("param:mid_fn#1|param:mid_fn#3", 1)
            add("param:small_fn#0", 2)
            add("param:lib_fn#1", 1)
            add("param:seeded_fn#0", 9)
            add("field:x", 5)

            class F:
                class fx:
                    pass
            F.fx.imm = imm
            existing = [{"unit": "u", "seeds": ["param:seeded_fn#0"]}]
            files = {"big_fn": "a/b.c", "mid_fn": "a/b.c", "small_fn": "a/b.c", "seeded_fn": "a/b.c"}
            got = {u["unit"]: u["seeds"] for u in DU.param_units(F, {}, set(imm), existing, files)}
            self.assertEqual(got, {"param_big_fn_0": ["param:big_fn#0"], "param_big_fn_2": ["param:big_fn#2"],
                                   "param_mid_fn": ["param:mid_fn#1", "param:mid_fn#3"],
                                   "params_a_b": ["param:small_fn#0"], "params_library": ["param:lib_fn#1"]})
        finally:
            PL.MAX_REQUIRED, DU.PARAM_OWN = saved

    def test_real_draft(self):
        # the draft reads the records with some claims taken out (Base.free): HEAD may have no record
        # left to claim, and the draft is about the records still to be claimed
        free = self.free()
        recs, claims = free["recs"], free["claims"]
        units = committed_list(fresh("draft_list"))
        with records_from(free["rec"]):
            d, _ = quiet(DU.draft, units, TEST / "draft")
        rows = R.universe.read_tsv(TEST / "draft" / "draft_units.tsv")
        self.assertEqual([r["unit"] for r in rows], [r["unit"] for r in d["rows"]])
        # with the draft appended nothing is left without a unit, but the keys a committed rest: unit
        # released: their file has its one rest: unit already, and this list has no key lists (the real
        # list gives them to the units their rows name, tools/data_design/assign_releases.py)
        existing = PL.read_units(units)
        rest_units = {u["unit"] for u in existing if any(s.startswith("rest:") for s in u["seeds"])}
        rest_released = {k for unit, k in PL.released_pairs(free["rec"]) if unit in rest_units}
        unc = {r["key"] for r in R.universe.read_tsv(TEST / "draft" / "plan" / "uncovered_records.tsv")}
        self.assertLessEqual(unc, rest_released)
        self.assertEqual(d["plan"]["uncovered"], {"records": len(unc), "ghidra": 0, "uint32": 0})
        drafted = PL.read_units(TEST / "draft" / "units_with_draft.tsv")[len(existing):]
        # a name the list already has is given a suffix (read_units would stop on a repeated name)
        self.assertFalse({u["unit"] for u in drafted} & {u["unit"] for u in existing})
        # the ranges of the default space are disjoint, and none overlaps a range a unit already has
        spans = sorted((lo, hi, u["unit"]) for u in existing + drafted for sp, lo, hi in PL.ranges_of(u) if sp == "")
        for (lo, hi, a), (lo2, hi2, b) in zip(spans, spans[1:]):
            self.assertLessEqual(hi, lo2, (a, b))
        # every address of every plain block is in exactly one range
        for b in self.f.df["blocks"]:
            if b["overlay"] == "no":
                lo, hi = PL.split_addr(b["start"])[1], PL.split_addr(b["end"])[1] + 1
                inside = [(max(a, lo), min(z, hi)) for a, z, _ in spans if a < hi and z > lo]
                self.assertEqual(sum(z - a for a, z in inside), hi - lo, b["name"])
        # so is every address of every overlay block, by the ranges of its own space (a committed
        # overlay unit is not proposed again)
        for b in self.f.df["blocks"]:
            if b["overlay"] != "no":
                sp, lo = PL.split_addr(b["start"])
                hi = PL.split_addr(b["end"])[1] + 1
                own = sorted((a, z) for u in existing + drafted for s, a, z in PL.ranges_of(u) if s == sp)
                for (a, z), (a2, z2) in zip(own, own[1:]):
                    self.assertLessEqual(z, a2, b["name"])
                inside = [(max(a, lo), min(z, hi)) for a, z in own if a < hi and z > lo]
                self.assertEqual(sum(z - a for a, z in inside), hi - lo, b["name"])
        # every struct of the headers has a unit, with or without candidates; no empty unit is one
        seeds = {s for u in existing + drafted for s in u["seeds"]}
        empty = R.universe.read_tsv(TEST / "draft" / "empty.tsv")
        self.assertFalse([r for r in empty if "struct:" in r["seeds"]])
        structs = [n for n, ts in PL.GA.parse_src().types.types.items() if ts[0].kind in ("struct", "union")]
        self.assertTrue(structs)
        for n in structs:
            self.assertIn(f"struct:{n}", seeds)
        counts = {u["unit"]: u["counts"] for u in d["plan"]["units_all"]}
        self.assertTrue(any(counts[n]["required"] == 0 for n in structs if n in counts))
        # the keys a committed record released are covered by another unit (or a rest: unit)
        rel = PL.released_pairs(free["rec"])
        self.assertTrue(rel)
        found = {u["unit"]: {r["key"] for r in R.universe.read_tsv(TEST / "draft" / "plan" / "units" / u["unit"] / "records.tsv")}
                 for u in existing + drafted}
        files = PL.function_files()
        for unit, k in rel:
            if k not in claims and recs[k]["_func"] in files and k not in unc:
                self.assertTrue(any(k in ks for n, ks in found.items() if (n, k) not in rel), k)
        # the param rule, from imm.tsv: a callee's candidates decide the shape of its unit
        todo = {k for k, r in recs.items() if r["class"] in dr.VOCAB_CLASSES and k not in claims}
        self.assertEqual(todo, {k for k, r in recs.items() if r["class"] in dr.VOCAB_CLASSES
                                and (k in free["keys"] or k not in self.res.claims)})
        per = collections.defaultdict(set)
        for r in R.universe.read_tsv(TEST / "facts" / "rollcall" / "evidence" / "imm.tsv"):
            for part in r["subject"].split("|"):
                m = re.match(r"^param:(\w+)#\d+$", part)
                if m and r["key"] in todo and part not in {s for u in existing for s in u["seeds"]}:
                    per[m.group(1)].add(r["key"])
        names = {u["unit"]: u for u in drafted}
        self.assertTrue(per)                    # all three shapes are tested on made-up facts in test_param_rule
        for callee, ks in per.items():
            own = f"param_{callee}" in names
            split = any(n.startswith(f"param_{callee}_") and n[len(callee) + 7:].isdigit() for n in names)
            self.assertEqual(own, DU.PARAM_OWN <= len(ks) <= PL.MAX_REQUIRED, callee)
            self.assertEqual(split, len(ks) > PL.MAX_REQUIRED, callee)
            holders = [n for n, u in names.items() if any(s.startswith(f"param:{callee}#") for s in u["seeds"])]
            self.assertTrue(holders, callee)
            if len(ks) < DU.PARAM_OWN:
                self.assertTrue(all(n.startswith("params_") for n in holders), (callee, holders))
        # the values for the base-vocabulary judge: the thresholds, counted from imm.tsv
        vals = R.universe.read_tsv(TEST / "draft" / "value_candidates.tsv")
        self.assertTrue(vals)
        for v in vals:
            ks = [k for k in todo if k in self.f.fx.imm and recs[k]["class"] == "named_const"
                  and int(self.f.fx.imm[k]["value"], 16) == int(v["value"], 16)]
            self.assertEqual(len(ks), int(v["count"]))
            self.assertGreaterEqual(len(ks), DU.VALUE_COUNT)
            self.assertGreaterEqual(len({self.f.fx.imm[k]["subject"] for k in ks}), DU.VALUE_POSITIONS)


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
        # only: [] takes no unfinished unit: the run revises the redo units alone
        o = run_wf("design.wf.js", data, {"plan": "x", "only": [], "dry": {}, "redo": {"u1": ["fix it"]}})["r"]
        self.assertEqual([(r["unit"], r["redo"]) for r in o["results"]], [("u1", True)])
        self.assertEqual(o["not_finished"], [])

    def test_carry(self):
        # an unfinished unit a former run gave up: its designer starts from that review's issues
        data = self.data(3, done=("u1",))
        o = run_wf("design.wf.js", data, {"plan": "x", "dry": {}, "carry": {"u2": ["swap the two rows"]}})["r"]
        self.assertEqual(o["carried"], ["u2"])
        self.assertEqual(sorted(r["unit"] for r in o["results"]), ["u2", "u3"])
        self.assertFalse(next(r for r in o["results"] if r["unit"] == "u2")["redo"])
        # a reviewed record whose applier was blocked goes back to its designer, not straight to apply
        data2 = self.data(3, done=("u1",), stages={"u2": "reviewed"})
        o = run_wf("design.wf.js", data2, {"plan": "x", "dry": {}, "carry": {"u2": ["rewrite the read"]}})["r"]
        self.assertEqual(o["carried"], ["u2"])
        self.assertEqual(next(r for r in o["results"] if r["unit"] == "u2")["rounds"], 1)
        with self.assertRaises(AssertionError):                 # committed: that is a redo
            run_wf("design.wf.js", data, {"plan": "x", "dry": {}, "carry": {"u1": ["x"]}})
        with self.assertRaises(AssertionError):                 # not a unit of the plan
            run_wf("design.wf.js", data, {"plan": "x", "dry": {}, "carry": {"nope": ["x"]}})


    def test_base_vocabulary_first_and_only(self):
        data = self.data(6)
        for u in data["units"]:
            if u["unit"] in ("u3", "u5"):
                u["seeds"] = ["value:0x140"]
        o = run_wf("design.wf.js", data, {"plan": "x", "concurrency": 4, "dry": {}})
        r = o["r"]
        self.assertEqual(r["committed"], 6)
        # the two base units are committed first, in unit order, before any other unit is
        self.assertEqual([x["unit"] for x in r["results"][:2]], ["u3", "u5"])
        # ... and nothing else was even designed before the last of them was applied
        ms = r["measures"]
        last_base = max(i for i, m in enumerate(ms) if m["unit"] in ("u3", "u5"))
        self.assertTrue(all(m["unit"] in ("u3", "u5") for m in ms[:last_base + 1]), ms)
        self.assertEqual({m["role"] for m in ms}, {"design", "review", "apply"})
        # limit takes the base units first, whatever their place in the list
        r = run_wf("design.wf.js", data, {"plan": "x", "limit": 2, "dry": {}})["r"]
        self.assertEqual(sorted(x["unit"] for x in r["results"]), ["u3", "u5"])
        # a base unit that is not committed holds the other units of the batch back
        r = run_wf("design.wf.js", data, {"plan": "x", "dry": {"blocked": ["u3"]}})["r"]
        self.assertEqual([x["unit"] for x in r["results"]], ["u5"])
        self.assertEqual([x["unit"] for x in r["failed"]], ["u3"])
        self.assertEqual(sorted(r["not_finished"]), ["u1", "u2", "u4", "u6"])
        # only: exactly the named units
        r = run_wf("design.wf.js", self.data(6), {"plan": "x", "only": ["u4", "u2"], "dry": {}})["r"]
        self.assertEqual(sorted(x["unit"] for x in r["results"]), ["u2", "u4"])
        with self.assertRaises(AssertionError):
            run_wf("design.wf.js", self.data(3, done=("u1",)), {"plan": "x", "only": ["u1"], "dry": {}})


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
