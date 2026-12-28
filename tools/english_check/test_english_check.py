"""Tests of tools/english_check/ against the live Ghidra (FD2.LE open, MCP on 127.0.0.1:8089).

    python tools/english_check/test_english_check.py

Output goes to workspace/english_check/test/, emptied first; the tests only read what they wrote.
The collected Ghidra texts are cross-checked with the committed Ghidra snapshot
(ghidra_snapshot/), the src/ segments with an independent regex lexer, and the name table with
the "共 N 筆" counts written in assets/proper_nouns.md itself. The scopes are cross-checked with
the snapshot's function entries and data items, and with the first lines of the global
definitions and of the function definitions of src/ found by regular expressions.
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
    """(run, kind) of every run, in order."""
    spans = [(m.start(), m.end(), m.lastgroup) for m in REGION.finditer(text)]
    out = []
    for m in re.finditer(ec.FOREIGN_RUN, text):
        kind = next((k for a, b, k in spans if a <= m.start() < b), "code")
        out.append((m.group(), kind))
    return out


class Names(unittest.TestCase):
    def test_real_table(self):
        names = ec.load_names()
        md = ec.NAMES.read_text(encoding="utf-8")
        total = sum(int(n) for n in re.findall(r"^共 (\d+) 筆。$", md, re.M))
        empty = md.count("| （空白） |")
        self.assertGreater(total, 0)
        self.assertGreater(empty, 0)
        self.assertEqual(sum(len(v) for v in names.values()), total - empty)
        self.assertEqual(names["索爾"], ["角色 0x00"])
        self.assertEqual(names["馬拉大陸"], ["地名與組織"])
        self.assertEqual(sorted(names["羅德鎮"]), ["地名與組織", "章節 0x01"])
        self.assertEqual(names["？？？"], ["職業 0x1A", "職業 0x1C"])
        self.assertEqual(names["\u3000\u3000"], ["職業 0x1B"])   # the name page is two full-width spaces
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
        self.assertEqual(self.runs("a — b → c × d ± e ▼ f · g ‘h’ 5 °"), [])
        self.assertEqual(self.runs("A，B"), ["，"])
        self.assertEqual(self.runs("ＡＢ１"), ["ＡＢ１"])
        self.assertEqual(self.runs("한국 x ㄅㄆ x \U00020000"), ["한국", "ㄅㄆ", "\U00020000"])
        self.assertEqual(self.runs("索爾、哈諾"), ["索爾、哈諾"])

    def test_letters_of_other_scripts(self):
        """English is written with a-z: any other letter is another language, whatever the script,
        also when its accent is a separate character; dashes, arrows and signs are no letters."""
        self.assertEqual(self.runs("café naïve"), ["é", "ï"])
        self.assertEqual(self.runs("cafe\u0301"), ["\u0301"])
        self.assertEqual(self.runs("меню / Ωμέγα / שלום"), ["меню", "Ωμέγα", "שלום"])
        self.assertEqual(self.runs("索爾é"), ["索爾é"])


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

    def test_file_and_folder_names(self):
        """A file or folder name is an identifier: pending wherever the non-English part is, once
        per name, and a file that is not UTF-8 still has its name checked."""
        d = fresh("src_paths")
        write(d / "src" / "a.c", "int a;\n")
        write(d / "src" / "戰鬥" / "索爾.c", "int b;\n")
        write(d / "src" / "戰鬥" / "bad說.h", "/* 哈諾 */".encode("cp950"))
        segs, errs = ec.scan_src(d / "src")
        self.assertEqual(len(errs), 1)
        rel = (d / "src").relative_to(ec.REPO).as_posix()
        self.assertEqual([(s.where, s.kind, s.text, s.context, s.scope) for s in segs], [
            (f"{rel}/戰鬥", "path", "戰鬥", "戰鬥", "code"),
            (f"{rel}/戰鬥/bad說.h", "path", "說", "bad說.h", "data"),
            (f"{rel}/戰鬥/索爾.c", "path", "索爾", "索爾.c", "code")])
        rows = ec.judge(segs, {"索爾": ["角色 0x00"]})
        self.assertEqual({r["status"] for r in rows}, {"pending"})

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


C_SAMPLE = """\
/* file header: not attached, a blank line follows */

#include "fd2.h"

/* attached to the table */
static const uint8 table[] = {
    1, 2,   /* inside the initializer */
    3
};  /* after the semicolon */
/* touching the end of the table but attached to nothing below */

/* set apart by a preprocessor line */
#define N 3
int counter;

/* two comments: this one is not attached, */
/* the nearest one is */
extern int other;   // line comment after

typedef struct {
    int x;          /* field */
} pair;

/* prototype: not data */
static int f(int a);

/* function header: not data */
static int f(int a)
{
    int local = a;  /* local: not data */
    return local;
}

int last = 1;
"""
C_SAMPLE_DATA = set(range(5, 10)) | {14} | set(range(17, 19)) | set(range(20, 23)) | {34}


class Scope(unittest.TestCase):
    def test_c_data_lines(self):
        lines = C_SAMPLE.split("\n")
        self.assertEqual(lines[5], "static const uint8 table[] = {")
        self.assertEqual(lines[13], "int counter;")
        self.assertEqual(lines[33], "int last = 1;")
        self.assertEqual(ec.c_data_lines(C_SAMPLE), C_SAMPLE_DATA)
        self.assertEqual(ec.c_data_lines(""), set())
        self.assertEqual(ec.c_data_lines("int f(void)\n{\n    return 0;\n}\n"), set())
        # a lone ";" and a comment with nothing after it are no data definition
        self.assertEqual(ec.c_data_lines("/* a */\n;\n/* b */\n"), set())
        # the attached comment may span lines; only the nearest comment is attached
        self.assertEqual(ec.c_data_lines("/* a */\n\n/* b\n   c */\nint x;\n"), {3, 4, 5})
        self.assertEqual(ec.c_data_lines("/* a */\n/* b\n   c */\n/* d */\nint x;\n"), {4, 5})
        # a function header right above the comment of a table that precedes the function
        self.assertEqual(ec.c_data_lines("/* f: header */\n/* table */\nstatic int t[2];\nint f(void)\n{\n}\n"), {2, 3})

    def test_src_scopes(self):
        d = fresh("scope_src")
        names = {"索爾": ["角色 0x00"]}
        body = C_SAMPLE.replace("attached to the table", "索爾 table").replace("function header", "索爾 function") \
            .replace("local: not data", "索爾 local").replace("line comment after", "索爾 after") \
            .replace("file header", "索爾 file")
        write(d / "src" / "a.c", body)
        write(d / "src" / "a.h", "/* 索爾 */\nint f(int a);  /* 索爾 */\n")
        write(d / "src" / "notes.txt", "索爾\n")
        segs, errs = ec.scan_src(d / "src", d)
        self.assertEqual(errs, [])
        got = {(s.where.split(":")[0], s.line): s.scope for s in segs}
        self.assertEqual(got, {("src/a.c", 1): "code", ("src/a.c", 5): "data", ("src/a.c", 18): "data",
                               ("src/a.c", 27): "code", ("src/a.c", 30): "code",
                               ("src/a.h", 1): "data", ("src/a.h", 2): "data", ("src/notes.txt", 1): "code"})
        rows = ec.judge(segs, names)
        self.assertEqual({r["scope"] for r in rows}, set(ec.SCOPES))
        self.assertEqual([r["scope"] for r in rows], [s.scope for s in segs])
        # CRLF: the same lines
        write(d / "crlf" / "a.c", body.replace("\n", "\r\n").encode("utf-8"))
        segs2, _ = ec.scan_src(d / "crlf", d)
        self.assertEqual([(s.line, s.scope) for s in segs2],
                         [(s.line, s.scope) for s in segs if s.where.startswith("src/a.c")])

    def test_real_src_scopes(self):
        """Every header segment is data; in the .c files the first line of every global definition
        found by a regular expression is a data line, the first line of every function definition
        (a column-0 line that ends a declarator before a column-0 "{") is not, and no line inside a
        function body is."""
        segs, errs = ec.scan_src()
        self.assertEqual(errs, [])
        for s in segs:
            f = s.where.split(":")[0]
            if f.endswith(".h"):
                self.assertEqual(s.scope, "data", s.where)
            elif not f.endswith(".c"):
                self.assertEqual(s.scope, "code", s.where)
        self.assertEqual({s.scope for s in segs if s.where.split(":")[0].endswith(".c")}, set(ec.SCOPES))
        glob = re.compile(r"^(?:static\s+|const\s+|volatile\s+)*[A-Za-z_]\w*[\w\s\*]*?\bdata_fd2_\w+\s*(?:\[[^\]]*\]\s*)*(?:=|;)")
        nglob = nfunc = 0
        for p in sorted(ec.SRC.rglob("*.c")):
            text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            data = ec.c_data_lines(text)
            lines = text.split("\n")
            inside = False
            for no, l in enumerate(lines, 1):
                if inside:
                    self.assertNotIn(no, data, f"{p.name}:{no}")
                    if l.startswith("}"):
                        inside = False
                    continue
                if l == "{" and no > 1 and lines[no - 2].rstrip().endswith(")"):
                    inside = True
                    nfunc += 1
                    self.assertNotIn(no - 1, data, f"{p.name}:{no - 1}")
                    self.assertNotIn(no, data, f"{p.name}:{no}")
                elif glob.match(l):
                    nglob += 1
                    self.assertIn(no, data, f"{p.name}:{no}: {l}")
        self.assertGreater(nglob, 300)
        self.assertGreater(nfunc, 500)

    def test_ghidra_scope(self):
        code = [(0x10010, 0x1001f), (0x10030, 0x10030)]
        for kind in ("param", "local", "param-comment", "local-comment", "tag", "tag-comment"):
            self.assertEqual(ec.ghidra_scope(kind, "00050000 fd2_x", code), "code", kind)
        for kind in ("type", "type-description", "field", "field-comment", "enum-member", "enum-member-comment",
                     "category", "funcdef-param", "funcdef-param-comment", "equate", "block", "block-comment",
                     "tree", "tree-group", "tree-group-comment", "funcdef-comment", "program",
                     "option", "option-value", "property-map", "property"):
            self.assertEqual(ec.ghidra_scope(kind, "00010010", code), "data", kind)
        for kind in ("comment:PLATE", "comment:PRE", "comment:EOL", "symbol:Label", "symbol:Function"):
            self.assertEqual(ec.ghidra_scope(kind, "00010010", code), "code", kind)
            self.assertEqual(ec.ghidra_scope(kind, "0001001f", code), "code", kind)
            self.assertEqual(ec.ghidra_scope(kind, "00010030", code), "code", kind)
            self.assertEqual(ec.ghidra_scope(kind, "0001000f", code), "data", kind)
            self.assertEqual(ec.ghidra_scope(kind, "00010020", code), "data", kind)
            self.assertEqual(ec.ghidra_scope(kind, "00010031", code), "data", kind)
            self.assertEqual(ec.ghidra_scope(kind, ".image::00010010", code), "data", kind)
            self.assertEqual(ec.ghidra_scope(kind, "00010010", []), "data", kind)
        self.assertEqual(ec.ghidra_scope("bookmark", "00010012 Note", code), "code")
        self.assertEqual(ec.ghidra_scope("bookmark-category", "00050000 Note", code), "data")
        segs = ec.scan_ghidra([("comment:PLATE", "00010010", "索爾"), ("comment:PRE", "00050000", "索爾")], code)
        self.assertEqual([s.scope for s in segs], ["code", "data"])
        self.assertEqual([s.scope for s in ec.scan_ghidra([("comment:PLATE", "00010010", "索爾")])], ["data"])

    def test_read_code_ranges(self):
        d = fresh("code_ranges")
        ok = write(d / "ok.tsv", "start\tend\n00010010\t0001001f\n00010030\t00010030\n")
        self.assertEqual(ec.read_code_ranges(ok), [(0x10010, 0x1001f), (0x10030, 0x10030)])
        self.assertEqual(ec.read_code_ranges(write(d / "none.tsv", "start\tend\n")), [])
        for name, body in (("head", "a\tb\n"), ("empty", ""), ("cells", "start\tend\n00010010\n"),
                           ("space", "start\tend\n.image::00000010\t.image::00000011\n"),
                           ("back", "start\tend\n00010010\t0001000f\n"),
                           ("order", "start\tend\n00010030\t00010031\n00010010\t0001001f\n"),
                           ("overlap", "start\tend\n00010010\t0001001f\n0001001f\t00010020\n")):
            with self.assertRaises(ValueError, msg=name):
                ec.read_code_ranges(write(d / f"{name}.tsv", body))

    def test_scope_option(self):
        d = fresh("scope_run")
        names = write(d / "names.md", "## 角色（x）\n\n| id | 中文名 | 識別字 |\n|---|---|---|\n| 0x00 | 索爾 | `SOL` |\n")
        write(d / "src" / "a.h", "/* 索爾的 */\n")
        write(d / "src" / "a.c", "/* 索爾們 */\nint f(void)\n{\n    return 0;\n}\n")
        texts = write(d / "texts.tsv", "kind\twhere\ttext\ncomment:PLATE\t00010010\t索爾之\n"
                                       "comment:PRE\t00050000\t索爾與\n")
        code = write(d / "code.tsv", "start\tend\n00010010\t0001001f\n")

        def go(scope, src="src"):
            status = ec.run(d / "out", src=d / src, names_path=names, texts=texts, code=code, scope=scope)
            read = lambda n: [r.split("\t") for r in (d / "out" / n).read_text(encoding="utf-8").split("\n")[1:-1]]
            return status, read("segments.tsv"), read("pending.tsv")
        s, e = ec.COLS.index("scope"), ec.COLS.index("segment")
        status, every, pend = go(None)
        self.assertEqual(status, 1)
        self.assertEqual(sorted((r[s], r[e]) for r in every),
                         [("code", "索爾之"), ("code", "索爾們"), ("data", "索爾的"), ("data", "索爾與")])
        self.assertEqual(pend, every)
        for scope in ec.SCOPES:
            status, every2, pend = go(scope)
            self.assertEqual(status, 1)
            self.assertEqual(every2, every)                       # segments.tsv always holds every segment
            self.assertEqual(pend, [r for r in every if r[s] == scope])
            self.assertEqual(len(pend), 2)
        # the data scope passes once its segments do, whatever the code scope holds, and the other way round
        write(d / "fixed" / "a.h", "/* 索爾 */\n")
        write(d / "fixed" / "a.c", "/* 索爾們 */\nint f(void)\n{\n    return 0;\n}\n")
        texts = write(d / "texts.tsv", "kind\twhere\ttext\ncomment:PLATE\t00010010\t索爾之\n"
                                       "comment:PRE\t00050000\t索爾\n")
        self.assertEqual([go(x, "fixed")[0] for x in ("data", "code", None)], [0, 1, 1])
        self.assertEqual(go("data", "fixed")[2], [])
        # without code.tsv every Ghidra address is a data address
        ec.run(d / "out", src=d / "fixed", names_path=names, texts=texts, scope="data")
        left = (d / "out" / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
        self.assertEqual([r.split("\t")[e] for r in left], ["索爾之"])
        # a file that cannot be read fails every scope
        write(d / "fixed" / "b.c", "/* x */".encode("utf-16"))
        self.assertEqual(go("data", "fixed")[0], 1)
        with self.assertRaises(ValueError):
            ec.run(d / "out", src=d / "src", names_path=names, texts=texts, code=code, scope="header")


class Ghidra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST / "ghidra", ignore_errors=True)
        cls.console = ec.collect(TEST / "ghidra" / "a")
        ec.collect(TEST / "ghidra" / "b")
        cls.path = TEST / "ghidra" / "a" / "texts.tsv"
        cls.rows = ec.read_texts(cls.path)

    def test_code_ranges_match_snapshot(self):
        """code.tsv: deterministic, each range a longest run, every function entry of the snapshot
        on an instruction and no defined data item of the snapshot touching one."""
        a = (TEST / "ghidra" / "a" / "code.tsv").read_bytes()
        self.assertEqual(a, (TEST / "ghidra" / "b" / "code.tsv").read_bytes())
        self.assertNotIn(b"\r", a)
        code = ec.read_code_ranges(TEST / "ghidra" / "a" / "code.tsv")
        self.assertIn(f"code_ranges={len(code)}", self.console)
        self.assertTrue(code)
        for (_, e1), (s2, _) in zip(code, code[1:]):
            self.assertGreater(s2, e1 + 1)                        # adjacent runs are one range
        starts = [c[0] for c in code]

        def on_code(addr: int) -> bool:
            k = __import__("bisect").bisect_right(starts, addr) - 1
            return k >= 0 and code[k][0] <= addr <= code[k][1]
        entries = [ln.split(" | ")[0] for ln in snapshot_lines("functions.txt") if not ln.startswith(" ")]
        self.assertGreater(len(entries), 1000)
        for e in entries:
            self.assertTrue(on_code(int(e, 16)), e)
            self.assertEqual(ec.ghidra_scope("comment:PLATE", e, code), "code")
        items = [ln.split(" | ") for ln in snapshot_lines("data.txt")]
        plain = [(int(c[0], 16), int(c[1], 16)) for c in items if ec.PLAIN_ADDR.fullmatch(c[0])]
        self.assertGreater(len(plain), 500)
        for addr, size in plain:
            k = __import__("bisect").bisect_right(starts, addr + size - 1) - 1
            self.assertFalse(k >= 0 and code[k][1] >= addr, f"{addr:08x}")
            self.assertEqual(ec.ghidra_scope("comment:PRE", f"{addr:08x}", code), "data")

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

    def test_every_kind_of_text_is_collected(self):
        """Texts FD2.LE has none of today: PlantTexts.java writes one of each kind, collects, and
        rolls back; afterwards the program is as it was."""
        out = fresh("ghidra_planted")
        user = Path.home() / "ghidra_scripts" / ec.SCRIPT.name   # a script runs another one from there only
        plant = Path(__file__).with_name("PlantTexts.java")
        with ec.ghidra_slot.slot("english_check"):               # the directory is shared by every worktree
            had = user.read_bytes() if user.exists() else None
            shutil.copyfile(ec.SCRIPT, user)
            try:
                console = ec.post_script(out.as_posix(), script=plant).get("console_output", "")
            finally:
                user.unlink(missing_ok=True) if had is None else user.write_bytes(had)
        want = re.findall(r"^planted (\S+)\t(.+?)\r?$", console, re.M)
        self.assertEqual(len(want), 8, console[-1500:])
        got = {(k, t) for k, _, t in ec.read_texts(out / "texts.tsv")}
        self.assertEqual([w for w in want if w not in got], [])
        self.assertIn(("program", "FD2.LE"), got)
        ec.collect(TEST / "ghidra" / "after")
        self.assertEqual((TEST / "ghidra" / "after" / "texts.tsv").read_bytes(), self.path.read_bytes())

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
            elif k == "field" and " #" in w:               # a union member: every one is at offset 0
                fields.add((w.rsplit(" #", 1)[0], 0, t))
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

    def test_runs_match_snapshot(self):
        """Every run of the snapshot text files is a run of the collected texts."""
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
        st, kd, mt, inn, sc = (ec.COLS.index(x) for x in ("status", "kind", "match", "inner", "scope"))
        self.assertEqual(pend, [r for r in rows if r.split("\t")[st] == "pending"])
        self.assertEqual(status, 1 if pend else 0)
        sides = collections.Counter(r.split("\t")[0] for r in rows)
        src, _ = ec.scan_src()
        self.assertEqual(sides["src"], len(src))
        self.assertEqual(sides["ghidra"], len(ec.scan_ghidra(ec.read_texts(out / "ghidra" / "texts.tsv"))))
        code = ec.read_code_ranges(out / "ghidra" / "code.tsv")
        entries = {ln.split(" | ")[0] for ln in snapshot_lines("functions.txt") if not ln.startswith(" ")}
        plates = 0
        for r in rows:
            c = r.split("\t")
            self.assertEqual(len(c), len(ec.COLS))
            self.assertIn(c[st], ("ok", "pending", "literal"))
            self.assertIn(c[sc], ec.SCOPES)
            if c[st] == "ok":
                self.assertTrue(c[mt])
                self.assertTrue(ec.is_comment(c[0], c[kd]))
            self.assertEqual(c[st] == "literal", c[0] == "src" and c[kd] in ("string", "char"))
            if c[inn]:
                self.assertEqual(c[st], "pending")
            if c[0] == "ghidra":
                self.assertEqual(c[sc], ec.ghidra_scope(c[kd], c[1], code))
                if c[kd] == "comment:PLATE" and c[1] in entries:
                    plates += 1
                    self.assertEqual(c[sc], "code")               # a function's plate is the function's
        self.assertGreater(plates, 0)
        # the two scopes share the pending segments between them, and the exit status follows each
        for scope in ec.SCOPES:
            status = ec.run(TEST / f"run_{scope}", scope=scope)
            mine = (TEST / f"run_{scope}" / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
            self.assertEqual(mine, [r for r in pend if r.split("\t")[sc] == scope])
            self.assertEqual(status, 1 if mine else 0)
            self.assertEqual((TEST / f"run_{scope}" / "segments.tsv").read_bytes(), (out / "segments.tsv").read_bytes())

    def test_status(self):
        d = fresh("status")
        names = write(d / "names.md", "## 角色（x）\n\n| id | 中文名 | 識別字 |\n|---|---|---|\n| 0x00 | 索爾 | `SOL` |\n")
        write(d / "src" / "a.c", "/* 索爾 */\n")
        clean = write(d / "clean.tsv", "kind\twhere\ttext\ncomment:EOL\t00010000\tsee 索爾\n")
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=clean), 0)
        dirty = write(d / "dirty.tsv", "kind\twhere\ttext\ncomment:EOL\t00010000\t索爾的\n")
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=dirty), 1)
        pend = (d / "out" / "pending.tsv").read_text(encoding="utf-8").split("\n")
        self.assertEqual(pend[1].split("\t")[:7],
                         ["ghidra", "00010000", "comment:EOL", "data", "1", "索爾的", "pending"])
        write(d / "src" / "b.c", "/* x */".encode("utf-16"))
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=clean), 1)
        with self.assertRaises(ValueError):
            ec.run(ec.REPO / "ghidra_snapshot", src=d / "src", names_path=names, texts=clean)


class Only(unittest.TestCase):
    """--only: the text of some game functions."""

    def test_small(self):
        d = fresh("only")
        names = write(d / "names.md", "## 角色（x）\n\n| id | 中文名 | 識別字 |\n|---|---|---|\n| 0x00 | 索爾 | `SOL` |\n")
        write(d / "src" / "a.c", "/* fd2_f -- 索爾甲\n * 索爾乙 */\n"            # 1-2: the header of fd2_f
                                 "/* 索爾丙 */\n"                                # 3: another comment, not the header
                                 "int fd2_f(void)\n{\n    return 0; /* 索爾丁 */\n}\n"   # 4-7
                                 "/* fd2_g -- 索爾戊 */\nint fd2_g(void)\n{\n    return 1;\n}\n"
                                 "#if 0\nint fd2_f(void) { return 2; /* 索爾己 */ }\n#endif\n")   # a second definition
        texts = write(d / "texts.tsv", "kind\twhere\ttext\n"
                                       "comment:PLATE\t00010010\t索爾一\n"        # fd2_f entry
                                       "comment:EOL\t00010018\t索爾二\n"          # inside fd2_f's second range
                                       "comment:EOL\t00010014\t索爾三\n"          # in the gap between its ranges
                                       "local\t00010010 x\t索爾四\n"              # its variable
                                       "param-comment\t00010010 a\t索爾八\n"      # its parameter's comment
                                       "local\t00010040 y\t索爾五\n"              # fd2_g's variable
                                       "symbol:Label\t00010041\t索爾六\n"         # inside fd2_g
                                       "comment:PRE\t00050000\t索爾七\n")         # data
        bodies = write(d / "bodies.tsv", "func\tentry\tstart\tend\n"
                                         "fd2_f\t00010010\t00010010\t00010013\nfd2_f\t00010010\t00010018\t0001001f\n"
                                         "fd2_g\t00010040\t00010040\t0001004f\n")
        code = write(d / "code.tsv", "start\tend\n00010010\t0001004f\n")

        def go(only):
            status = ec.run(d / "out", src=d / "src", names_path=names, texts=texts, code=code, only=only, bodies=bodies)
            pend = (d / "out" / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
            every = (d / "out" / "segments.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
            return status, sorted(r.split("\t")[ec.COLS.index("segment")] for r in pend), len(every)
        status, segs, n = go(["fd2_f"])
        self.assertEqual(status, 1)
        self.assertEqual(segs, sorted(["索爾甲", "索爾乙", "索爾丁", "索爾己", "索爾一", "索爾二", "索爾四", "索爾八"]))
        self.assertEqual(n, 14)                                    # segments.tsv keeps every segment (6 + 8)
        self.assertEqual(go(["fd2_g"])[1], sorted(["索爾戊", "索爾五", "索爾六"]))
        self.assertEqual(go(["fd2_f", "fd2_g"])[1], sorted(go(["fd2_f"])[1] + go(["fd2_g"])[1]))
        for bad in (["fd2_h"], [], ["fd2_f,fd2_g"]):
            with self.assertRaises(ValueError):
                go(bad)
        # a function with only clean text passes even though others are pending
        write(d / "src" / "a.c", "/* fd2_g -- 索爾 */\nint fd2_g(void)\n{\n    return 1;\n}\n/* 索爾丙 */\n")
        texts2 = write(d / "texts2.tsv", "kind\twhere\ttext\ncomment:PLATE\t00010010\t索爾一\n")
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=texts2, code=code, only=["fd2_g"],
                                bodies=bodies), 0)
        self.assertEqual(ec.run(d / "out", src=d / "src", names_path=names, texts=texts2, code=code, bodies=bodies), 1)

    def test_bodies(self):
        d = fresh("bodies")
        b = ec.read_bodies(write(d / "b.tsv", "func\tentry\tstart\tend\nfd2_a\t00010000\t00010000\t00010003\n"
                                              "fd2_a\t00010000\t00010010\t00010011\n"))
        self.assertEqual(b, {"fd2_a": ("00010000", [(0x10000, 0x10003), (0x10010, 0x10011)])})
        for body in ("x\n", "func\tentry\tstart\tend\nfd2_a\t1\t2\t3\n",
                     "func\tentry\tstart\tend\nfd2_a\t00010000\t00010000\t00010003\nfd2_a\t00010004\t00010004\t00010005\n"):
            with self.assertRaises(ValueError):
                ec.read_bodies(write(d / "bad.tsv", body))

    def test_live(self):
        """Every pending segment of a live --only run is in the full run, inside the functions' src/
        lines (from an independent search of the definitions) or Ghidra text on their bodies."""
        full = TEST / "only_full"
        ec.run(full)
        rows = [r.split("\t") for r in (full / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]]
        bodies = full / "bodies.tsv"
        ec.collect_bodies(bodies)
        b = ec.read_bodies(bodies)
        # the two functions with the most pending Ghidra segments on their entries, filled up with
        # game functions when fewer have any
        entry_of = {v[0]: k for k, v in b.items()}
        count = collections.Counter(entry_of[r[1].split(" ")[0]] for r in rows
                                    if r[0] == "ghidra" and r[1].split(" ")[0] in entry_of)
        names = [n for n, _ in count.most_common(2)]
        names += [n for n in sorted(b) if n.startswith("fd2_") and n not in names][:2 - len(names)]
        self.assertEqual(len(names), 2)
        out = TEST / "only_live"
        status = ec.run(out, only=names)
        mine = [r.split("\t") for r in (out / "pending.tsv").read_text(encoding="utf-8").split("\n")[1:-1]]
        self.assertEqual(status, 1 if mine else 0)
        self.assertTrue(set(map(tuple, mine)) <= set(map(tuple, rows)))
        # independent: definition lines from a regex over src/, Ghidra from the body ranges
        lines = collections.defaultdict(set)
        for p in ec.SRC.rglob("*.c"):
            text = p.read_text(encoding="utf-8")
            for n in names:
                for m in re.finditer(rf"^[^\n;#]*\b{n}\s*\([^;{{]*\)\s*\{{", text, re.M):
                    start = text.count("\n", 0, m.start()) + 1
                    depth, i = 0, m.end() - 1
                    while True:
                        depth += {"{": 1, "}": -1}.get(text[i], 0)
                        if depth == 0:
                            break
                        i += 1
                    lines[p.relative_to(ec.REPO).as_posix()].update(range(start, text.count("\n", 0, i) + 2))
        ranges = [r for n in names for r in b[n][1]]
        entries = {b[n][0] for n in names}
        for r in rows:
            side, where, kind = r[0], r[1], r[2]
            if side == "src":
                path, ln = where.split(":")[0], int(where.split(":")[1])
                if ln in lines.get(path, ()):
                    self.assertIn(r, mine)                         # every pending line of a definition
            else:
                a = where.split(" ")[0]
                on_body = re.fullmatch("[0-9a-f]{8}", a) and any(lo <= int(a, 16) <= hi for lo, hi in ranges)
                if (kind in ("param", "local", "param-comment", "local-comment") and a in entries) \
                        or (ec.ADDRESSED.fullmatch(kind) and on_body):
                    self.assertIn(r, mine)
        for r in mine:
            if r[0] == "ghidra":
                a = r[1].split(" ")[0]
                self.assertTrue(a in entries or any(lo <= int(a, 16) <= hi for lo, hi in ranges), r)


if __name__ == "__main__":
    shutil.rmtree(TEST, ignore_errors=True)
    unittest.main(verbosity=2)
