"""Tests of tools/proper_noun_occurrences/ against the live Ghidra (FD2.LE open, MCP on
127.0.0.1:8089) and the real repo.

    python tools/proper_noun_occurrences/test_proper_noun_occurrences.py

ghidra_snapshot/ must be the export of the current Ghidra state. Output goes to
workspace/proper_noun_occurrences/test/, emptied first. The parsed existing-writing cells are
checked by rebuilding each cell from its parts, the matcher with worked examples, and the run over
the real src/, Ghidra and knowledge base with an independent search (one regex per form over the
raw files) and the committed Ghidra snapshot (ghidra_snapshot/). That run reads a name table of
the test (LIVE_TABLE), because the real one lists only the writings still to be corrected, which
can be none.
"""
from __future__ import annotations

import collections
import re
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proper_noun_occurrences as po  # noqa: E402

TEST = po.WORKSPACE / "proper_noun_occurrences" / "test"
SNAP = po.REPO / "ghidra_snapshot"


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


TABLE = """# t

## 角色（char_id 0x00–0x1F）

共 2 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 索爾 | `SOL` | src: Sol (uitab.c); KB: Lan (a.md, b.md) | 自訂拼寫 |
| 0x01 | 哈諾 | `HANNO` |  | 自訂拼寫 |

## 地名與組織（對白與副標）

| 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|
| 北山道 | `NORTH_MOUNTAIN_ROAD` | src: Bei Shan Dao (chtab2.c) | 描述性 |
"""

# Writings that src/, Ghidra and the knowledge base really have: Latin and Chinese ones, two that
# differ in case only, one that starts another, one that two rows list, and places in comments,
# code, strings, function names and an ADR. Every location is a file that has the writing.
LIVE_TABLE = """# names

## 角色（char_id 0x00–0x1F）

共 2 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x03 | 哈瓦特 | `HAWAT` | src: Hawat / hawat (src/field/chevt1.c) | HAWAT |
| 0x06 | 萊汀 | `LAITEN` | src: laiten (src/field/chevt1.c, src/include/field.h); KB: laiten (chapters/chapter_09.md) | laiten |

## 敵我軍單位（char_id 0x44–0x87）

共 4 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x66 | 獸人 | `ORC` | src: orc (src/field/chevt1.c) |  |
| 0x67 | 獸人隊長 | `ORC_CAPTAIN` | src: orc captain (src/field/chevt1.c) |  |
| 0x7B | 水魔神 | `WATER_FIEND` | src: 魔神 (src/field/chevt1.c); KB: 魔神 (GLOSSARY.md) |  |
| 0x7C | 風魔神 | `WIND_FIEND` | KB: 魔神 (assets/enemies.md) |  |

## 其他

共 2 筆。

| 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|
| 密碼 | `PASSWORD` | src: password (src/table/table.c) |  |
| 執行期角色 | `RUNTIME_CHAR` | KB: runtime char (docs/adr/0003-classify-universe-before-vocabulary.md) |  |
"""


class Parse(unittest.TestCase):
    def test_examples(self):
        P = po.parse_existing
        self.assertEqual(P("src: Sol (uitab.c); KB: Lan (assets/characters.md, chapters/chapter_01.md)"),
                         [po.Part("src", ("Sol",), "uitab.c", ""),
                          po.Part("KB", ("Lan",), "assets/characters.md, chapters/chapter_01.md", "")])
        self.assertEqual(P("src: Shan"), [po.Part("src", ("Shan",), None, "")])
        self.assertEqual(P("src: Yuni / yuni (chevt2.c, promote.c)"),
                         [po.Part("src", ("Yuni", "yuni"), "chevt2.c, promote.c", "")])
        # nested parentheses and a note after the location
        self.assertEqual(P('src: Sumeti (battle.c f 註解 "char 0x11 (Sumeti)")，對不上任何名稱'),
                         [po.Part("src", ("Sumeti",), 'battle.c f 註解 "char 0x11 (Sumeti)"',
                                  "，對不上任何名稱")])
        # a segment without a label continues the previous one; a path as label
        self.assertEqual(P("src: RuneWarrior (btltab3.c); magic-warrior (uitab.c)"),
                         [po.Part("src", ("RuneWarrior",), "btltab3.c", ""),
                          po.Part(None, ("magic-warrior",), "uitab.c", "")])
        self.assertEqual(P("src: Dakuse (btltab.c); rebuild_info/equivalence/rules.md: Dakuse"),
                         [po.Part("src", ("Dakuse",), "btltab.c", ""),
                          po.Part("rebuild_info/equivalence/rules.md", ("Dakuse",), None, "")])
        self.assertEqual(P("KB: 麻痹術 / 麻痺術"), [po.Part("KB", ("麻痹術", "麻痺術"), None, "")])
        self.assertEqual(P("src: orc leader / captain (chevt1.c)"),
                         [po.Part("src", ("orc leader", "captain"), "chevt1.c", "")])
        self.assertEqual(po.forms_of(P("src: Sol (a); KB: Sol / Lan")), ["Sol", "Lan"])
        # a note without a location
        self.assertEqual(P("src: Sumeti，對不上"), [po.Part("src", ("Sumeti",), None, "，對不上")])

    def test_malformed(self):
        for bad in ["", "src: ", "src: Sol (a", "src: Sol (a) x", "src: Sol (a)(b)",
                    "src: Sol / / Lan", "src:  Sol", "src: Sol;KB: Lan", "src: Sol (a);",
                    "src: Sol ) x", "名稱: Sol", "src: Sol，x (a)", "src: a: b",
                    "x y.md: Sol"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                po.parse_existing(bad)

    def check_round_trip(self, entries: list[po.Entry]):
        """Every non-empty cell parses, and its parts rebuild the cell."""
        for e in entries:
            with self.subTest(entry=e.label):
                parts = po.parse_existing(e.existing)
                self.assertEqual(po.render_existing(parts), e.existing)
                for f in po.forms_of(parts):
                    self.assertIn(f, e.existing)
                    self.assertEqual(f, f.strip())

    def test_round_trip_live_table(self):
        entries = po.load_entries(write(fresh("round_trip") / "names.md", LIVE_TABLE))
        self.assertEqual(len(entries), LIVE_TABLE.count("| `"))
        self.check_round_trip(entries)

    def test_real_table(self):
        """Every row of the real table is read, and the cells that are filled in parse. The list
        may be empty: it holds only the writings still to be corrected."""
        counts = [int(n) for n in re.findall(r"^共 (\d+) 筆。$", po.NAMES.read_text(encoding="utf-8"), re.M)]
        self.assertTrue(counts)
        self.assertEqual(len(list(po.table_rows(po.NAMES))), sum(counts))
        self.check_round_trip(po.load_entries())

    def test_load_entries(self):
        d = fresh("load")
        t = write(d / "t.md", TABLE)
        es = po.load_entries(t)
        self.assertEqual([(e.label, e.existing, e.line) for e in es],
                         [("角色 0x00 `SOL`", "src: Sol (uitab.c); KB: Lan (a.md, b.md)", 9),
                          ("地名與組織 北山道 `NORTH_MOUNTAIN_ROAD`", "src: Bei Shan Dao (chtab2.c)", 16)])
        write(t, TABLE.replace("| 自訂拼寫 |\n| 0x01", "|\n| 0x01"))
        with self.assertRaises(ValueError):
            po.load_entries(t)
        write(t, TABLE.replace("`SOL`", "SOL"))
        with self.assertRaises(ValueError):
            po.load_entries(t)
        write(t, "# t\n")
        with self.assertRaises(ValueError):
            po.load_entries(t)


class Match(unittest.TestCase):
    def test_latin(self):
        F = po.find_form
        # case-sensitive, whole words; '_' and non-ASCII characters are word boundaries
        self.assertEqual(F("Sol", "Sol and sol and SOL"), [0])
        self.assertEqual(F("Sol", "Solid console Sols Sol2 2Sol xSol"), [25, 30])
        self.assertEqual(F("Sol", "(Sol) _Sol_ 索爾Sol的 Sol"), [1, 7, 14, 19])
        self.assertEqual(F("hawate", "fd2_x__ch1_hawate_berserk"), [11])
        # camel-case boundaries: an upper-case start after a lower-case letter or digit, and an
        # upper-case letter after a lower-case end
        self.assertEqual(F("Sword", "SwordMaster swordX theSword Swordsman"), [0, 22])
        self.assertEqual(F("DragonKnight", "DragonKnightL DragonKnight"), [0, 14])
        self.assertEqual(F("DragonKnightL", "DragonKnightL DragonKnightLx"), [0])
        self.assertEqual(F("orc", "force orc orcs orc_x OrcX orcX"), [6, 15, 26])
        # spaces and hyphens are literal
        self.assertEqual(F("orc leader", "orc leader orc  leader Orc-leader"), [0])
        self.assertEqual(F("magic-warrior", "a magic-warrior b magic_warrior"), [2])
        self.assertEqual(F("Kanaan III", "Kanaan III Kanaan IIIx Kanaan II"), [0])

    def test_cjk(self):
        F = po.find_form
        # substrings, overlapping occurrences included
        self.assertEqual(F("魔神", "水魔神與魔神們"), [1, 4])
        self.assertEqual(F("火焰", "火焰火焰"), [0, 2])
        self.assertEqual(F("火焰", "fire火焰x"), [4])
        self.assertEqual(F("龍劍士", "龍劍"), [])

    def test_overlapping_self(self):
        self.assertEqual(po.find_form("aa", "aaa"), [])       # 'a' after the first match
        self.assertEqual(po.find_form("魔魔", "魔魔魔"), [0, 1])

    def test_words(self):
        W = po.words
        self.assertEqual(W("SwordMaster"), ["Sword", "Master"])
        self.assertEqual(W("DragonKnightL"), ["Dragon", "Knight", "L"])
        self.assertEqual(W("Archmage"), ["Archmage"])
        self.assertEqual(W("orc leader"), ["orc", "leader"])
        self.assertEqual(W("magic-warrior"), ["magic", "warrior"])
        self.assertEqual(W("Kanaan III"), ["Kanaan", "III"])
        self.assertEqual(W("HTTPServer"), ["HTTP", "Server"])
        self.assertIsNone(W("火焰"))

    def test_variants(self):
        V = po.find_variants
        # other case, other or no separator, at word boundaries
        self.assertEqual(V("orc leader", "orc_leader Orc-leader ORCLEADER orc leaders"),
                         [(0, 10), (11, 21), (22, 31)])
        self.assertEqual(V("Sky Key", "sky key, Sky-Key, SKY_KEY, skykeys"),
                         [(0, 7), (9, 16), (18, 25)])
        self.assertEqual(V("heal", "Heal HEAL_X fd2_heal heals healHP"),
                         [(0, 4), (5, 9), (16, 20), (27, 31)])
        self.assertEqual(V("火焰", "火焰"), [])

    def test_matcher_classes(self):
        m = po.Matcher(["Yuni", "yuni", "SwordMaster", "Sword", "火焰"],
                       {"Yuni": ["YUNI"], "yuni": ["YUNI"], "SwordMaster": ["SWORD_MASTER"],
                        "Sword": ["SPIRIT_PACT_SEAL"]})
        # one row per place: the exact writing wins, then the identifier, then the first form
        self.assertEqual(m.hits("Yuni yuni YUNI yUNI"),
                         [(0, "Yuni", "exact"), (5, "yuni", "exact"), (10, "Yuni", "ident"),
                          (15, "Yuni", "variant")])
        self.assertEqual(m.hits("SWORD_MASTER sword_master SwordMaster"),
                         [(0, "Sword", "variant"), (0, "SwordMaster", "ident"),
                          (13, "Sword", "variant"), (13, "SwordMaster", "variant"),
                          (26, "Sword", "exact"), (26, "SwordMaster", "exact")])
        self.assertEqual(m.hits("火焰 火焰"), [(0, "火焰", "exact"), (3, "火焰", "exact")])


FORMS = po.Matcher(["Sol", "Lan", "火焰"], {"Sol": ["SOL"]})


def hits(hs: list) -> list[tuple]:
    return [(h.form, h.match, h.where, h.kind, h.line, h.context) for h in hs]


class Scan(unittest.TestCase):
    def test_src(self):
        d = fresh("src")
        root = d / "src"
        l1 = '/* Sol */ int Sol; char *s = "Sol 火焰";'
        write(root / "a.c", l1 + "\r\n"
                            "// Lan \\\n"
                            "Sol continued\n"
                            "char c = 'L'; /* Lan */\n"
                            "int sol_count; /* SOL */\n")
        write(root / "sub" / "b.h", "#define Lan 1 // 火焰\n")
        write(root / "notes.txt", "Sol\n")
        write(root / "bad.c", b"\xff Sol\n")
        hs, errs = po.scan_src(FORMS, root, d)
        self.assertEqual(hits(hs), [
            ("Sol", "exact", "src/a.c:1:4", "comment", 1, l1),
            ("Sol", "exact", "src/a.c:1:15", "code", 1, l1),
            ("Sol", "exact", "src/a.c:1:31", "string", 1, l1),
            ("火焰", "exact", "src/a.c:1:35", "string", 1, l1),
            ("Lan", "exact", "src/a.c:2:4", "comment", 2, "// Lan \\"),
            # the // comment continues over the backslash-newline
            ("Sol", "exact", "src/a.c:3:1", "comment", 3, "Sol continued"),
            ("Lan", "exact", "src/a.c:4:18", "comment", 4, "char c = 'L'; /* Lan */"),
            ("Sol", "variant", "src/a.c:5:5", "code", 5, "int sol_count; /* SOL */"),
            ("Sol", "ident", "src/a.c:5:19", "comment", 5, "int sol_count; /* SOL */"),
            ("Sol", "exact", "src/notes.txt:1:1", "text", 1, "Sol"),
            ("Lan", "exact", "src/sub/b.h:1:9", "code", 1, "#define Lan 1 // 火焰"),
            ("火焰", "exact", "src/sub/b.h:1:18", "comment", 1, "#define Lan 1 // 火焰"),
        ])
        self.assertEqual(len(errs), 1)
        self.assertIn("src/bad.c", errs[0])

    def test_kb_files(self):
        d = fresh("kbfiles")
        for p in ["README.md", "x.txt", "assets/a.md", "assets/deep/b.md", "tools/t/_index.md",
                  "docs/adr/0001.md", "docs/agents/c.md", "docs/index.md", "legacy/l.md",
                  "workspace/w.md", ".scratch/s.md", "src/s.md", "assets/a.txt"]:
            write(d / p, "x\n")
        self.assertEqual([p.relative_to(d).as_posix() for p in po.kb_files(d)],
                         ["README.md", "assets/a.md", "assets/deep/b.md", "docs/adr/0001.md",
                          "docs/agents/c.md", "tools/t/_index.md"])

    def test_kb_masks_existing_column(self):
        d = fresh("kb")
        t = write(d / "assets" / "names.md", TABLE.replace("| 自訂拼寫 |\n| 0x01",
                                                           "| Sol 火焰 |\n| 0x01"))
        other = write(d / "chapters" / "c.md", "Sol met Lan.\r\n| Sol | src: Sol |\n")
        adr = write(d / "docs" / "adr" / "0001.md", "sol\n")
        hs, errs = po.scan_kb(FORMS, [t, other, adr], t, d)
        self.assertEqual(errs, [])
        row = "| 0x00 | 索爾 | `SOL` | src: Sol (uitab.c); KB: Lan (a.md, b.md) | Sol 火焰 |"
        self.assertEqual(hits(hs), [
            # the identifier column is searched; the existing-writing cell is not
            ("Sol", "ident", "assets/names.md:9:16", "md", 9, row),
            ("Sol", "exact", "assets/names.md:9:66", "md", 9, row),
            ("火焰", "exact", "assets/names.md:9:70", "md", 9, row),
            ("Sol", "exact", "chapters/c.md:1:1", "md", 1, "Sol met Lan."),
            ("Lan", "exact", "chapters/c.md:1:9", "md", 1, "Sol met Lan."),
            # another file's table with a src: cell is searched in full
            ("Sol", "exact", "chapters/c.md:2:3", "md", 2, "| Sol | src: Sol |"),
            ("Sol", "exact", "chapters/c.md:2:14", "md", 2, "| Sol | src: Sol |"),
            ("Sol", "variant", "docs/adr/0001.md:1:1", "adr", 1, "sol"),
        ])
        write(other, b"\xff\n")
        self.assertEqual(len(po.scan_kb(FORMS, [other], t, d)[1]), 1)

    def test_ghidra(self):
        texts = [("comment:PLATE", "00012345", "line one\n  Sol and Lan\r\n火焰"),
                 ("symbol:Function", "00010000", "fd2_Sol_x"),
                 ("local", "00010000 v", "SOL"),
                 ("field", "/fd2/t+0x4", "solar")]
        self.assertEqual(hits(po.scan_ghidra(FORMS, texts)), [
            ("Sol", "exact", "00012345", "comment:PLATE", 2, "Sol and Lan"),
            ("Lan", "exact", "00012345", "comment:PLATE", 2, "Sol and Lan"),
            ("火焰", "exact", "00012345", "comment:PLATE", 3, "火焰"),
            ("Sol", "exact", "00010000", "symbol:Function", 1, "fd2_Sol_x"),
            ("Sol", "ident", "00010000 v", "local", 1, "SOL"),
        ])


def read_tsv(p: Path) -> list[list[str]]:
    lines = p.read_text(encoding="utf-8").split("\n")
    assert lines[-1] == ""
    return [ln.split("\t") for ln in lines[:-1]]


class Report(unittest.TestCase):
    def test_small_run(self):
        d = fresh("small")
        t = write(d / "assets" / "names.md", TABLE)
        write(d / "src" / "a.c", "/* Sol\tLan */\n")
        kb = [write(d / "chapters" / "c.md", "Sol\n"), t]
        texts = write(d / "texts.tsv", "kind\twhere\ttext\ncomment:EOL\t00010000\tsee Lan\\nSol\n")
        out = d / "out"
        self.assertEqual(po.run(out, src=d / "src", kb=kb, names=t, texts=texts, rel_to=d), 0)
        sol = "角色 0x00 `SOL`"
        row = "| 0x00 | 索爾 | `SOL` | src: Sol (uitab.c); KB: Lan (a.md, b.md) | 自訂拼寫 |"
        self.assertEqual(read_tsv(out / "occurrences.tsv"), [
            po.OCC_COLS,
            ["Sol", "exact", sol, "src", "3", "src/a.c:1:4", "comment", "1", "/* Sol\\tLan */"],
            ["Lan", "exact", sol, "src", "3", "src/a.c:1:8", "comment", "1", "/* Sol\\tLan */"],
            ["Lan", "exact", sol, "ghidra", "3", "00010000", "comment:EOL", "1", "see Lan"],
            ["Sol", "exact", sol, "ghidra", "3", "00010000", "comment:EOL", "2", "Sol"],
            ["Sol", "exact", sol, "kb", "4", "chapters/c.md:1:1", "md", "1", "Sol"],
            ["Sol", "ident", sol, "kb", "4", "assets/names.md:9:16", "md", "9", row],
        ])
        self.assertEqual(read_tsv(out / "forms.tsv"), [
            ["form", "entries", "src", "ghidra", "kb", "exact", "ident", "variant"],
            ["Sol", sol, "1", "1", "2", "3", "1", "0"],
            ["Lan", sol, "1", "1", "0", "2", "0", "0"],
            ["Bei Shan Dao", "地名與組織 北山道 `NORTH_MOUNTAIN_ROAD`", "0", "0", "0", "0", "0", "0"],
        ])
        # a form owned by two rows lists both
        write(t, TABLE.replace("src: Bei Shan Dao", "KB: Lan"))
        po.run(out, src=d / "src", kb=kb, names=t, texts=texts, rel_to=d)
        self.assertEqual(read_tsv(out / "forms.tsv")[2],
                         ["Lan", sol + "; 地名與組織 北山道 `NORTH_MOUNTAIN_ROAD`",
                          "1", "1", "0", "2", "0", "0"])
        # an unreadable file fails the run; output outside workspace/ raises
        write(d / "src" / "b.c", "/* x */".encode("utf-16"))
        self.assertEqual(po.run(out, src=d / "src", kb=kb, names=t, texts=texts, rel_to=d), 1)
        with self.assertRaises(ValueError):
            po.run(po.REPO / "ghidra_snapshot", src=d / "src", kb=kb, names=t, texts=texts)
        # a malformed existing cell raises
        write(t, TABLE.replace("src: Bei Shan Dao (chtab2.c)", "src: Bei (x"))
        with self.assertRaises(ValueError):
            po.run(out, src=d / "src", kb=kb, names=t, texts=texts, rel_to=d)


# ---------------------------------------------------------------------------------------------
# An independent implementation of the matching rule, for the cross-checks on the real repo:
# each writing becomes one lookaround regex over a whole file (case-sensitive boundary tests
# scoped inside a case-insensitive variant pattern), lines and columns are found by counting
# newlines, and the words of a writing are found by inserting spaces at case steps.

W = "[A-Za-z0-9]"
PRE = f"(?-i:(?<!{W})|(?<=[a-z0-9])(?=[A-Z]))"
POST = f"(?-i:(?!{W})|(?<=[a-z0-9])(?=[A-Z]))"


def independent_patterns(form: str) -> tuple[re.Pattern, re.Pattern | None]:
    """(exact, variant) patterns; the variant one is None for a writing with other characters."""
    pre = PRE if re.match(W, form) else ""
    post = POST if re.search(W + "$", form) else ""
    exact = re.compile(pre + "(?=(" + re.escape(form) + post + "))")
    if not re.fullmatch(r"[A-Za-z0-9 _-]+", form):
        return exact, None
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=[0-9])"
                    r"|(?<=[0-9])(?=[A-Za-z])", " ", form)
    ws = [w for w in re.split(r"[ _-]+", spaced) if w]
    return exact, re.compile(PRE + "(?=(" + "[ _-]?".join(map(re.escape, ws)) + POST + "))", re.I)


def independent_hits(forms: list[str], idents: dict[str, set[str]], text: str) -> collections.Counter:
    """(line, 1-based column, form, class) over a whole text, one per place (start, end): the
    exact writing first, then an identifier of the writing's rows, then the first writing."""
    cands = collections.defaultdict(list)
    for n, f in enumerate(forms):
        exact, variant = independent_patterns(f)
        for m in exact.finditer(text):
            cands[(m.start(), m.end(1))].append((0, n, "exact"))
        for m in (variant.finditer(text) if variant else ()):
            ident = m.group(1) in idents.get(f, ())
            cands[(m.start(), m.end(1))].append((1, n, "ident") if ident else (2, n, "variant"))
    out = collections.Counter()
    for (s, _), cs in cands.items():
        _, n, cls = min(cs)
        line = text.count("\n", 0, s) + 1
        out[(line, s - (text.rfind("\n", 0, s) + 1) + 1, forms[n], cls)] += 1
    return out


class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = TEST / "live"
        cls.table = write(TEST / "live_names.md", LIVE_TABLE)
        cls.entries = po.load_entries(cls.table)
        # the default knowledge-base files, and the table itself as in the real run
        kb_files = po.kb_files
        with mock.patch.object(po, "kb_files", lambda repo: [*kb_files(repo), cls.table]):
            cls.status = po.run(cls.out, names=cls.table)
        cls.rows = read_tsv(cls.out / "occurrences.tsv")
        cls.forms = [r[0] for r in read_tsv(cls.out / "forms.tsv")[1:]]
        cls.idents = collections.defaultdict(set)
        for e in cls.entries:
            for f in po.forms_of(po.parse_existing(e.existing)):
                cls.idents[f].add(e.ident)
        cls.texts = ec.read_texts(cls.out / "ghidra" / "texts.tsv")

    def by_file(self, side: str) -> dict[str, collections.Counter]:
        out = collections.defaultdict(collections.Counter)
        for r in self.rows[1:]:
            if r[3] == side:
                path, line, col = r[5].rsplit(":", 2)
                out[path][(int(line), int(col), r[0], r[1])] += 1
        return out

    def search(self, text: str) -> collections.Counter:
        return independent_hits(self.forms, self.idents, text)

    def test_format_and_forms(self):
        self.assertEqual(self.status, 0)
        self.assertEqual(self.rows[0], po.OCC_COLS)
        self.assertTrue(all(len(r) == len(po.OCC_COLS) for r in self.rows))
        self.assertTrue(all(r[4] == {"src": "3", "ghidra": "3", "kb": "4"}[r[3]] for r in self.rows[1:]))
        self.assertLessEqual({r[1] for r in self.rows[1:]}, {"exact", "ident", "variant"})
        cells = [e.existing for e in self.entries]
        self.assertTrue(cells)
        self.assertEqual(set(self.forms), {f for c in cells for f in po.forms_of(po.parse_existing(c))})
        counts = collections.Counter((r[0], r[3]) for r in self.rows[1:])
        counts.update((r[0], r[1]) for r in self.rows[1:])
        forms = read_tsv(self.out / "forms.tsv")
        self.assertEqual(forms[0], ["form", "entries", "src", "ghidra", "kb", "exact", "ident", "variant"])
        for r in forms[1:]:
            self.assertEqual(r[2:], [str(counts[(r[0], c)]) for c in forms[0][2:]])

    def test_known_occurrences(self):
        """Every writing of the table is found in each file that its cell names, and the run has
        places of every class on every side."""
        found = {(r[0], r[5].rsplit(":", 2)[0]) for r in self.rows[1:] if r[3] != "ghidra"}
        for e in self.entries:
            for part in po.parse_existing(e.existing):
                for path in part.loc.split(", "):
                    for form in part.forms:
                        with self.subTest(form=form, path=path):
                            self.assertIn((form, path), found)
        self.assertEqual({(r[3], r[1]) for r in self.rows[1:]},
                         {(side, cls) for side in po.SIDES for cls in po.MATCH_CLASSES})
        kinds = collections.defaultdict(set)
        for r in self.rows[1:]:
            kinds[r[3]].add(r[6])
        self.assertLessEqual({"comment", "code", "string"}, kinds["src"])
        self.assertLessEqual({"comment:PLATE", "symbol:Function"}, kinds["ghidra"])
        self.assertEqual(kinds["kb"], {"md", "adr"})

    def test_real_table_writings_are_still_there(self):
        """Every cell of the real table is a writing still to be corrected, so the sides it names
        have it. Nothing to check when no cell is filled in."""
        entries = po.load_entries()
        own = po.owners(entries)
        m = po.Matcher(list(own), {f: [e.ident for e in es] for f, es in own.items()})
        found = {(h.form, h.side) for h in po.scan_src(m)[0] + po.scan_kb(m, po.kb_files())[0]}
        for e in entries:
            for source, side in (("src:", "src"), ("KB:", "kb")):
                if source in e.existing:
                    with self.subTest(existing=e.existing):
                        self.assertTrue(any((f, side) in found for f in po.forms_of(po.parse_existing(e.existing))))

    def test_src_matches_independent_search(self):
        mine = self.by_file("src")
        self.assertTrue(mine)
        kinds = {(r[5], r[0]): r[6] for r in self.rows[1:] if r[3] == "src"}
        files = sorted(x for x in po.SRC.rglob("*") if x.is_file())
        self.assertGreater(len(files), 60)
        for p in files:
            rel = p.relative_to(po.REPO).as_posix()
            text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            want = self.search(text)
            with self.subTest(file=rel):
                self.assertEqual(mine.get(rel, collections.Counter()), want)
                # the C region of each place, by english_check's independent regex lexer
                if p.suffix in (".c", ".h"):
                    spans = [(m.start(), m.end(), m.lastgroup) for m in ec_test().REGION.finditer(text)]
                    starts = [0] + [m.end() for m in re.finditer("\n", text)]
                    for line, col, form, _ in want:
                        off = starts[line - 1] + col - 1
                        kind = next((k for a, b, k in spans if a <= off < b), "code")
                        self.assertEqual(kinds[(f"{rel}:{line}:{col}", form)], kind)

    def test_kb_matches_independent_search(self):
        mine = self.by_file("kb")
        self.assertTrue(mine)
        kinds = {r[6] for r in self.rows[1:] if r[3] == "kb" and r[5].startswith("docs/adr/")}
        self.assertEqual(kinds, {"adr"})
        files = sorted({p for p in po.REPO.glob("*.md")}
                       | {p for d in po.KB_DIRS for p in (po.REPO / d).rglob("*.md")}
                       | {self.table})
        self.assertEqual(set(mine) - {p.relative_to(po.REPO).as_posix() for p in files}, set())
        table = self.table.relative_to(po.REPO).as_posix()
        for p in files:
            rel = p.relative_to(po.REPO).as_posix()
            text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            want = self.search(text)
            if rel == table:
                # drop the places inside the existing-writing cells, found by the cell text itself
                lines = text.split("\n")
                for e in self.entries:
                    a = lines[e.line - 1].index("| " + e.existing + " |") + 2
                    inside = [k for k in want if k[0] == e.line and a < k[1] <= a + len(e.existing)]
                    self.assertTrue(inside)
                    for k in inside:
                        del want[k]
                self.assertTrue(want)  # the other columns are searched
            with self.subTest(file=rel):
                self.assertEqual(mine.get(rel, collections.Counter()), want)
        self.assertIn(table, [p.relative_to(po.REPO).as_posix() for p in files])

    def test_ghidra_matches_texts_and_snapshot(self):
        mine = collections.Counter((r[6], r[5], r[7], r[0], r[1]) for r in self.rows[1:] if r[3] == "ghidra")
        want = collections.Counter()
        for kind, where, text in self.texts:
            for (line, _, f, c), n in self.search(text.replace("\r\n", "\n")).items():
                want[(kind, where, str(line), f, c)] += n
        self.assertEqual(mine, want)
        # comments against the committed snapshot
        snap = collections.Counter()
        for (addr, typ), text in ec_test().snapshot_comments().items():
            for (line, _, f, c), n in self.search(text).items():
                snap[(f"comment:{typ}", addr, str(line), f, c)] += n
        self.assertTrue(snap)
        self.assertEqual(collections.Counter({k: v for k, v in mine.items() if k[0].startswith("comment:")}), snap)
        # function names against the committed snapshot
        names = {}
        for ln in (SNAP / "functions.txt").read_text(encoding="utf-8").split("\n"):
            m = re.match(r"([0-9a-f]{8}) \|.* (\w+)\(", ln)
            if m:
                names[m.group(1)] = m.group(2)
        snap_f = collections.Counter()
        for addr, name in names.items():
            for (_, _, f, c), n in self.search(name).items():
                snap_f[("symbol:Function", addr, "1", f, c)] += n
        self.assertEqual(collections.Counter({k: v for k, v in mine.items() if k[0] == "symbol:Function"}), snap_f)
        self.assertTrue(snap_f)


def ec_test():
    """english_check's test module: its snapshot reader and independent C lexer."""
    sys.path.insert(0, str(po.REPO / "tools" / "english_check"))
    import test_english_check
    return test_english_check


ec = po.ec


if __name__ == "__main__":
    shutil.rmtree(TEST, ignore_errors=True)
    unittest.main(verbosity=2)
