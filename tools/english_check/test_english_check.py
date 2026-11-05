"""Tests of tools/english_check/ against the live Ghidra (FD2.LE open, MCP on 127.0.0.1:8089).

    python tools/english_check/test_english_check.py

Output goes to workspace/english_check/test/, emptied first; the tests only read what they wrote.
The collected Ghidra texts are cross-checked with the committed Ghidra snapshot
(ghidra_snapshot/), the src/ segments with an independent regex lexer, and the name table with
the "共 N 筆" counts written in assets/proper_nouns.md itself.
"""
from __future__ import annotations

import collections
import re
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import english_check as ec  # noqa: E402

TEST = ec.WORKSPACE / "english_check" / "test"
SNAP = ec.REPO / "ghidra_snapshot"
FIXUP_LABEL = re.compile(r"fix_off32_[0-9a-f]{8}")
FIXUP_COMMENT = re.compile(r"fixup to -> [0-9a-f]{8}")


def write(p: Path, data: str | bytes) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        p.write_text(data, encoding="utf-8", newline="")
    else:
        p.write_bytes(data)
    return p


def fresh(name: str) -> Path:
    d = TEST / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    return d


def snapshot_comments() -> dict[tuple[str, str], str]:
    """(address, type) -> comment text, from ghidra_snapshot/comments.txt (each block is the
    comment's lines followed by one empty line)."""
    out, key, buf = {}, None, []
    text = (SNAP / "comments.txt").read_text(encoding="utf-8")
    lines = (text[:-1] if text.endswith("\n") else text).split("\n")
    for ln in lines + ["=== end [END]"]:
        m = re.fullmatch(r"=== (\S+) \[(\w+)\]", ln)
        if m:
            if key:
                out[key] = "\n".join(buf[:-1] if buf and buf[-1] == "" else buf)
            key, buf = (m.group(1), m.group(2)), []
        elif key:
            buf.append(ln)
    return out


def snapshot_lines(name: str) -> list[str]:
    return [ln for ln in (SNAP / name).read_text(encoding="utf-8").split("\n")
            if ln and not ln.startswith("#")]


def snapshot_counts() -> dict[str, int]:
    return {m.group(1): int(m.group(2)) for m in
            re.finditer(r"^(counts\.\S+) = (\d+)$", (SNAP / "program.txt").read_text(encoding="utf-8"), re.M)}


# An independent lexer for the cross-check: one alternation regex instead of a character loop.
REGION = re.compile(r"""(?P<comment>/\*.*?(?:\*/|\Z)|//(?:\\\n|[^\n])*)
                       |(?P<string>"(?:\\.|[^"\\\n])*"?)
                       |(?P<char>'(?:\\.|[^'\\\n])*'?)""", re.S | re.X)


def independent_kinds(text: str) -> list[tuple[str, str]]:
    """(run, kind) of every CJK run, in order."""
    spans = [(m.start(), m.end(), m.lastgroup) for m in REGION.finditer(text)]
    out = []
    for m in re.finditer(ec.CJK_RUN, text):
        kind = next((k for a, b, k in spans if a <= m.start() < b), "code")
        out.append((m.group(), kind))
    return out


class Names(unittest.TestCase):
    def test_real_table(self):
        names = ec.load_names()
        md = ec.NAMES.read_text(encoding="utf-8")
        total = sum(int(n) for n in re.findall(r"^共 (\d+) 筆。$", md, re.M))
        empty = len(re.findall(r"\| `UNUSED_[0-9A-F]{2}` \|", md))
        self.assertGreater(total, 0)
        self.assertGreater(empty, 0)
        self.assertEqual(sum(len(v) for v in names.values()), total - empty)
        self.assertEqual(names["索爾"], ["角色 0x00"])
        self.assertEqual(names["馬拉大陸"], ["地名與組織"])
        self.assertEqual(sorted(names["羅德鎮"]), ["地名與組織", "章節 0x01"])
        self.assertEqual(names["？？？"], ["職業 0x1A"])
        self.assertIn("袪麻術", names)
        self.assertNotIn("祛麻術", names)
        self.assertNotIn("（空白）", names)
        self.assertEqual(names["11"], ["道具 0x7D"])

    def test_malformed(self):
        d = fresh("names")
        ok = "## 角色（x）\n\n| id | 中文名 | 識別字 |\n|---|---|---|\n| 0x00 | 索爾 | `SOL` |\n"
        self.assertEqual(ec.load_names(write(d / "ok.md", ok)), {"索爾": ["角色 0x00"]})
        crlf = ok.replace("\n", "\r\n")
        self.assertEqual(ec.load_names(write(d / "crlf.md", crlf)), {"索爾": ["角色 0x00"]})
        with self.assertRaises(ValueError):
            ec.load_names(write(d / "cells.md", ok + "| 0x01 | 哈諾 |\n"))
        with self.assertRaises(ValueError):
            ec.load_names(write(d / "empty.md", ok + "| 0x01 |  | `HANNO` |\n"))
        with self.assertRaises(ValueError):
            ec.load_names(write(d / "none.md", "# 標題\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"))
        slot = ok + "| 0x01 | （空白） | `UNUSED_01` |\n"
        self.assertEqual(ec.load_names(write(d / "slot.md", slot)), {"索爾": ["角色 0x00"]})
        place = "## 地名與組織（對白）\n\n| 中文名 | 識別字 |\n|---|---|\n| 塞拉村 | `SERA_VILLAGE` |\n"
        self.assertEqual(ec.load_names(write(d / "place.md", place)), {"塞拉村": ["地名與組織"]})


class Runs(unittest.TestCase):
    def runs(self, s: str) -> list[str]:
        return [r for _, _, r in ec.runs(s)]

    def test_runs(self):
        self.assertEqual(self.runs("索爾 attacks 哈諾."), ["索爾", "哈諾"])
        self.assertEqual(self.runs("chapter 「北山道」 title"), ["「北山道」"])
        self.assertEqual(self.runs("ロード menu"), ["ロード"])
        self.assertEqual(self.runs("a — b → c × d ± e ▼ f · g é"), [])
        self.assertEqual(self.runs("A，B"), ["，"])
        self.assertEqual(self.runs("ＡＢ１"), ["ＡＢ１"])
        self.assertEqual(self.runs("한국 x ㄅㄆ x \U00020000"), ["한국", "ㄅㄆ", "\U00020000"])
        self.assertEqual(self.runs("索爾、哈諾"), ["索爾、哈諾"])


class SrcScan(unittest.TestCase):
    def test_regions(self):
        d = fresh("src_regions")
        c = ('int a; /* 註一 */ int b; // 註二 \\\n 續行\n'
             'char *s = "字串 \\" 仍是字串 /* 不是註解 */";\n'
             "char c = '\"'; /* 註三 */\n"
             'char *t = "//"; 程式\n'
             "/* 多行\n註解 */ x;\n")
        write(d / "src" / "a.c", c.replace("\n", "\r\n"))
        write(d / "src" / "sub" / "b.txt", "說明\n")
        write(d / "src" / "c.h", "// 標頭\n")
        segs, errs = ec.scan_src(d / "src")
        self.assertEqual(errs, [])
        rel = (d / "src").relative_to(ec.REPO).as_posix()
        self.assertEqual([(s.where, s.kind, s.text) for s in segs], [
            (f"{rel}/a.c:1:11", "comment", "註一"),
            (f"{rel}/a.c:1:27", "comment", "註二"),
            (f"{rel}/a.c:2:2", "comment", "續行"),
            (f"{rel}/a.c:3:12", "string", "字串"),
            (f"{rel}/a.c:3:18", "string", "仍是字串"),
            (f"{rel}/a.c:3:26", "string", "不是註解"),
            (f"{rel}/a.c:4:18", "comment", "註三"),
            (f"{rel}/a.c:5:17", "code", "程式"),
            (f"{rel}/a.c:6:4", "comment", "多行"),
            (f"{rel}/a.c:7:1", "comment", "註解"),
            (f"{rel}/c.h:1:4", "comment", "標頭"),
            (f"{rel}/sub/b.txt:1:1", "text", "說明"),
        ])
        self.assertEqual(segs[1].context, "int a; /* 註一 */ int b; // 註二 \\")
        self.assertEqual(segs[1].line, 1)

    def test_splices(self):
        """Backslash-newline is joined before lexing (translation phase 2)."""
        d = fresh("src_splices")
        c = ('// x \\\\\n續一\n'          # the last backslash splices: the comment goes on
             '/\\\n* 註二 */ int y;\n'     # a spliced comment opener
             'char *s = "字\\\n串";\n'     # a spliced string
             '程式\n')
        write(d / "src" / "s.c", c)
        segs, errs = ec.scan_src(d / "src")
        self.assertEqual(errs, [])
        rel = (d / "src").relative_to(ec.REPO).as_posix()
        self.assertEqual([(s.where, s.kind, s.text) for s in segs], [
            (f"{rel}/s.c:2:1", "comment", "續一"),
            (f"{rel}/s.c:4:3", "comment", "註二"),
            (f"{rel}/s.c:5:12", "string", "字"),
            (f"{rel}/s.c:6:1", "string", "串"),
            (f"{rel}/s.c:7:1", "code", "程式"),
        ])

    def test_not_utf8(self):
        d = fresh("src_bad")
        write(d / "src" / "big5.c", "/* 索爾 */".encode("cp950"))
        write(d / "src" / "ok.c", "/* 哈諾 */")
        segs, errs = ec.scan_src(d / "src")
        self.assertEqual([s.text for s in segs], ["哈諾"])
        self.assertEqual(len(errs), 1)
        self.assertIn("big5.c: not UTF-8", errs[0])

    def test_real_src(self):
        segs, errs = ec.scan_src()
        self.assertEqual(errs, [])
        by_file = collections.defaultdict(list)
        for s in segs:
            f, ln, col = s.where.rsplit(":", 2)
            by_file[f].append(s)
            text = (ec.REPO / f).read_text(encoding="utf-8").replace("\r\n", "\n")
            line = text.split("\n")[int(ln) - 1]
            self.assertTrue(line[int(col) - 1:].startswith(s.text), s.where)
            self.assertEqual(s.context, line.strip())
        files = sorted(p for p in ec.SRC.rglob("*") if p.is_file())
        self.assertGreater(len(files), 60)
        total = 0
        for p in files:
            rel = p.relative_to(ec.REPO).as_posix()
            text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            want = independent_kinds(text)
            self.assertEqual([(s.text, s.kind) for s in by_file.get(rel, [])], want, rel)
            total += len(want)
        self.assertEqual(len(segs), total)
        self.assertGreater(total, 0)


class Judge(unittest.TestCase):
    def test_judge(self):
        names = {"凱麗": ["角色 0x0C"], "羅德鎮": ["章節 0x01", "地名與組織"]}
        segs = [ec.Segment("src", "a.c:1:1", "comment", 1, t, "") for t in
                ("凱麗", "武者凱麗", "羅德鎮", "「羅德鎮」", "凱")]
        rows = ec.judge(segs, names)
        self.assertEqual([(r["status"], r["match"], r["inner"]) for r in rows], [
            ("ok", "角色 0x0C", ""), ("pending", "", ""), ("ok", "章節 0x01; 地名與組織", ""),
            ("pending", "", "羅德鎮 (章節 0x01; 地名與組織)"), ("pending", "", "")])
        two = ec.judge([ec.Segment("src", "a.c:1:1", "comment", 1, "凱麗、羅德鎮，", "")], names)
        self.assertEqual(two[0]["inner"], "凱麗 (角色 0x0C) / 羅德鎮 (章節 0x01; 地名與組織)")

    def test_comment_only_exception(self):
        """Only comments may keep a game noun in Chinese; identifiers use the table's identifier,
        and src string and char literals are game data outside the rule."""
        names = {"索爾": ["角色 0x00"]}
        cases = [("src", "comment", "ok"), ("src", "code", "pending"), ("src", "text", "pending"),
                 ("src", "string", "literal"), ("src", "char", "literal")]
        for kind in ("comment:PLATE", "comment:EOL", "param-comment", "local-comment", "tag-comment",
                     "field-comment", "enum-member-comment", "funcdef-param-comment", "block-comment",
                     "tree-group-comment", "type-description", "bookmark"):
            cases.append(("ghidra", kind, "ok"))
        for kind in ("symbol:Label", "symbol:Function", "param", "local", "tag", "category", "type",
                     "field", "enum-member", "funcdef-param", "equate", "bookmark-category", "block",
                     "tree", "tree-group"):
            cases.append(("ghidra", kind, "pending"))
        for side, kind, want in cases:
            r = ec.judge([ec.Segment(side, "w", kind, 1, "索爾", "")], names)[0]
            self.assertEqual((r["status"], r["match"]), (want, "角色 0x00"), (side, kind))
        r = ec.judge([ec.Segment("src", "w", "string", 1, "「索爾」", "")], names)[0]
        self.assertEqual((r["status"], r["inner"]), ("literal", ""))

    def test_read_texts_errors(self):
        d = fresh("texts")
        good = "kind\twhere\ttext\ncomment:EOL\t1\ta\\tb\\\\c\\nd\n"
        self.assertEqual(ec.read_texts(write(d / "good.tsv", good)), [("comment:EOL", "1", "a\tb\\c\nd")])
        for name, body in (("empty", ""), ("header", "kind\twhere\n"),
                           ("cells", "kind\twhere\ttext\na\tb\n"),
                           ("lone", "kind\twhere\ttext\na\tb\tc\\\n"),
                           ("unknown", "kind\twhere\ttext\na\tb\tc\\x\n")):
            with self.assertRaises(ValueError, msg=name):
                ec.read_texts(write(d / f"{name}.tsv", body))

    def test_out_dir(self):
        cwd = Path.cwd()
        try:
            import os
            os.chdir(ec.REPO / "src")
            got = ec.prepare_out(Path("workspace/english_check/test/rel"))
        finally:
            os.chdir(cwd)
        self.assertEqual(got, (TEST / "rel").resolve())
        self.assertTrue(got.is_dir())
        for bad in (Path("ghidra_snapshot"), ec.REPO / "workspace" / ".." / "src"):
            with self.assertRaises(ValueError):
                ec.prepare_out(bad)

    def test_ghidra_text_lines(self):
        segs = ec.scan_ghidra([("comment:PLATE", "00010010", "fd2_x — 索爾\r\nline two 哈諾，ok\n\n悠妮"),
                               ("symbol:Label", "00020000", "data_fd2_x"),
                               ("field-comment", "/fd2/s +0x4", "x\\t 珊")])
        self.assertEqual([(s.kind, s.where, s.line, s.text, s.context) for s in segs], [
            ("comment:PLATE", "00010010", 1, "索爾", "fd2_x — 索爾"),
            ("comment:PLATE", "00010010", 2, "哈諾，", "line two 哈諾，ok"),
            ("comment:PLATE", "00010010", 4, "悠妮", "悠妮"),
            ("field-comment", "/fd2/s +0x4", 1, "珊", "x\\t 珊")])


class Ghidra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST / "ghidra", ignore_errors=True)
        cls.console = ec.collect(TEST / "ghidra" / "a")
        ec.collect(TEST / "ghidra" / "b")
        cls.path = TEST / "ghidra" / "a" / "texts.tsv"
        cls.rows = ec.read_texts(cls.path)

    def test_deterministic_and_format(self):
        a = self.path.read_bytes()
        self.assertEqual(a, (TEST / "ghidra" / "b" / "texts.tsv").read_bytes())
        a.decode("utf-8")
        self.assertNotIn(b"\r", a)
        self.assertTrue(a.endswith(b"\n"))
        # Java sorts by UTF-16 code units
        keys = [tuple(c.encode("utf-16-be") for c in r) for r in self.rows]
        self.assertEqual(keys, sorted(keys))
        counts = collections.Counter(k for k, _, _ in self.rows)
        printed = dict(re.findall(r"^count\.(\S+)=(\d+)\r?$", self.console, re.M))
        self.assertEqual({k: str(v) for k, v in counts.items()}, printed)
        self.assertIn(f"texts={len(self.rows)}", self.console)
        self.assertTrue(all(t for _, _, t in self.rows))

    def test_outside_workspace(self):
        with self.assertRaises(ValueError):
            ec.collect(ec.REPO / "ghidra_snapshot")

    def test_comments_match_snapshot(self):
        snap = snapshot_comments()
        mine = {(w, k.split(":", 1)[1]): t for k, w, t in self.rows if k.startswith("comment:")}
        fixup = {key for key, t in mine.items() if key[1] == "PRE" and FIXUP_COMMENT.fullmatch(t)}
        counts = snapshot_counts()
        self.assertEqual(len(fixup), counts["counts.excluded.loaderFixupComments"])
        self.assertEqual(len(snap), counts["counts.comments"])
        self.assertEqual({k: v for k, v in mine.items() if k not in fixup}, snap)

    def test_symbols_match_snapshot(self):
        counts = snapshot_counts()
        labels = set()
        for ln in snapshot_lines("labels.txt"):
            addr, stype, _, _, name = ln.split(" | ")
            labels.add((addr, stype, name.rsplit("::", 1)[-1]))
        mine = {(w, k.split(":", 1)[1], t) for k, w, t in self.rows
                if k.startswith("symbol:") and k != "symbol:Function"}
        fix = {m for m in mine if FIXUP_LABEL.fullmatch(m[2])}
        self.assertEqual(len(fix), counts["counts.excluded.loaderFixupLabels"])
        self.assertEqual(mine - fix, labels)
        funcs = {ln.split(" | ")[0] for ln in snapshot_lines("functions.txt") if not ln.startswith(" ")}
        mine_f = [w for k, w, _ in self.rows if k == "symbol:Function"]
        self.assertEqual(len(funcs), counts["counts.functions"])
        self.assertEqual(sorted(mine_f), sorted(funcs))

    def test_named_locals_in_snapshot_are_collected(self):
        entry, want = None, set()
        for ln in (SNAP / "functions.txt").read_text(encoding="utf-8").split("\n"):
            if re.match(r"[0-9a-f]{8} \|", ln):
                entry = ln.split(" | ")[0]
            elif ln.startswith("    var "):
                want.add((entry, ln.split(" | ")[-1]))
        mine = {(w.split(" ")[0], t) for k, w, t in self.rows if k in ("param", "local")}
        self.assertGreater(len(want), 100)
        self.assertEqual(want - mine, set())

    def test_types_match_snapshot(self):
        want_types, want_fields, want_members, want_desc = set(), set(), set(), 0
        path = None
        for ln in snapshot_lines("data_types.txt"):
            m = re.match(r"(struct|union|enum|typedef|funcdef) (\S+)", ln)
            if m:
                kind, path = m.group(1), m.group(2)
                want_types.add(path)
                continue
            f = re.match(r"    \+0x([0-9a-f]+) \| [^|]+ \| [^|]+ \| ([^ |]+)", ln)
            if f and f.group(2) != "-":
                want_fields.add((path, int(f.group(1), 16), f.group(2)))
            e = re.fullmatch(r"    (.+) = 0x[0-9a-f]+", ln)   # member names may end in a space
            if e and kind == "enum":
                want_members.add((path, e.group(1)))
            if ln.startswith("    # "):
                want_desc += 1
        types = {(w.rstrip("/") + "/" + t) for k, w, t in self.rows if k == "type"}
        self.assertEqual(want_types - types, set())
        fields = set()
        for k, w, t in self.rows:
            if k == "field" and " +0x" in w:
                p, off = w.rsplit(" +0x", 1)
                fields.add((p, int(off, 16), t))
        # both directions for the types the snapshot lists (it omits unnamed fields)
        self.assertEqual({f for f in fields if f[0] in want_types}, want_fields)
        members = {(w, t) for k, w, t in self.rows if k == "enum-member"}
        self.assertEqual({m for m in members if m[0] in want_types}, want_members)
        # built-in types (e.g. /byte "Unsigned Byte (db)") are not in the snapshot
        self.assertEqual(want_desc, sum(1 for k, w, _ in self.rows if k == "type-description"
                                        and w in want_types))

    def test_program_trees(self):
        """Every tree has its root module; every memory block has a fragment of the same name
        in the default tree (Ghidra creates one per block when the program is imported)."""
        trees = [t for k, _, t in self.rows if k == "tree"]
        self.assertGreater(len(trees), 0)
        for t in trees:
            self.assertEqual(sum(1 for k, w, _ in self.rows if k == "tree-group" and w == t + ":"), 1)
        blocks = {t for k, _, t in self.rows if k == "block"}
        groups = {t for k, w, t in self.rows if k == "tree-group" and w.startswith(trees[0] + ":")}
        self.assertEqual(blocks - groups, set())

    def test_bookmarks_match_snapshot(self):
        self.assertEqual(sum(1 for k, _, _ in self.rows if k == "bookmark-category"),
                         snapshot_counts()["counts.bookmarks"])

    def test_cjk_matches_snapshot(self):
        """Every CJK run of the snapshot text files is a run of the collected texts."""
        snap = collections.Counter()
        for name in ("comments.txt", "labels.txt", "functions.txt", "data_types.txt", "data.txt",
                     "bookmarks.txt"):
            snap.update(r for _, _, r in ec.runs((SNAP / name).read_text(encoding="utf-8")))
        mine = collections.Counter(s.text for s in ec.scan_ghidra(self.rows))
        self.assertGreater(sum(snap.values()), 0)
        self.assertEqual(snap, mine)


class EndToEnd(unittest.TestCase):
    def test_live_run(self):
        out = TEST / "run"
        status = ec.run(out)
        rows = (out / "segments.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
        pend = (out / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
        self.assertEqual(pend, [r for r in rows if r.split("\t")[5] == "pending"])
        self.assertEqual(status, 1 if pend else 0)
        sides = collections.Counter(r.split("\t")[0] for r in rows)
        src, _ = ec.scan_src()
        self.assertEqual(sides["src"], len(src))
        self.assertEqual(sides["ghidra"], len(ec.scan_ghidra(ec.read_texts(out / "ghidra" / "texts.tsv"))))
        for r in rows:
            c = r.split("\t")
            self.assertEqual(len(c), len(ec.COLS))
            self.assertIn(c[5], ("ok", "pending", "literal"))
            if c[5] == "ok":
                self.assertTrue(c[6])
                self.assertTrue(ec.is_comment(c[0], c[2]))
            self.assertEqual(c[5] == "literal", c[0] == "src" and c[2] in ("string", "char"))
            if c[7]:
                self.assertEqual(c[5], "pending")

    def test_status(self):
        d = fresh("status")
        names = write(d / "names.md", "## 角色（x）\n\n| id | 中文名 | 識別字 |\n|---|---|---|\n| 0x00 | 索爾 | `SOL` |\n")
        write(d / "src" / "a.c", "/* 索爾 */\n")
        clean = write(d / "clean.tsv", "kind\twhere\ttext\ncomment:EOL\t00010000\tsee 索爾\n")
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=clean), 0)
        dirty = write(d / "dirty.tsv", "kind\twhere\ttext\ncomment:EOL\t00010000\t索爾的\n")
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=dirty), 1)
        pend = (d / "out" / "pending.tsv").read_text(encoding="utf-8").split("\n")
        self.assertEqual(pend[1].split("\t")[:6], ["ghidra", "00010000", "comment:EOL", "1", "索爾的", "pending"])
        write(d / "src" / "b.c", "/* x */".encode("utf-16"))
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=clean), 1)
        with self.assertRaises(ValueError):
            ec.run(ec.REPO / "ghidra_snapshot", src=d / "src", names_path=names, texts=clean)


if __name__ == "__main__":
    shutil.rmtree(TEST, ignore_errors=True)
    unittest.main(verbosity=2)
