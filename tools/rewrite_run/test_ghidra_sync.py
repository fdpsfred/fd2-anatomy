"""Tests of tools/rewrite_run/ghidra_sync.py and GhidraSync.java.

    python tools/rewrite_run/test_ghidra_sync.py [-k Ops|Live]

Ops: the operations built from src/ (a small src/ of its own and the real one); no Ghidra.
Live: against the running Ghidra (FD2.LE). Nothing is kept: the writes run in probe mode (the
AlignFacts.java facts of the changed program are collected inside the transaction, then everything
is rolled back) or in an apply that is made to fail at its last step; the test exports the snapshot
before and after and requires them to be identical.
"""
from __future__ import annotations

import filecmp
import json
import re
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import ghidra_sync as GS  # noqa: E402

ga = GS.ga
TEST = C.WORKSPACE / "rewrite_run" / "test" / "ghidra_sync"
REPO = C.REPO


FUNC = "fd2_check_char_is_flying"     # a function with a header and one parameter
LIVE_SRC = TEST / "live" / "src"      # Live: a copy of src/ that Ghidra is not aligned with


def changed_src() -> None:
    """Copy src/ to LIVE_SRC and change FUNC there: a header line, the parameter's name and its type.
    Once every function is aligned the script has nothing to write for the real src/."""
    shutil.copytree(REPO / "src", LIVE_SRC)
    old, new = f"{FUNC}(uint32 char_idx)", f"{FUNC}(int32 test_idx)"
    first = rf"( \* {FUNC} @ [^\r\n]*)(\r?\n)"         # the header's first line, which names the function
    for rel, header in (("include/battle.h", False), ("battle/battle.c", True)):
        p = LIVE_SRC / rel
        t = p.read_bytes().decode("utf-8")
        if t.count(old) != 1:
            raise AssertionError(f"{rel}: {t.count(old)} times {old!r}")
        t = t.replace(old, new)
        if header:
            t, n = re.subn(first, r"\1\2 * test line\2", t)
            if n != 1:
                raise AssertionError(f"{rel}: {n} header lines of {FUNC}")
        p.write_bytes(t.encode("utf-8"))


SMALL = r"""
typedef unsigned char uint8;
typedef unsigned int uint32;
typedef struct runtime_char_t { uint8 a; } runtime_char_t;
typedef int (*cb_t)(int);

/* fd2_ok -- header line one
 * second line */
int fd2_ok(uint32 a, runtime_char_t *p, uint8 kind /* enum team */)
{
    return 0;
}

int fd2_no_header(int x)
{
    return x;
}

/* fd2_fnptr -- takes a callback written as a function pointer */
void fd2_fnptr(int (*cb)(int))
{
}

/* fd2_named_cb -- takes a callback through a typedef (a function definition type) */
void fd2_named_cb(cb_t cb)
{
}

/* fd2_twice -- first */
#if 1
int fd2_twice(int a) { return a; }
#else
int fd2_twice(uint8 a) { return a; }
#endif
"""


class Ops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = TEST / "src"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / "small.c").write_text(SMALL, encoding="utf-8", newline="\n")
        cls.src = ga.parse_src(d)

    def test_refused_functions_are_left_and_the_others_written(self):
        ops = [{"op": "function", "name": "fd2_a"}, {"op": "function", "name": "fd2_b"}, {"op": "function", "name": "fd2_c"}]
        kept, left = GS.split_refused(ops, ["#1 function: DuplicateNameException: Parameter name conflicts with a "
                                            "symbol within function named 'x'", "#1 function: again"])
        self.assertEqual([o["name"] for o in kept], ["fd2_a", "fd2_c"])
        self.assertEqual(len(left), 1)
        self.assertTrue(left[0].startswith("fd2_b: Ghidra refuses the signature of src/ (DuplicateNameException"), left)
        self.assertEqual(GS.split_refused(ops, []), (ops, []))
        # a problem that names no function operation of the list keeps the trial refused
        for bad in ("#7 function: x", "#0 rename: x", "something else"):
            self.assertEqual(GS.split_refused(ops, ["#1 function: y", bad]), (ops, []), bad)
        kept, left = GS.split_refused(ops[:1], ["#0 function: y"])
        self.assertEqual((kept, len(left)), ([], 1))

    def test_clean_callers_are_noted_once_per_merge(self):
        # which callers had no difference is noted at the first apply after a merge of the unit and kept
        # until its finish; a note of an earlier merge (an interrupted finish, a re-sync) is not used
        rows = [{"kind": "local-auto", "name": "fd2_b", "detail": "x"}, {"kind": "plate", "name": "fd2_z"}]
        self.assertEqual(GS.clean_names(["fd2_a", "fd2_b", "fd2_c"], rows), ["fd2_a", "fd2_c"])
        self.assertEqual(GS.clean_names([], rows), [])
        d = TEST / "callers"
        shutil.rmtree(d, ignore_errors=True)
        asked = []
        real = GS.callers_of, GS.align_report
        try:
            GS.callers_of = lambda members: ["fd2_a", "fd2_b", "fd2_c"]
            GS.align_report = lambda names, out: (asked.append(list(names)) or (1, rows))
            self.assertIsNone(GS.read_clean_callers(d, "m1"))
            self.assertEqual(GS.note_clean_callers(["fd2_m"], d, "m1"), ["fd2_a", "fd2_c"])
            # by the second apply the unit's own writes may have changed the callers: the first note stands
            GS.align_report = lambda names, out: (asked.append(list(names)) or (1, rows + [{"kind": "x", "name": "fd2_a"}]))
            self.assertEqual(GS.note_clean_callers(["fd2_m"], d, "m1"), ["fd2_a", "fd2_c"])
            self.assertEqual(asked, [["fd2_a", "fd2_b", "fd2_c"]])
            self.assertEqual(GS.read_clean_callers(d, "m1"), ["fd2_a", "fd2_c"])
            # the unit is merged again: the old note is not this merge's, the callers are looked at anew
            self.assertIsNone(GS.read_clean_callers(d, "m2"))
            self.assertEqual(GS.note_clean_callers(["fd2_m"], d, "m2"), ["fd2_c"])
            self.assertEqual(len(asked), 2)
            # no caller: nothing to report on, an empty note
            shutil.rmtree(d)
            GS.callers_of = lambda members: []
            self.assertEqual(GS.note_clean_callers(["fd2_m"], d, "m1"), [])
            self.assertEqual(GS.read_clean_callers(d, "m1"), [])
        finally:
            GS.callers_of, GS.align_report = real
        # the real history: a merged unit has a merge commit, an unknown one has none
        self.assertRegex(GS.unit_merge("fd2_blit_rectangle"), r"^[0-9a-f]{40}$")
        self.assertEqual(GS.unit_merge("fd2_no_such_unit"), "")

    def test_descriptors(self):
        self.assertEqual(GS.enum_desc("u1{team}"), "enum:team:1")
        self.assertEqual(GS.enum_desc("ptr(s2{dir})"), "ptr(enum:dir:2)")
        for d in ("u4", "ptr(struct:x)", "ptr(ptr(u1))", "enum:team:1", "void", "char:1", "func:f"):
            self.assertTrue(GS.buildable(d), d)
        for d in ("arr(u1,4)", "fn(s4;s4)", "ptr(fn(s4;s4))", "unparsed:foo", "undef:4", "bool:1"):
            self.assertFalse(GS.buildable(d), d)

    def test_operations(self):
        ops, left = GS.operations(["fd2_ok", "fd2_no_header", "fd2_fnptr", "fd2_named_cb", "fd2_twice",
                                   "fd2_missing"], self.src)
        self.assertEqual([o["name"] for o in ops], ["fd2_ok", "fd2_named_cb"])
        self.assertEqual(ops[1]["params"], [{"name": "cb", "type": "ptr(func:cb_t)"}])
        o = ops[0]
        self.assertEqual(o["ret"], "s4")
        self.assertEqual(o["params"], [{"name": "a", "type": "u4"}, {"name": "p", "type": "ptr(struct:runtime_char_t)"},
                                       {"name": "kind", "type": "enum:team:1"}])
        self.assertEqual(o["plate"], "fd2_ok -- header line one\nsecond line")
        self.assertEqual(o["cc"], self.src.default_cc)
        self.assertFalse(o["varargs"])
        why = {x.split(":")[0]: x for x in left}
        self.assertIn("0 src/ headers", why["fd2_no_header"])
        self.assertIn("not expressed", why["fd2_fnptr"])
        self.assertIn("definitions differ", why["fd2_twice"])
        self.assertIn("no src/ definition", why["fd2_missing"])

    def test_drifted_members_of_aligned_units(self):
        # a merged unit may edit the header of a function whose unit is aligned already: apply writes it
        # too, and finish refuses while one is left; units not aligned yet are their own turn's
        units = [{"unit": "fd2_u1", "members": ["fd2_a", "fd2_old"]}, {"unit": "fd2_u2", "members": ["fd2_b"]},
                 {"unit": "fd2_u3", "members": ["fd2_c"]}]
        self.assertEqual(GS.aligned_members(units, ["fd2_u1", "fd2_u3"], [("fd2_old", "fd2_new")], ["fd2_c"]),
                         ["fd2_a", "fd2_new"])
        ops = [{"op": "function", "name": n} for n in ("fd2_a", "fd2_b", "fd2_c")]
        real = GS.operations, GS.run_ops
        ran = []

        def trial(o, mode, d, *_):
            ran.append((mode, [x["name"] for x in o]))
            if len(o) == 3:
                return {"changes": [], "problems": ["#1 function: Duplicate"], "committed": False}
            return {"changes": ["#1 function: fd2_c at 00010000: plate (3 -> 4 lines)",
                                "#1 function: fd2_c at 00010000: cc"], "problems": [], "committed": False}
        try:
            GS.operations = lambda members, src: (ops, [])
            GS.run_ops = trial
            # what Ghidra refuses is not carried; the one with changes is, once
            self.assertEqual([o["name"] for o in GS.drifted(["fd2_a", "fd2_b", "fd2_c"], None, TEST / "drift")], ["fd2_c"])
            self.assertEqual(ran, [("trial", ["fd2_a", "fd2_b", "fd2_c"]), ("trial", ["fd2_a", "fd2_c"])])
            GS.operations = lambda members, src: ([], [])
            self.assertEqual(GS.drifted([], None, TEST / "drift"), [])
            self.assertEqual(len(ran), 2)
        finally:
            GS.operations, GS.run_ops = real

    def test_reminders_of_the_members(self):
        # most reminders are about Ghidra, which only the aligner edits: apply names the members' ones
        p = TEST / "reminders.tsv"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("n\tfunc\taddr\tsection\ttext\n1\tfd2_old\t00010000\t7\tpurge\n2\tfd2_x\t00010004\t5\tref\n",
                     encoding="utf-8", newline="\n")
        self.assertEqual(GS.reminder_lines(["fd2_new", "fd2_y"], [("fd2_old", "fd2_new")], p),
                         ["REMINDER 1 fd2_new 00010000 purge"])
        self.assertEqual(GS.reminder_lines(["fd2_y"], [], p), [])
        # the real list reads: its first row, whatever it is
        first = GS.REMINDERS.read_text(encoding="utf-8").split("\n")[1].split("\t")
        self.assertIn(f"REMINDER {first[0]} {first[1]} {first[2]} {first[4]}", GS.reminder_lines([first[1]], []))

    def test_approved_requests_with_steps_for_the_alignment(self):
        # a reviewer may leave steps to the alignment after the merge (request 49: delete an exception that
        # ends with the Ghidra change); apply names the record, for the unit that made the request only
        d = TEST / "requests"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        body = "# {0}\n\n## 提出者\n\n單位 {1} 的改寫者。\n\n## 狀態\n\n通過。\n\n{2}\n"
        step = "由這個單位合併後的 Ghidra 對齊做的：\n\n6. x"
        for name, unit, text in (("1-a.md", "fd2_a", step), ("2-b.md", "fd2_a", "nothing"), ("3-c.md", "fd2_a_b", step)):
            (d / name).write_text(body.format(name, unit, text), encoding="utf-8", newline="\n")
        self.assertEqual([x.split()[:2] for x in GS.request_lines("fd2_a", d)], [["REQUEST", "1-a.md"]])
        self.assertEqual(GS.request_lines("fd2_c", d), [])
        # the real records read
        self.assertIn("49-char_sprite_shake_jitter_uint32.md",
                      " ".join(GS.request_lines("fd2_paint_char_sprite_at_world_pos")))

    def test_changed_exception_records_go_into_the_commit(self):
        r = TEST / "exc_repo"
        shutil.rmtree(r, ignore_errors=True)
        e = r / GS.EXCEPTIONS
        e.mkdir(parents=True)
        for n in ("gone.md", "kept.md"):
            (e / n).write_text("x\n", encoding="utf-8", newline="\n")
        GS.C.git(r, "init", "-q")
        GS.C.git(r, "add", "-A")
        GS.C.git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x")
        self.assertEqual(GS.changed_exceptions(r), [])
        (e / "gone.md").unlink()
        (r / "other.txt").write_text("x", encoding="utf-8")
        self.assertEqual(GS.changed_exceptions(r), [f"{GS.EXCEPTIONS}/gone.md"])

    def test_a_script_waits_for_the_analysis(self):
        real = GS.analyzing
        seen = []
        states = iter([False, True, True] + [False] * GS.IDLE_POLLS)
        try:
            GS.analyzing = lambda: (seen.append(1), next(states))[1]
            GS.wait_idle(step=0)
            # one idle poll before the analysis starts is not enough: idle polls in a row are
            self.assertEqual(len(seen), 3 + GS.IDLE_POLLS)
            GS.analyzing = lambda: True
            with self.assertRaises(RuntimeError):
                GS.wait_idle(limit=0, step=0)
        finally:
            GS.analyzing = real

    def test_real_src(self):
        src = ga.parse_src()
        ops, left = GS.operations([FUNC, "main"], src)
        self.assertEqual({o["name"] for o in ops} | {x.split(":")[0] for x in left}, {FUNC, "main"})
        hs = [s for s in src.defs[FUNC] if s.header is not None]
        self.assertEqual(next(o for o in ops if o["name"] == FUNC)["plate"], hs[0].header)

    def test_bad_members(self):
        for bad in ([], ["x"], ["fd2_a", "fd2_a"], ["fd2_a,b"]):
            with self.assertRaises(SystemExit):
                GS.check_members(bad)


class TypesAndGlobals(unittest.TestCase):
    """new_type_global_rows on a repository of its own (the real src/, three merges) against the real
    program's facts: the unit whose merge changed the element type of a table has that global's
    difference to settle, the unit before it and the unit after it have none. Reads Ghidra."""
    TABLE = "data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21"

    def test_rows_belong_to_the_merge_that_changed_src(self):
        r = TEST / "types_globals_repo"
        shutil.rmtree(r, ignore_errors=True)
        shutil.copytree(REPO / "src", r / "src")
        C.git(r, "init", "-q")
        C.git(r, "config", "core.autocrlf", "false")

        def merge(unit):
            C.git(r, "add", "-A")
            C.git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m",
                  f"merge {unit}\n\n{C.MERGE_TRAILER}: {unit}")

        merge("fd2_u_before")
        # whichever of the two element types src/ has now (Ghidra has the same one) is changed to the other
        both = [f"const {t} *const {self.TABLE}[21]" for t in ("uint8", "attack_anim_script")]
        header = (r / "src/include/table.h").read_bytes().decode("latin-1")
        old, new = both if both[0] in header else both[::-1]
        for rel in ("src/include/table.h", "src/table/btltab3.c"):
            t = (r / rel).read_bytes().decode("latin-1")
            self.assertEqual(t.count(old), 1, rel)
            (r / rel).write_bytes(t.replace(old, new).encode("latin-1"))
        merge("fd2_u_changes")
        merge("fd2_u_after")
        facts = TEST / "types_globals_facts"
        ga.collect(facts, [FUNC])
        d = TEST / "types_globals_work"
        self.assertEqual(GS.new_type_global_rows("fd2_u_before", facts, d, r), [])     # no merge before it
        rows = GS.new_type_global_rows("fd2_u_changes", facts, d, r)
        self.assertEqual([(x.scope, x.name, x.kind) for x in rows], [("global", self.TABLE, "global-type")])
        self.assertIn("attack_anim_script", rows[0].detail)
        self.assertEqual(GS.new_type_global_rows("fd2_u_after", facts, d, r), [])
        self.assertEqual(GS.new_type_global_rows("fd2_u_never_merged", facts, d, r), [])

    MAPPED = "data_fd2_animation_spell_overlay_blink_color_base_table"      # a label src/ has no global for

    def test_a_label_the_records_keep_for_a_local_array_is_no_difference(self):
        """A merge that turns a global into the initial value of a local array leaves the Ghidra label: no
        difference when a data object record maps this very label at its address (對應), one otherwise."""
        facts = TEST / "mapped_label_facts"
        ga.collect(facts, [FUNC])
        addr = next(x["addr"] for x in ga.load_type_facts(facts)[1] if x["name"] == self.MAPPED)
        head = "\n## Ghidra 標籤\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
        row = "| {} | {} | {} | `fd2_f` 的區域陣列 a 的初值 | 0001cd2c |\n"
        r = TEST / "mapped_label_repo"
        shutil.rmtree(r, ignore_errors=True)
        shutil.copytree(REPO / "src", r / "src")
        C.git(r, "init", "-q")
        C.git(r, "config", "core.autocrlf", "false")
        header = r / "src/include/anim.h"
        without = header.read_bytes()
        self.assertNotIn(self.MAPPED.encode(), without)
        at = without.rindex(b"#endif")
        header.write_bytes(without[:at] + f"extern const uint8 {self.MAPPED}[30];\n".encode() + without[at:])
        for unit in ("fd2_u_before", "fd2_u_removes"):
            C.git(r, "add", "-A")
            C.git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m",
                  f"merge {unit}\n\n{C.MERGE_TRAILER}: {unit}")
            header.write_bytes(without)
        record = r / "rebuild_info/records/data/object2_test.md"
        record.parent.mkdir(parents=True)
        d = TEST / "mapped_label_work"
        left = [(self.MAPPED, addr, "global-no-src")]
        other = f"{int(addr, 16) + 4:08x}"
        for text, want in (("", left),
                           (head + row.format(addr, self.MAPPED, "對應"), []),
                           (head + row.format(addr, self.MAPPED, "刪除"), left),
                           (head + row.format(other, self.MAPPED, "對應"), left),
                           (head + row.format(addr, "data_fd2_other", "對應"), left)):
            with self.subTest(text=text[-120:]):
                record.write_text("# object2_test\n" + text, encoding="utf-8")
                rows = GS.new_type_global_rows("fd2_u_removes", facts, d, r)
                self.assertEqual([(x.name, x.where, x.kind) for x in rows], want)


def snapshot(d: Path) -> Path:
    shutil.rmtree(d, ignore_errors=True)
    GS.export_snapshot(d)
    return d


def same_dirs(a: Path, b: Path) -> list[str]:
    names = sorted(p.name for p in a.iterdir())
    if names != sorted(p.name for p in b.iterdir()):
        return ["file lists differ"]
    return [n for n in names if not filecmp.cmp(a / n, b / n, shallow=False)]


class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST / "live", ignore_errors=True)
        (TEST / "live").mkdir(parents=True)
        changed_src()
        cls.before = snapshot(TEST / "live" / "snap_before")

    @classmethod
    def tearDownClass(cls):
        after = snapshot(TEST / "live" / "snap_after")
        diff = same_dirs(cls.before, after)
        if diff:
            raise AssertionError(f"the test left Ghidra changed: {diff}")

    def facts(self, d: Path, ops: list[dict] | None = None):
        """Partial ghidra_align of FUNC: on the live program, or in probe mode after ops."""
        if ops is None:
            ga.collect(d, [FUNC])
        else:
            r = GS.run_ops(ops, "probe", TEST / "live" / "run", d, [FUNC])
            self.assertEqual(r["problems"], [])
            self.assertFalse(r["committed"])
        return ga.analyze(d, LIVE_SRC, partial=True)

    def test_callers_from_ghidra(self):
        # fd2_wait_n_bios_ticks is called by game functions only; a member is never its own caller
        got = GS.callers_of(["fd2_wait_n_bios_ticks"])
        self.assertGreater(len(got), 5)
        self.assertTrue(all(GS.FUNC_NAME.match(n) for n in got))
        one = got[0]
        both = GS.callers_of(["fd2_wait_n_bios_ticks", one])
        self.assertNotIn(one, both)
        self.assertNotIn("fd2_wait_n_bios_ticks", both)
        # each one really has a CALL to it (the snapshot's call graph is another reading of the same program)
        text = (REPO / "ghidra_snapshot" / "functions.txt").read_text(encoding="utf-8")
        for n in got:
            self.assertIn(n, text)

    def test_probe_clears_the_script_kinds(self):
        before = self.facts(TEST / "live" / "facts_before")
        kinds = {x.kind for x in before.diffs if x.name == FUNC}
        self.assertTrue({"plate", "param-name", "param-type"} <= kinds, kinds)     # what changed_src changed
        ops, left = GS.operations([FUNC], ga.parse_src(LIVE_SRC))
        self.assertEqual(left, [])
        after = self.facts(TEST / "live" / "facts_after", ops)
        kinds_after = {x.kind for x in after.diffs if x.name == FUNC}
        self.assertEqual(kinds_after & set(GS.SCRIPT_KINDS), set(), [str(x) for x in after.diffs])
        # what is left is the rewriter's, and it was there before
        self.assertTrue(kinds_after <= kinds, (kinds_after, kinds))
        g = after.funcs[FUNC]
        s = ga.parse_src(LIVE_SRC).defs[FUNC][0]
        self.assertEqual([p["name"] for p in g.params], [p.name for p in s.params])
        # and the live program is as before the probe
        again = self.facts(TEST / "live" / "facts_again")
        self.assertEqual(sorted((x.kind, x.detail) for x in again.diffs), sorted((x.kind, x.detail) for x in before.diffs))

    def test_failing_last_step_rolls_back(self):
        ops, _ = GS.operations([FUNC], ga.parse_src(LIVE_SRC))
        trial = GS.run_ops(ops, "trial", TEST / "live" / "trial1")
        self.assertTrue(trial["changes"])
        self.assertFalse(trial["committed"])
        r = GS.run_ops(ops + [{"op": "fail", "source": "test", "when": "apply"}], "apply", TEST / "live" / "fail")
        self.assertFalse(r["committed"])
        self.assertEqual(len(r["problems"]), 1)
        self.assertIn("always fails", r["problems"][0])
        # the function's changes were made and are gone: a trial still has all of them to do
        again = GS.run_ops(ops, "trial", TEST / "live" / "trial2")
        self.assertEqual(again["changes"], trial["changes"])

    def test_refusals(self):
        r = GS.run_ops([{"op": "function", "source": "t", "name": "fd2_no_such_function", "cc": "__cdecl", "ret": "void",
                         "params": [], "varargs": False, "plate": "x"},
                        {"op": "function", "source": "t", "name": FUNC, "cc": "__cdecl", "ret": "struct:no_such_type",
                         "params": [], "varargs": False, "plate": "x"},
                        {"op": "rename", "source": "t", "old": "no_such_name_anywhere", "new": "x_y"},
                        {"op": "nope", "source": "t"}], "trial", TEST / "live" / "refuse")
        self.assertEqual(len(r["problems"]), 4, r["problems"])
        self.assertFalse(r["committed"])


if __name__ == "__main__":
    unittest.main()
