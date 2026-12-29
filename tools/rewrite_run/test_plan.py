"""Tests of tools/rewrite_run/plan.py against the running Ghidra (FD2.LE) and the real records.

    python tools/rewrite_run/test_plan.py

The classes RegisterState, Families and Renamed need no Ghidra (python tools/rewrite_run/test_plan.py
RegisterState Families Renamed): the format checks of the register-state record and of the families of
the ticket 63 units on made-up rows, the family section of a package, and the follow-ups and reminders
that name a function by a name it had before a logged rename.

One real plan into workspace/rewrite_run/test/plan/ (about 16 minutes: the roll-call and the
worklist; without --names, so tools/proper_noun_occurrences/ does not run), then:
- the units and their members are the stage-1 units as committed (for every unit, the functions
  whose classify/ or functions/ files its first Classify-Unit commit added), except that the units
  holding one group of rebuild_info/records/register_state/functions.tsv (read here with csv) are
  one unit; the record has one row for every member of every ticket 63 unit and no other; a merged
  unit's deps and level follow from the other units; its package lists its members' rows;
- every unit's ticket from an independent reading of rebuild_info/records/functions/ (line by line,
  not the plan's regular expression); the three tickets' units are disjoint and cover every unit;
- every follow-up of ticket 36 and every reminder is in the package of the unit the closed facts
  name (and only such packages); unassigned.tsv is empty; a reminder of a function that is no
  member, and a follow-up naming no member of a unit not in the plan, are listed as unassigned;
- units.wf.js is one meta line and one return line whose units are the plan's.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan as P  # noqa: E402
import rewrite_common as C  # noqa: E402

REPO = P.REPO
TEST = P.WORKSPACE / "rewrite_run" / "test" / "plan"


def stage1_history() -> dict[str, set[str]]:
    """unit -> members, from the first commit of each Classify-Unit trailer: tools/classify_run/
    unit.py commits exactly the members' two record files (added, or modified where a record already
    existed, such as the format example)."""
    log = subprocess.run(["git", "-C", str(REPO), "log", "--reverse",
                          "--format=@@%H%x09%(trailers:key=Classify-Unit,valueonly,separator=)%x09%s", "--name-status"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    units: dict[str, set[str]] = {}
    count: dict[str, int] = {}
    cur = None
    for ln in log.split("\n"):
        m = re.match(r"^@@([0-9a-f]{40})\t([^\t]*)\t(.*)$", ln)
        if m:
            u = m.group(2).strip()
            cur = u if u and u not in units else None
            if cur:
                units[cur] = set()
                k = re.search(r"——\S+（(\d+) 個函式", m.group(3))
                count[cur] = int(k.group(1))
            continue
        m = re.match(r"^[AM]\trebuild_info/records/(classify|functions)/([^/]+)\.(tsv|md)$", ln)
        if cur and m:
            units[cur].add(m.group(2))
    for u, ms in units.items():
        if not ms:
            # a commit without files marks a unit whose records an earlier ticket committed; the
            # message counts its functions: one function is the unit itself
            assert count[u] == 1, (u, count[u])
            ms.add(u)
        assert len(ms) == count[u], (u, sorted(ms), count[u])
    return units


def kinds_by_lines(func: str) -> dict[str, bool]:
    sec, out = None, {}
    for ln in (REPO / "rebuild_info/records/functions" / f"{func}.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            sec = ln[3:].strip()
        elif sec in ("手寫組語函式", "時序敏感", "計算類函式") and sec not in out and ln.startswith("- "):
            out[sec] = ln[2:].startswith("是")
    return {"asm": out["手寫組語函式"], "timing": out["時序敏感"], "compute": out["計算類函式"]}


def register_rows() -> list[dict]:
    with (REPO / "rebuild_info/records/register_state/functions.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def register_rows_by_group() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for r in register_rows():
        if r["group"] != "-":
            out.setdefault(r["group"], []).append(r["func"])
    return out


def today(name: str) -> str:
    """The name now of a function some record calls by the name of its time."""
    for old, new in C.read_renames(REPO):
        if name == old:
            name = new
    return name


class Renamed(unittest.TestCase):
    """Rows written before a rename go to the unit of the function under its name of today (no Ghidra)."""
    UNITS = [{"unit": "fd2_a", "members": ["fd2_c", "fd2_d"]}, {"unit": "fd2_e", "members": ["fd2_e"]}]
    LOG = [("fd2_a", "fd2_b"), ("fd2_b", "fd2_c"), ("fd2_gone", "library_function")]

    def test_followups(self):
        rows = [{"n": "1", "unit": "fd2_none", "text": "fd2_a and fd2_b differ from fd2_e"},
                {"n": "2", "unit": "fd2_a", "text": "fd2_d"}, {"n": "3", "unit": "fd2_none", "text": "fd2_gone"}]
        got = P.assign_followups(rows, self.UNITS, self.LOG)
        self.assertEqual({u: [(r["n"], fs) for r, fs in v] for u, v in got.items()},
                         {"fd2_a": [("1", ["fd2_c"]), ("2", ["fd2_d"])], "fd2_e": [("1", ["fd2_e"])]})

    def test_reminders(self):
        rows = [{"n": str(i), "func": f} for i, f in enumerate(["fd2_a", "fd2_b", "fd2_c", "fd2_e", "fd2_gone"], 1)]
        got, left = P.assign_reminders(rows, self.UNITS, self.LOG)
        self.assertEqual({u: [r["n"] for r in v] for u, v in got.items()}, {"fd2_a": ["1", "2", "3"], "fd2_e": ["4"]})
        self.assertEqual([r["n"] for r in left], ["5"])


class RegisterState(unittest.TestCase):
    """The format checks of the register-state record, on made-up rows (no Ghidra)."""
    FUNCS = {"fd2_a", "fd2_b", "fd2_c"}
    INSTRS = {0x10: {}, 0x12: {}, 0x20: {}}

    @staticmethod
    def row(func, group="-", basis="00000010", judge="agent", note="n。"):
        return {"func": func, "group": group, "basis": basis, "judge": judge, "note": note}

    def groups(self, rows):
        return P.register_groups(rows, self.FUNCS, self.INSTRS)

    def stops(self, rows, text):
        with self.assertRaises(SystemExit) as c:
            self.groups(rows)
        self.assertIn(text, str(c.exception))

    def test_groups_in_row_order(self):
        rows = [self.row("fd2_b", "g"), self.row("fd2_c"), self.row("fd2_a", "g", "00000010-00000012, 00000020")]
        self.assertEqual(self.groups(rows), [["fd2_b", "fd2_a"]])
        self.assertEqual(self.groups([self.row("fd2_a")]), [])

    def test_bad_rows_stop(self):
        ok = [self.row("fd2_a", "g"), self.row("fd2_b", "g")]
        self.stops(ok + [self.row("fd2_x")], "fd2_x is not a game function")
        self.stops(ok + [self.row("fd2_a")], "fd2_a has two rows")
        self.stops([self.row("fd2_a", "g")], "group g has one function (fd2_a)")
        self.stops(ok + [self.row("fd2_c", "")], "neither - nor a label")
        self.stops(ok + [self.row("fd2_c", "G 1")], "neither - nor a label")
        self.stops(ok + [self.row("fd2_c", basis="00000011")], "fd2_c: basis 00000011 is not an instruction start")
        self.stops(ok + [self.row("fd2_c", basis="")], "fd2_c: empty basis")
        self.stops(ok + [self.row("fd2_c", basis="00000012-00000010")], "descending")
        self.stops(ok + [self.row("fd2_c", judge="script")], "fd2_c: judge 'script'")
        self.stops(ok + [self.row("fd2_c", judge=" ")], "fd2_c: judge")
        self.stops(ok + [self.row("fd2_c", note="")], "fd2_c: empty note")

    def test_cover(self):
        units = [{"unit": "fd2_a", "members": ["fd2_a", "fd2_b"], "ticket": 63},
                 {"unit": "fd2_c", "members": ["fd2_c"], "ticket": 63},
                 {"unit": "fd2_d", "members": ["fd2_d"], "ticket": 36}]
        rows = [self.row("fd2_a", "g"), self.row("fd2_b", "g"), self.row("fd2_c")]
        P.check_register_cover(rows, units)
        for bad, text in ((rows[:2], "fd2_c: a member of a ticket 63 unit without a row"),
                          (rows + [self.row("fd2_d")], "fd2_d: a row, but no member of a ticket 63 unit"),
                          ([self.row("fd2_a", "g"), self.row("fd2_b"), self.row("fd2_c", "g")],
                           "group g is split over units ['fd2_a', 'fd2_c']")):
            with self.assertRaises(SystemExit) as c:
                P.check_register_cover(bad, units)
            self.assertIn(text, str(c.exception))

    def test_merged_unit_without_assembly_versions_stops(self):
        units = [{"unit": "fd2_a", "members": ["fd2_a", "fd2_b", "fd2_c"], "ticket": 63},
                 {"unit": "fd2_d", "members": ["fd2_d"], "ticket": 36}]
        kinds = {"fd2_a": {"asm": True}, "fd2_b": {"asm": True}, "fd2_c": {"asm": False}, "fd2_d": {"asm": False}}
        P.check_merged_asm(units, kinds, [], set())
        P.check_merged_asm(units, kinds, ["fd2_a", "fd2_d"], {"fd2_a", "fd2_b"})
        with self.assertRaises(SystemExit) as c:
            P.check_merged_asm(units, kinds, ["fd2_a"], {"fd2_a"})
        self.assertIn("fd2_a is merged, but fd2_b has no assembly version", str(c.exception))
        # the real list: its asm rows, read another way
        want = {ln.split("\t")[0] for ln in P.ASM_LIST.read_text(encoding="utf-8").splitlines()
                if "\tasm\t" in ln}
        self.assertTrue(want)
        self.assertEqual(P.asm_versions(), want)

    def test_read(self):
        d = P.WORKSPACE / "rewrite_run" / "test" / "register_state"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "functions.tsv"
        p.write_text("func\tgroup\tbasis\tjudge\tnote\nfd2_a\t-\t00000010\tagent\tn。\n", encoding="utf-8", newline="\n")
        self.assertEqual(P.read_register_state(p), [self.row("fd2_a")])
        for text in ("func\tgroup\tbasis\tjudge\n", "", "func\tgroup\tbasis\tjudge\tnote\nfd2_a\t-\n"):
            p.write_text(text, encoding="utf-8", newline="\n")
            with self.assertRaises(SystemExit):
                P.read_register_state(p)

    def test_real_record_is_well_formed(self):
        rows = P.read_register_state()
        self.assertEqual(rows, register_rows())
        self.assertEqual({r["judge"] for r in rows}, {"agent"})


class Families(unittest.TestCase):
    """The checks of the families of the ticket 63 units, on made-up rows (no Ghidra)."""
    UNITS = [{"unit": "fd2_a", "members": ["fd2_a", "fd2_b"], "ticket": 63},
             {"unit": "fd2_c", "members": ["fd2_c"], "ticket": 63},
             {"unit": "fd2_d", "members": ["fd2_d"], "ticket": 36}]
    ROWS = [{"unit": "fd2_a", "family": "copy"}, {"unit": "fd2_c", "family": "table"}]

    def stops(self, rows, notes, text):
        with self.assertRaises(SystemExit) as c:
            P.check_families(rows, notes, self.UNITS)
        self.assertIn(text, str(c.exception))

    def test_checks(self):
        note = {"family": "copy", "text": "mind this"}
        self.assertEqual(P.check_families(self.ROWS, [note], self.UNITS), {"fd2_a": "copy", "fd2_c": "table"})
        self.stops(self.ROWS[:1], [], "fd2_c: a ticket 63 unit without a row")
        self.stops(self.ROWS + [{"unit": "fd2_d", "family": "copy"}], [], "fd2_d: a row, but no ticket 63 unit")
        self.stops(self.ROWS + [{"unit": "fd2_b", "family": "copy"}], [], "fd2_b: a row, but no ticket 63 unit")
        self.stops(self.ROWS + [{"unit": "fd2_a", "family": "copy"}], [], "fd2_a has two rows")
        self.stops([self.ROWS[0], {"unit": "fd2_c", "family": "Row Copy"}], [], "is no label")
        self.stops([self.ROWS[0], {"unit": "fd2_c", "family": ""}], [], "is no label")
        self.stops(self.ROWS, [{"family": "blit", "text": "x"}], "notes line 2: family 'blit' has no unit")
        self.stops(self.ROWS, [note, {"family": "copy", "text": " "}], "notes line 3: empty text")

    def test_read(self):
        d = P.WORKSPACE / "rewrite_run" / "test" / "families"
        d.mkdir(parents=True, exist_ok=True)
        f, n = d / "families.tsv", d / "notes.tsv"
        f.write_text("unit\tfamily\nfd2_a\tcopy\n", encoding="utf-8", newline="\n")
        n.write_text("family\ttext\ncopy\tmind this\n", encoding="utf-8", newline="\n")
        self.assertEqual(P.read_families(f, n), ([{"unit": "fd2_a", "family": "copy"}],
                                                 [{"family": "copy", "text": "mind this"}]))
        n.write_text("family\ttext\n", encoding="utf-8", newline="\n")
        self.assertEqual(P.read_families(f, n)[1], [])
        f.write_bytes(b"unit\tfamily\r\nfd2_a\tcopy\r\n")              # a checkout with CRLF line ends
        self.assertEqual(P.read_families(f, n)[0], [{"unit": "fd2_a", "family": "copy"}])
        for text in ("unit\tfam\n", "", "unit\tfamily\nfd2_a\n"):
            f.write_text(text, encoding="utf-8", newline="\n")
            with self.assertRaises(SystemExit):
                P.read_families(f, n)

    def test_package_section(self):
        u = {"n": 1, "unit": "fd2_a", "level": 0, "members": [], "deps": [], "ticket": 63, "compute": False}
        fam = {"fd2_a": "copy", "fd2_c": "table", "fd2_e": "copy", "fd2_f": "copy"}
        notes = [{"family": "copy", "text": "first"}, {"family": "table", "text": "other"},
                 {"family": "copy", "text": "second"}]
        t = P.build_package(u, 1, {}, [], [], P.Occurrences(), {}, family=(fam, notes, {"fd2_f"}))
        sec = t.split("## 手寫組語的族", 1)[1].split("\n## ", 1)[0]
        self.assertIn("屬於族 `copy`", sec)
        self.assertIn("同族的其他單位：`fd2_e`、`fd2_f`（已合併）\n", sec)
        self.assertIn("- first\n- second\n", sec)
        self.assertNotIn("other", sec)
        alone = P.build_package(dict(u, unit="fd2_c"), 1, {}, [], [], P.Occurrences(), {}, family=(fam, [], set()))
        sec = alone.split("## 手寫組語的族", 1)[1].split("\n## ", 1)[0]
        self.assertIn("同族的其他單位：無\n", sec)
        self.assertIn("這一族的注意事項：\n- 無。", sec)
        # a unit of another ticket has no row and no section
        self.assertNotIn("## 手寫組語的族", P.build_package(dict(u, unit="fd2_d"), 1, {}, [], [], P.Occurrences(), {},
                                                        family=(fam, notes, set())))

    def test_real_lists(self):
        rows, notes = P.read_families()
        self.assertTrue(rows)
        with P.FAMILIES.open(encoding="utf-8", newline="") as f:
            self.assertEqual(rows, list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)))
        self.assertLessEqual({n["family"] for n in notes}, {r["family"] for r in rows})


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = P.plan(TEST)

    def test_units_are_stage1_with_register_groups_merged(self):
        # the history has the names of its time; the plan has today's members under the units' first names
        log = C.read_renames(REPO)
        # a unit of the retired log is no unit any more: its function is library code
        retired = {u for u, _ in C.read_retired(REPO)}
        self.assertLessEqual(retired, set(stage1_history()))
        hist = {u: {today(m) for m in ms} for u, ms in stage1_history().items() if u not in retired}
        home = {m: u for u, ms in hist.items() for m in ms}
        # union the stage-1 units that hold functions of one group
        parent = {u: u for u in hist}

        def find(u):
            while parent[u] != u:
                u = parent[u]
            return u
        groups = register_rows_by_group()
        self.assertGreaterEqual(len(groups), 2)
        for fs in groups.values():
            self.assertGreaterEqual(len(fs), 2)
            for f in fs[1:]:
                parent[find(home[f])] = find(home[fs[0]])
        want: dict[str, set[str]] = {}
        for u, ms in hist.items():
            want.setdefault(find(u), set()).update(ms)
        merged_roots = {r for r in want if sum(1 for u in hist if find(u) == r) > 1}
        self.assertTrue(merged_roots)
        got = {u["unit"]: set(u["members"]) for u in self.d["units"]}
        self.assertEqual(sorted(map(sorted, got.values())), sorted(map(sorted, want.values())))
        for u, ms in got.items():
            self.assertIn(today(u), ms)
        self.assertTrue(log)
        for old, new in log:                       # a renamed function's unit is still called what it was
            if old in hist:
                self.assertIn(today(old), got[old])
                self.assertNotIn(new, got)
        # a unit no group touched keeps its stage-1 name
        untouched = {r: ms for r, ms in want.items() if r not in merged_roots}
        self.assertEqual({u: got.get(u) for u in untouched}, untouched)
        self.assertEqual([u["n"] for u in self.d["units"]], list(range(1, len(got) + 1)))

    def test_register_state_record(self):
        by = {u["unit"]: u for u in self.d["units"]}
        unit_of = {m: u["unit"] for u in self.d["units"] for m in u["members"]}
        rows = register_rows()
        # one row for every member of every ticket 63 unit, no other
        self.assertEqual(sorted(r["func"] for r in rows),
                         sorted(m for u in self.d["units"] if u["ticket"] == 63 for m in u["members"]))
        for g, fs in register_rows_by_group().items():
            self.assertEqual(len({unit_of[f] for f in fs}), 1, g)
            self.assertEqual(by[unit_of[fs[0]]]["ticket"], 63, g)
        # one group whole: the dialog pixel decoder and its three callers
        dialog = {"fd2_decode_dialog_pixel_byte", "fd2_blit_sprite_with_decoded_pixels",
                  "fd2_dialog_sprite_blit_normal", "fd2_dialog_sprite_blit_mirrored"}
        u = by[unit_of["fd2_decode_dialog_pixel_byte"]]
        self.assertEqual(set(u["members"]), dialog)
        self.assertNotIn("fd2_decode_dialog_pixel_byte", by)
        # every unit: no dependency on itself, deps are units, the level is one more than the deepest
        for u in self.d["units"]:
            self.assertNotIn(u["unit"], u["deps"])
            self.assertTrue(set(u["deps"]) <= set(by), u["unit"])
            self.assertEqual(u["level"], 1 + max((by[d]["level"] for d in u["deps"]), default=-1), u["unit"])
        # the packages: the rows of the members, in ticket 63 packages only
        head = "## 經暫存器共用的狀態"
        for u in self.d["units"]:
            t = (TEST / "packages" / f"{u['unit']}.md").read_text(encoding="utf-8")
            if u["ticket"] != 63:
                self.assertNotIn(head, t, u["unit"])
                continue
            sec = t.split(head, 1)[1].split("\n## ", 1)[0]
            for r in rows:
                line = f"- `{r['func']}`（" + ("不共用" if r["group"] == "-" else f"組 `{r['group']}`") + "）："
                self.assertEqual(line in sec, r["func"] in u["members"], (u["unit"], r["func"]))

    def test_families(self):
        # one row for every ticket 63 unit and no other; the package of each names its family
        rows, notes = P.read_families()
        t63 = {u["unit"] for u in self.d["units"] if u["ticket"] == 63}
        self.assertEqual(sorted(r["unit"] for r in rows), sorted(t63))
        fam = {r["unit"]: r["family"] for r in rows}
        for u in self.d["units"]:
            t = (TEST / "packages" / f"{u['unit']}.md").read_text(encoding="utf-8")
            if u["unit"] not in t63:
                self.assertNotIn("## 手寫組語的族", t, u["unit"])
                continue
            sec = t.split("## 手寫組語的族", 1)[1].split("\n## ", 1)[0]
            self.assertIn(f"屬於族 `{fam[u['unit']]}`", sec)
            for n in notes:
                self.assertEqual(f"- {n['text']}\n" in sec + "\n", n["family"] == fam[u["unit"]], (u["unit"], n["text"]))

    def test_tickets(self):
        seen = set()
        for u in self.d["units"]:
            ks = [kinds_by_lines(m) for m in u["members"]]
            want = 63 if any(k["asm"] for k in ks) else 64 if any(k["timing"] for k in ks) else 36
            self.assertEqual(u["ticket"], want, u["unit"])
            self.assertEqual(u["compute"], any(k["compute"] for k in ks), u["unit"])
            seen.add(u["unit"])
        by = {t: {u["unit"] for u in self.d["units"] if u["ticket"] == t} for t in (36, 63, 64)}
        self.assertEqual(by[36] | by[63] | by[64], seen)
        self.assertFalse(by[36] & by[63] or by[36] & by[64] or by[63] & by[64])
        funcs = [m for u in self.d["units"] for m in u["members"]]
        self.assertEqual(len(funcs), len(set(funcs)))
        # every function with a function-level judgement is a member of exactly one unit
        judged = {p.stem for p in (REPO / "rebuild_info/records/functions").glob("*.md") if p.name != "_index.md"}
        self.assertEqual(set(funcs), judged)

    def test_packages(self):
        pk = TEST / "packages"
        texts = {p.stem: p.read_text(encoding="utf-8") for p in pk.glob("*.md")}
        self.assertEqual(set(texts), {u["unit"] for u in self.d["units"]})
        unit_of = {m: u["unit"] for u in self.d["units"] for m in u["members"]}
        with P.FOLLOWUPS.open(encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if "36" in r["tickets"].split(",")]
        self.assertTrue(rows)
        self.assertEqual(sorted(int(r["n"]) for r in rows), sorted(int(r["n"]) for r in P.followups_36()))
        for r in rows:
            want = {unit_of[f] for f in map(today, re.findall(r"\bfd2_\w+", r["text"])) if f in unit_of}
            if r["unit"] in texts:
                want.add(r["unit"])
            self.assertTrue(want, r["n"])
            have = {u for u, t in texts.items() if re.search(rf"^- 第 {r['n']} 則（回報單位 ", t, re.M)}   # not a ledger problem
            self.assertEqual(have, want, r["n"])
        rems = P.reminders()
        for r in rems:
            have = {u for u, t in texts.items() if re.search(rf"^- 第 {r['n']} 列 ", t, re.M)}
            self.assertEqual(have, {unit_of[today(r["func"])]}, r["n"])
        self.assertEqual((TEST / "unassigned.tsv").read_text(encoding="utf-8"), "source\tn\twhy\n")
        # members without a src/ definition (an independent regex over src/) are named in their package
        defined = set()
        for p in (REPO / "src").rglob("*.c"):
            # a definition starts at column 0 with its type words (an /* enum X */ comment may sit
            # among them), the name, a parameter list and "{"
            defined |= set(re.findall(r"^(?:(?:[A-Za-z_]\w*|/\*[^*]*\*/)[ \t*]+)+(fd2_\w+|main)\s*\([^;{]*?\)\s*\{",
                                      p.read_text(encoding="utf-8", errors="replace"), re.M))
        for u in self.d["units"]:
            line = next((ln for ln in texts[u["unit"]].split("\n") if ln.startswith("src/ 沒有定義的成員")), "")
            named = set(re.findall(r"`(\w+)`", line))
            self.assertEqual(named, {m for m in u["members"] if m not in defined}, u["unit"])

    def test_unassigned_listed(self):
        rems = P.reminders() + [{"n": "999", "func": "fd2_not_a_member", "addr": "00010000", "section": "1", "text": "x"}]
        fups = [{"n": "998", "unit": "fd2_no_unit", "tickets": "36", "text": "no function named"}]
        orig_r, orig_f = P.reminders, P.followups_36
        P.reminders, P.followups_36 = (lambda: rems), (lambda: fups)
        try:
            stage1 = {"units": [{k: u[k] for k in ("n", "unit", "level", "members", "deps")} for u in self.d["units"]]}
            d = P.plan(TEST.parent / "plan_unassigned", occ=P.Occurrences(), stage1=stage1)
        finally:
            P.reminders, P.followups_36 = orig_r, orig_f
        self.assertEqual(sorted((s, n) for s, n, _ in d["unassigned"]), [("followup", "998"), ("reminder", "999")])

    def test_revisit_and_reports_go_into_the_package(self):
        u0, u1 = self.d["units"][0]["unit"], self.d["units"][1]["unit"]
        ledger = [{"n": "4", "status": "fixed", "found": u1, "fix": "0123456789abcdef", "revisit": u0, "text": "problem four"},
                  {"n": "9", "status": "open", "found": "-", "fix": "", "revisit": u0, "text": "problem nine"}]
        reports = [{"time": "2026-01-01T00:00:00", "unit": u1, "role": "rewrite", "scope": "process", "text": "seen by u1"}]
        orig = P.problems.pending, P.problems.read_ledger, P.problems.read_reports
        P.problems.pending = lambda repo: {u0: ["4", "9"]}
        P.problems.read_ledger = lambda repo: ledger
        P.problems.read_reports = lambda: reports
        try:
            stage1 = {"units": [{k: u[k] for k in ("n", "unit", "level", "members", "deps")} for u in self.d["units"]]}
            out = TEST.parent / "plan_revisit"
            d = P.plan(out, occ=P.Occurrences(), stage1=stage1)
        finally:
            P.problems.pending, P.problems.read_ledger, P.problems.read_reports = orig
        self.assertEqual(d["revisit"], {u0: ["4", "9"]})
        t0 = (out / "packages" / f"{u0}.md").read_text(encoding="utf-8")
        t1 = (out / "packages" / f"{u1}.md").read_text(encoding="utf-8")
        self.assertIn("## 要重看的問題", t0)
        self.assertIn("- 第 4 則（修正的 commit 0123456789）：problem four", t0)
        self.assertIn("- 第 9 則（修正的 commit 尚未修正）：problem nine", t0)
        self.assertNotIn("## 先前的回報", t0)
        self.assertNotIn("## 要重看的問題", t1)
        self.assertIn("- 2026-01-01T00:00:00 rewrite（process）：seen by u1", t1)
        # the real run: no package has either section unless the ledger or the reports name its unit
        named = set(P.problems.pending(REPO)) | {r["unit"] for r in P.problems.read_reports()}
        for p in (TEST / "packages").glob("*.md"):
            if p.stem not in named:
                t = p.read_text(encoding="utf-8")
                self.assertNotIn("## 要重看的問題", t)
                self.assertNotIn("## 先前的回報", t)

    def test_workflow_data(self):
        lines = (TEST / "units.wf.js").read_text(encoding="utf-8").split("\n")
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("export const meta = {"))
        self.assertEqual(lines[2], "")
        data = json.loads(lines[1][len("return "):])
        self.assertEqual(data["total"], len(self.d["units"]))
        self.assertEqual(data["units"], self.d["units"])
        self.assertEqual(data["packages"], "workspace/rewrite_run/test/plan/packages")
        names = {u["unit"] for u in self.d["units"]}
        done_m, done_a = P.C.done_units(REPO, P.C.MERGE_TRAILER), P.C.done_units(REPO, P.C.ALIGN_TRAILER)
        self.assertEqual(data["merged"], [u for u in done_m if u in names])
        self.assertEqual(data["aligned"], [u for u in done_a if u in names])
        # finished under its own name, a member of a group: not a unit of the plan
        self.assertIn("fd2_decode_dialog_pixel_byte", done_a)
        self.assertNotIn("fd2_decode_dialog_pixel_byte", data["aligned"])
        self.assertEqual(data["revisit"], P.problems.pending(REPO))
        self.assertGreaterEqual(len(data["aligned"]), 5)

    def test_out_inside_workspace(self):
        with self.assertRaises(SystemExit):
            P.plan(REPO / "ghidra_snapshot")


if __name__ == "__main__":
    unittest.main()
