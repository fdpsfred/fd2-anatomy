"""Tests of tools/data_design/renames.py. No Ghidra: the tool reads git and src/ only.

    python tools/data_design/test_renames.py

Output goes to workspace/data_design/test_renames/, emptied first; only what the tests wrote is read
back. rebuild_info/records/ is only read (the real run is made without --write and the records are
compared byte by byte before and after).
"""
from __future__ import annotations

import contextlib
import io
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import renames as RN  # noqa: E402

R = RN.R
TEST = RN.WORKSPACE / "data_design" / "test_renames"
HEAD_COLS = "\t".join(R.CLASSIFY_COLS)


def fresh(name: str) -> Path:
    d = TEST / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    return d


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def row(key: str, target: str, note: str, cls: str = "global", basis: str = "00010000") -> str:
    return "\t".join((key, cls, target, basis, "agent", note, ""))


class Snapshot(unittest.TestCase):
    def test_labels(self):
        text = ("# address | symbol type | source | primary | namespace::name\n"
                "00050000 | Label | USER_DEFINED | primary | data_a\n"
                "00050000 | Label | USER_DEFINED | secondary | data_b\n"
                ".image::00000010 | Label | USER_DEFINED | primary | ns::data_c\n")
        self.assertEqual(RN.labels(text), {"00050000": {"data_a", "data_b"}, ".image::00000010": {"data_c"}})
        with self.assertRaises(ValueError):
            RN.labels("00050000 | Label | USER_DEFINED | data_a\n")

    def test_function_and_type_names(self):
        funcs = ("# comment\n"
                 "00010010 | 0x10 | __cdecl | USER_DEFINED | 0x0 | - | - | void __cdecl fd2_a(void)\n"
                 "    var EAX:4 | /uint | local_x\n"
                 "00010020 | 0x10 | __stdcall | USER_DEFINED | 0x4 | - | - | uint8 * fd2_b(int n)\n")
        self.assertEqual(RN.function_names(funcs), {"fd2_a", "fd2_b"})
        with self.assertRaises(ValueError):
            RN.function_names("00010010 | 0x10 | __cdecl | USER_DEFINED | 0x0 | - | - | nothing here\n")
        types = ("# comment\n"
                 "struct /fd2/common/pair | size=0x2 | align=0x1 | packing=disabled\n"
                 "    +0x000 | 0x1    | /uchar | first | a comment with words\n"
                 "    +0x001 | 0x1    | /uchar | second\n"
                 "enum /fd2/common/team | size=0x1\n"
                 "    TEAM_PLAYER = 0x0\n"
                 "    # a description line\n")
        self.assertEqual(RN.type_names(types), {"pair", "first", "second", "team", "TEAM_PLAYER"})

    def test_label_renames(self):
        base = {"1": {"old_a"}, "2": {"old_b", "old_c"}, "3": {"gone"}, "4": {"old_d"}, "5": {"old_e"},
                "6": {"same"}, "7": {"kept", "old_f"}, "9": {"twin"}, "a": {"twin"}, "b": {"pair"}, "c": {"pair"}}
        head = {"1": {"new_a"}, "2": {"new_bc"}, "4": {"new_d1", "new_d2"}, "5": {"new_e"}, "6": {"same"},
                "7": {"kept", "new_f"}, "8": {"old_e"}, "9": {"twin_x"}, "a": {"twin_y"}, "b": {"pair_n"},
                "c": {"pair_n"}}
        got = {(r["addr"], r["old"]): (r["new"], r["status"]) for r in RN.label_renames(base, head, {"old_e", "same"})}
        self.assertEqual(got, {("1", "old_a"): ("new_a", "rename"),
                               ("2", "old_b"): ("new_bc", "rename"), ("2", "old_c"): ("new_bc", "rename"),
                               ("4", "old_d"): ("new_d1 new_d2", "ambiguous"),
                               ("5", "old_e"): ("new_e", "reused"),          # the name labels address 8 today
                               ("7", "old_f"): ("new_f", "rename"),          # 3: removed, not renamed
                               # one old name at two addresses: two successors cannot be told apart, one can
                               ("9", "twin"): ("twin_x", "ambiguous"), ("a", "twin"): ("twin_y", "ambiguous"),
                               ("b", "pair"): ("pair_n", "rename"), ("c", "pair"): ("pair_n", "rename")})


class Rename(unittest.TestCase):
    def test_whole_identifiers_all_at_once(self):
        ren = RN.Renamer({"data_a": "data_b", "data_b": "data_c", "x": "y"})
        text, done, both = ren.line("`data_a` 與 data_a_tail、my_data_a、data_a[2]、(data_a)")
        self.assertEqual(text, "`data_b` 與 data_a_tail、my_data_a、data_b[2]、(data_b)")
        self.assertEqual(done, [("data_a", "data_b")] * 3)
        self.assertEqual(both, [])
        # a swap chain is one pass: the b that a became is not renamed again
        self.assertEqual(RN.Renamer({"data_a": "data_b", "data_b": "data_a"}).line("data_a data_b")[1],
                         [])                                              # each is the other's new name: left alone
        self.assertEqual(RN.Renamer({"data_a": "data_b", "data_b": "data_c"}).line("data_a")[0], "data_b")
        self.assertEqual(ren.line("no name here"), ("no name here", [], []))
        self.assertEqual(RN.Renamer({}).line("data_a"), ("data_a", [], []))

    def test_line_with_both_names_is_left_alone(self):
        ren = RN.Renamer({"data_a": "data_b", "old_x": "new_x"})
        text, done, both = ren.line("舊名 `data_a` 已改成 `data_b`；old_x 另計")
        self.assertEqual(text, "舊名 `data_a` 已改成 `data_b`；new_x 另計")
        self.assertEqual(done, [("old_x", "new_x")])
        self.assertEqual(both, [("data_a", "data_b")])

    def records(self, name: str) -> Path:
        rec = fresh(name) / "records"
        (rec / "classify").mkdir(parents=True)
        (rec / "functions").mkdir()
        (rec / "data").mkdir()
        lines = [HEAD_COLS,
                 row("M:00010000:R", "`data_a` 的值", "讀 data_a；`gone_field` 是舊欄位"),
                 row("M:00010004:R", "data_a", "", basis="data_a"),          # the basis cell is no text
                 row("I:00010008:0", "`KEPT` 與 `0x10`", "`data_a` 改名為 `data_b`", cls="named_const"),
                 row("M:0001000c:R", "`data_a`", "已改名為 data_b"),         # both names, in two cells of one row
                 "short\tline"]
        (rec / "classify" / "fd2_f.tsv").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
        (rec / "classify" / "fd2_crlf.tsv").write_bytes(
            (HEAD_COLS + "\r\n" + row("M:00010010:W", "`data_a`", "x") + "\r\n").encode("utf-8"))
        (rec / "functions" / "fd2_f.md").write_bytes(
            "# fd2_f\n\n- 讀 `data_a`，`gone_field` 與 gone_field。依據：00010000\n".encode("utf-8"))
        (rec / "functions" / "_index.md").write_bytes("`data_a` `gone_field`\n".encode("utf-8"))
        (rec / "data" / "unit.md").write_bytes("`data_a` 改名為 `data_b`；`gone_field`\n".encode("utf-8"))
        return rec

    RENAMES = [{"addr": "00050000", "old": "data_a", "new": "data_b", "status": "rename"},
               {"addr": "00050004", "old": "KEPT", "new": "OTHER", "status": "reused"},
               {"addr": "00050008", "old": "data_q", "new": "data_r data_s", "status": "ambiguous"}]
    BASE_IDS = {"data_a", "gone_field", "KEPT", "data_q"}
    HEAD_IDS = {"data_b", "KEPT"}

    def test_run_reports_without_writing(self):
        rec = self.records("report")
        before = files_under(rec)
        res = RN.run(rec, self.RENAMES, self.BASE_IDS, self.HEAD_IDS, write=False)
        self.assertEqual(files_under(rec), before)
        self.assertEqual(res["files"], 0)
        self.assertEqual([(a["file"], a["line"], a["old"], a["new"]) for a in res["applied"]],
                         [("classify/fd2_crlf.tsv", 2, "data_a", "data_b"),
                          ("classify/fd2_f.tsv", 2, "data_a", "data_b"), ("classify/fd2_f.tsv", 2, "data_a", "data_b"),
                          ("classify/fd2_f.tsv", 3, "data_a", "data_b"),
                          ("functions/fd2_f.md", 3, "data_a", "data_b")])
        self.assertEqual([(b["file"], b["line"], b["old"]) for b in res["both"]],
                         [("classify/fd2_f.tsv", 4, "data_a"), ("classify/fd2_f.tsv", 5, "data_a")])
        # stale: in backticks, an identifier of the base and none today; the bare mention is not listed,
        # nor is the old name on the line that holds both names counted twice
        self.assertEqual([(s["file"], s["line"], s["column"], s["identifier"]) for s in res["stale"]],
                         [("classify/fd2_f.tsv", 2, "note", "gone_field"),
                          ("classify/fd2_f.tsv", 4, "note", "data_a"),
                          ("classify/fd2_f.tsv", 5, "target", "data_a"),
                          ("functions/fd2_f.md", 3, "", "gone_field")])
        self.assertIn("`gone_field`", res["stale"][0]["context"])

    def test_run_writes_the_text_cells_only(self):
        rec = self.records("write")
        before = files_under(rec)
        res = RN.run(rec, self.RENAMES, self.BASE_IDS, self.HEAD_IDS, write=True)
        after = files_under(rec)
        self.assertEqual(res["files"], 3)
        self.assertEqual({k for k in after if after[k] != before[k]},
                         {"classify/fd2_f.tsv", "classify/fd2_crlf.tsv", "functions/fd2_f.md"})
        lines = after["classify/fd2_f.tsv"].decode("utf-8").split("\n")
        self.assertEqual(lines[0], HEAD_COLS)
        self.assertEqual(lines[1], row("M:00010000:R", "`data_b` 的值", "讀 data_b；`gone_field` 是舊欄位"))
        self.assertEqual(lines[2], row("M:00010004:R", "data_b", "", basis="data_a"))
        self.assertEqual(lines[3], before["classify/fd2_f.tsv"].decode("utf-8").split("\n")[3])
        self.assertEqual(lines[4], before["classify/fd2_f.tsv"].decode("utf-8").split("\n")[4])
        self.assertEqual(lines[5:], ["short\tline", ""])
        self.assertEqual(after["classify/fd2_crlf.tsv"],
                         (HEAD_COLS + "\r\n" + row("M:00010010:W", "`data_b`", "x") + "\r\n").encode("utf-8"))
        self.assertEqual(after["functions/fd2_f.md"],
                         "# fd2_f\n\n- 讀 `data_b`，`gone_field` 與 gone_field。依據：00010000\n".encode("utf-8"))
        # a second run has nothing left to replace and reports the same remainder
        again = RN.run(rec, self.RENAMES, self.BASE_IDS, self.HEAD_IDS, write=True)
        self.assertEqual((again["applied"], again["files"]), ([], 0))
        self.assertEqual(again["stale"], res["stale"])
        self.assertEqual(again["both"], res["both"])
        self.assertEqual(files_under(rec), after)

    def test_file_paths_are_not_identifiers(self):
        # the records write file paths in backticks (`data/params_battle_btl_aisc.md`); their parts
        # and extension are no identifiers, even when an identifier of the base has the same spelling
        for s in ("data/params_battle_btl_aisc.md", "rebuild_info/original_compiler.md", "src/include/util.h",
                  "tools/data_design/", "a-b/c.tsv"):
            self.assertTrue(RN.is_file_path(s), s)
        # not paths: a field access, a bare file name (spelled as a field access: `h.ah` is one), a
        # division (written with spaces in the records), a path without a file or directory end,
        # an expression with an index
        for s in ("runtime_char.hp_current", "foo.c", "h.ah", "SCREEN_HEIGHT / 2", "/ 2", "md/c",
                  "a/b[1].c", "pos/2.x y", "", "/abs/x.c"):
            self.assertFalse(RN.is_file_path(s), s)
        rec = fresh("paths") / "records"
        (rec / "classify").mkdir(parents=True)
        (rec / "functions").mkdir()
        (rec / "classify" / "fd2_p.tsv").write_bytes(
            (HEAD_COLS + "\n" + row("M:00010000:R", "`md`", "見 `data/x.md`") + "\n").encode("utf-8"))
        (rec / "functions" / "fd2_p.md").write_bytes(
            ("- 依據見 `data/params_battle_btl_aisc.md` 與 `rebuild_info/original_compiler.md`\n"
             "- `foo.c`、`runtime_char.md`、`md / 2`、`src/c.h`\n").encode("utf-8"))
        res = RN.run(rec, [], {"md", "c", "h", "data", "foo"}, {"runtime_char"}, write=False)
        self.assertEqual([(s["file"], s["line"], s["column"], s["identifier"]) for s in res["stale"]],
                         [("classify/fd2_p.tsv", 2, "target", "md"),
                          ("functions/fd2_p.md", 2, "", "c"), ("functions/fd2_p.md", 2, "", "foo"),
                          ("functions/fd2_p.md", 2, "", "md"), ("functions/fd2_p.md", 2, "", "md")])


class Real(unittest.TestCase):
    def test_head_has_nothing_left(self):
        """The records of HEAD: no replacement to make, no line holding both names, no stale
        identifier (the state the end of stage 2 leaves and later work must keep)."""
        before = files_under(RN.RECORDS)
        out = fresh("real")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = RN.main(["--out", str(out)])
        text = buf.getvalue()
        self.assertEqual(rc, 0, text)
        self.assertEqual(files_under(RN.RECORDS), before)
        for name, cols in (("renames.tsv", RN.RENAME_COLS), ("applied.tsv", RN.HIT_COLS), ("both.tsv", RN.HIT_COLS),
                           ("stale.tsv", RN.STALE_COLS)):
            lines = (out / name).read_text(encoding="utf-8").split("\n")
            self.assertEqual(lines[0].split("\t"), list(cols), name)
            if name != "renames.tsv":
                self.assertEqual(lines[1:], [""], name)
        # the renames are read from the two snapshots: check them against the files themselves
        rows = [l.split("\t") for l in (out / "renames.tsv").read_text(encoding="utf-8").split("\n")[1:-1]]
        self.assertTrue(rows)
        base = RN.labels(RN.snapshot_text(RN.dr.UINT32_BASE, "labels.txt"))
        head = RN.labels(RN.snapshot_text("HEAD", "labels.txt"))
        every_head = {n for ns in head.values() for n in ns}
        for addr, old, new, status in rows:
            self.assertIn(old, base[addr])
            self.assertNotIn(old, head.get(addr, set()))
            self.assertTrue(set(new.split(" ")) <= head[addr] - base[addr])
            if status == "rename":
                self.assertNotIn(old, every_head)
                self.assertNotIn(" ", new)
        self.assertIn(f"labels renamed at their address {len(rows)}", text)

    def test_output_must_be_in_the_workspace(self):
        with self.assertRaises(ValueError):
            RN.main(["--out", str(RN.REPO / "tools" / "data_design" / "no_such_dir")])
        self.assertFalse((RN.REPO / "tools" / "data_design" / "no_such_dir").exists())
        with self.assertRaises(ValueError):
            RN.src_identifiers("HEAD", RN.REPO / "tools" / "data_design" / "no_such_dir")

    def test_src_identifiers_of_a_commit(self):
        d = fresh("src_head")
        ids = RN.src_identifiers("HEAD", d)
        self.assertEqual(ids, R.code_identifiers(d / "src"))
        self.assertIn("runtime_char", ids)
        self.assertTrue((d / "src" / "include").is_dir())
        # the commit stage 2 started from had names that are gone today, and lacked today's
        old = RN.src_identifiers(RN.dr.UINT32_BASE, fresh("src_base"))
        self.assertTrue(old - ids)
        self.assertTrue(ids - old)


if __name__ == "__main__":
    shutil.rmtree(TEST, ignore_errors=True)
    unittest.main(verbosity=2)
