"""Tests of the growth page data, against the real FD2.LE and game files (Ghidra has FD2.LE open).

    python tools/growth_table/test_growth_table.py [-k NAME]

Most expected values come from the strategy guide transcribed in .claude/skills/fd2-knowledge/data/: its
growth table is a dump of FD2.EXE, its stats at each level are the guide's own figures. Where the guide is
wrong the expected value was judged by FD2.LE and the asm; each such place says so. Races, promotion items
and a few base values come from assets/.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page  # noqa: E402
import gen_growth  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
GUIDE = REPO / ".claude" / "skills" / "fd2-knowledge" / "data"


def guide_growth() -> list[tuple[str, list[int]]]:
    """characters_growth.md: (character, the 11 bytes) in the order of the forms; the name is dashes
    where no character has the form."""
    rows = re.findall(r"^[0-9A-F]{5} (\S+) .*?((?:[0-9A-F]{2} ){10}[0-9A-F]{2})$",
                      (GUIDE / "characters_growth.md").read_text(encoding="utf-8"), re.M)
    return [(name, [int(x, 16) for x in raw.split()]) for name, raw in rows]


# Characters the guide spells differently from the name table: assets/names.md.
GUIDE_NAMES = {"賽可邦勒": "塞可邦勒", "達可賽": "達克塞", "達克賽": "達克塞", "亞奇梅吉": "亞齊梅吉"}


def guide_name(name: str) -> str:
    return GUIDE_NAMES.get(name, name)


def guide_jobs() -> dict[str, list[list[str]]]:
    """First table of characters_ranks.md: character -> its jobs in order, each with the cells
    AP, DP, DX, HP, MP and MV. A bracket joins the jobs of one character; its name is on any line of it."""
    text = (GUIDE / "characters_ranks.md").read_text(encoding="utf-8")
    table = text[text.index("各人物職業升級屬性最大增值"):text.index("各人物職業滿級屬性")]
    out, name, jobs = {}, "", []
    for who, tree, cells in re.findall(r"^([^\s─┌└├┬┼]*) *([─┌└├┬┼]+) (\S.*)$", table, re.M):
        name = who or name
        jobs.append(cells.split()[:7])
        if tree[-1] == "─" and (tree[0] == "└" or not set(tree) - {"─"}):
            out[guide_name(name)] = jobs
            name, jobs = "", []
    return out


STATS = ("ap", "dp", "dx", "hp", "mp")


# What the guide has wrong, each judged by the base entry in FD2.LE and the code that adds it to the stats
# (fd2_init_runtime_char_for_battle, 0x10E69-0x10EB9). Its author started from these stats, so all later
# rows of the character are off by the same amount.
GUIDE_ERRORS = {
    ("希爾法", "ap"): 100,       # 0x61FF3: 50, so 50 + 6 * 8 = 98; the guide says 198
    ("謝多", "dx"): -27,         # 0x6200F: 50, so 50 + 3 * 7 = 71; the guide says 44
    ("巴拿羅西亞", "dp"): 30,    # 0x6203D: 130, so 130 + 9 * 5 = 175; the guide says 205
}
# The guide first lists 米亞斯多德 at level 18, as a guest in chapter 12, and counts his growth from there. But
# fd2_chapter_12_end writes the units on the field back (0x2388B) before he joins (0x23892), so he has the
# level of his base entry, 21: three level-ups fewer are left to chance.
MIASTOD_JOINS = (21, {"ap": 147, "dp": 105, "dx": 56, "hp": 245, "mp": 0})
# 3 * (largest - smallest gain); the largest gain of the modified FD2.EXE is one more
MIASTOD_CHANCE = {"m": {"ap": 9, "dp": 6, "dx": 0, "hp": 9, "mp": 0},
                  "M": {"ap": 12, "dp": 9, "dx": 3, "hp": 12, "mp": 0}}


def judged(name: str, level: int, which: str, stats: dict[str, float]) -> tuple[int, dict[str, float]]:
    """Level and stats of a row of the guide with its errors corrected."""
    if name == "米亞斯多德":
        if level == 18:
            return MIASTOD_JOINS
        share = 1 if which else 0.5
        return level, {s: v - share * MIASTOD_CHANCE[which or "m"][s] for s, v in stats.items()}
    if (name, level, which) == ("渥德", 99, ""):
        stats["ap"] = 914.5         # 400 + 49 * (8 + 13) / 2; the guide dropped the half
    if (name, which) == ("哈瓦特", "M"):
        stats["dx"] -= 17           # his 17 rolls as 戰士 are fixed at 1, also in the modified FD2.EXE (0x1E546-0x1E558)
    return level, {s: v - GUIDE_ERRORS.get((name, s), 0) for s, v in stats.items()}


def guide_stats() -> list[tuple[str, str, int, str, dict[str, float]]]:
    """Second table of characters_ranks.md: (character, job, level, which, stats). which is "" for the
    average of the smallest and largest growth (and for the first row of a character, the stats it first
    appears with), "m" for the largest growth, "M" for the largest growth of the modified FD2.EXE."""
    text = (GUIDE / "characters_ranks.md").read_text(encoding="utf-8")
    table = text[text.index("各人物職業滿級屬性"):text.index("*** 加裝備攻擊力排名")]
    out, name = [], ""
    for who, job, level, which, cells in re.findall(
            r"^(\S*) +([^\s\d]+) +(\d+)(?:\((\w)\))? +((?:[\d.]+ *){5})$", table, re.M):
        name = guide_name(who) if who else name
        at, stats = judged(name, int(level), which, dict(zip(STATS, map(float, cells.split()))))
        out.append((name, {"祭司": "祭師"}.get(job, job), at, which, stats))
    return out


def guide_joins() -> dict[str, tuple[int, dict[str, float]]]:
    """Character -> level and stats it joins with: the last row that is not one of a pair of average and
    largest growth. 哈瓦特 has two: a guest at level 3 in chapter 1, a member at level 23 in chapter 13."""
    rows = guide_stats()
    largest = {(name, job, level) for name, job, level, which, _ in rows if which == "m"}
    return {name: (level, stats) for name, job, level, which, stats in rows
            if not which and (name, job, level) not in largest}


def races() -> dict[str, str]:
    """Character -> race, from the table of assets/races.md."""
    text = (REPO / "assets" / "races.md").read_text(encoding="utf-8")
    return {name: race for race, names in re.findall(r"^\| 0x\w\w \| (\S+) \| `\w+` \| ([^|（]+) \|", text, re.M)
            for name in names.split("、")}


def guide_rankings() -> list[tuple[str, str, str, int]]:
    """The rankings without equipment, of HP and DX: (stat, character, job or "", average at the level cap)."""
    text = (GUIDE / "characters_ranks.md").read_text(encoding="utf-8")
    out = []
    for stat in ("HP", "DX"):
        table = re.search(rf"平均{stat}\n-+\n((?:.*\d\n)+)", text).group(1)
        out += [(stat.lower(), guide_name(name), {"祭司": "祭師"}.get(job, job), int(value)) for name, job, value in
                re.findall(r"^ *\d+ +([^\s（]+)(?:（(\S+)）)? +(\d+)$", table, re.M)]
    corrected = {("hp", "米亞斯多德"): 1025,                               # the same errors as in guide_stats
                 ("dx", "謝多"): 176 - GUIDE_ERRORS["謝多", "dx"]}
    return [(stat, name, job, corrected.get((stat, name), value)) for stat, name, job, value in out]


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chars = gen_growth.load().characters

    def test_every_form_grows_as_the_guide_says(self):
        guide = guide_growth()
        seen = {}
        for c in self.chars:
            for f in c.forms:
                raw = guide[f.form_id][1]
                want = {s: (raw[2 * k], max(raw[2 * k], raw[2 * k + 1] - 1))
                        for k, s in enumerate(("ap", "dp", "dx", "hp", "mp"))}
                with self.subTest(form=f.form_id):
                    self.assertEqual((f.gains, f.spell_learning_idx), (want, raw[10]))
                seen[f.form_id] = c.char_id
        self.assertEqual(sorted(seen), [i for i, (name, _) in enumerate(guide) if not name.startswith("-")])

    def test_characters_and_jobs_have_the_names_of_the_guide(self):
        self.assertEqual({c.name: [f.job_name for f in c.forms] for c in self.chars},
                         {name: [j[0] for j in jobs] for name, jobs in guide_jobs().items()})

    def test_move_range_is_the_guide_s(self):
        self.assertEqual({(c.name, f.job_name): f.move_range for c in self.chars for f in c.forms},
                         {(name, j[0]): int(j[6]) for name, jobs in guide_jobs().items() for j in jobs})

    def test_gains_are_the_guide_s(self):
        """First table: the largest gain, and the smallest in brackets when it differs."""
        listed = {(name, j[0]): [tuple(map(int, re.findall(r"\d+", cell)))[::-1] for cell in j[1:6]]
                  for name, jobs in guide_jobs().items() for j in jobs}
        self.assertEqual({(c.name, f.job_name): [tuple(sorted(set(f.gains[s]))) for s in STATS]
                          for c in self.chars for f in c.forms}, listed)

    def test_join_level_is_the_guide_s(self):
        self.assertEqual({c.name: c.join_level for c in self.chars},
                         {name: level for name, (level, _) in guide_joins().items()})

    def test_stats_a_character_joins_with(self):
        for c in self.chars:
            level, stats = guide_joins()[c.name]
            row = c.forms[0].rows[0]
            with self.subTest(c.name):
                self.assertEqual((row.level, row.low, row.high), (level, stats, stats))

    def test_stats_at_the_level_cap(self):
        """The largest stats, and the average: the mean of the smallest and largest."""
        got = {(c.name, f.job_name, r.level): r for c in self.chars for f in c.forms for r in f.rows}
        checked = set()
        for name, job, level, which, stats in guide_stats():
            if level < 40 or which == "M" or guide_joins()[name][0] == level:
                continue
            with self.subTest(character=name, job=job, level=level, which=which):
                row = got.get((name, job, level))
                self.assertIsNotNone(row)
                self.assertEqual({s: row.high[s] if which else (row.low[s] + row.high[s]) / 2 for s in STATS},
                                 stats)
                checked.add((name, job))
        self.assertEqual(checked, {(c.name, f.job_name) for c in self.chars for f in c.forms})

    def test_modified_executable_differs_by_one_per_roll(self):
        """The rows "M": the FD2.EXE that always gives the largest gain gives one more than the original in
        every roll that is not fixed. The page keeps the original."""
        listed = {(name, job, level): stats for name, job, level, which, stats in guide_stats() if which == "M"}
        growth = guide_growth()

        def rolls(form, count):
            raw = growth[form.form_id][1]
            return {s: count * (raw[2 * k] != raw[2 * k + 1]) for k, s in enumerate(STATS)}

        for c in self.chars:
            before = rolls(c.forms[0], len(c.forms[0].rows) - 1)
            for f in c.forms:
                after = rolls(f, len(f.rows) if f is not c.forms[0] else 0)
                last = f.rows[-1]
                with self.subTest(character=c.name, job=f.job_name):
                    self.assertEqual({s: last.high[s] + before[s] + after[s] for s in STATS},
                                     listed[c.name, f.job_name, last.level])

    def test_rankings_of_the_average_hp_and_dx(self):
        average = {(c.name, f.job_name, s): (f.rows[-1].low[s] + f.rows[-1].high[s]) / 2
                   for c in self.chars for f in c.forms[len(c.forms) > 1:] for s in STATS}
        ranked = set()
        for stat, name, job, value in guide_rankings():
            jobs = [job] if job else [j for n, j, s in average if (n, s) == (name, stat)]
            with self.subTest(stat=stat, character=name, job=job):
                self.assertIn(value, {int(average[name, j, stat] + 0.5) for j in jobs})
            ranked |= {(stat, name)}
        self.assertEqual(ranked, {(s, c.name) for s in ("hp", "dx") for c in self.chars})

    def test_promotions_need_the_item_the_guide_names(self):
        """The headings of the promotion advice in characters_ranks.md, and assets/jobs.md."""
        items = {"英雄": "勇者徽章", "龍騎士": "飛龍卵", "聖者": "聖者之戒", "召喚師": "精靈契印",
                 "魔戰士": "白金徽章", "神射手": "心眼之書", "武聖": "領悟之書"}
        for c in self.chars:
            self.assertIsNone(c.forms[0].key_item)
            for f in c.forms[1:]:
                with self.subTest(character=c.name, job=f.job_name):
                    self.assertEqual(f.key_item, items.get(f.job_name))

    def test_races(self):
        self.assertEqual({c.name: c.race_name for c in self.chars}, races())


class Page(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.page = Path(tmp.name) / "page.html"

    def data(self) -> dict:
        html = self.page.read_text(encoding="utf-8")
        return json.loads(re.search(r'<script id="growthData"[^>]*>(.*?)</script>', html, re.S).group(1))

    def test_the_page_holds_the_parameters_of_every_character(self):
        self.assertEqual(build_page.main(["--out", str(self.page)]), 0)
        chars = {c["name"]: c for c in self.data()["chars"]}
        self.assertEqual(len(chars), 32)
        # 洛娜: level 12 and growth as in the guide, base values as in assets/characters.md
        self.assertEqual(chars["洛娜"], {
            "id": 5, "name": "洛娜", "race": "人類", "base_job": "騎士", "join": 12, "cap": 40,
            "base": {"hp": 72, "mp": 0, "ap": 0, "dp": 0, "dx": 0}, "base_mv": 7, "promotable": True, "buggy": [],
            "segments": [
                {"kind": "base", "form": 0x05, "job_name": "騎士", "item_name": None, "mv_bonus": 0, "mv": 7,
                 "from": 12, "to": 40, "spell_idx": 255,
                 "growth": {"hp": [6, 7], "mp": [0, 0], "ap": [6, 7], "dp": [5, 6], "dx": [2, 2]}},
                {"kind": "promotion", "form": 0x25, "job_name": "聖騎士", "item_name": None, "mv_bonus": 1, "mv": 8,
                 "from": 1, "to": 40, "spell_idx": 255,
                 "growth": {"hp": [11, 14], "mp": [0, 0], "ap": [9, 12], "dp": [8, 9], "dx": [2, 3]}},
                {"kind": "promotion", "form": 0x37, "job_name": "龍騎士", "item_name": "飛龍卵", "mv_bonus": 2,
                 "mv": 9, "from": 1, "to": 40, "spell_idx": 255,
                 "growth": {"hp": [11, 14], "mp": [0, 0], "ap": [9, 13], "dp": [8, 9], "dx": [2, 3]}}]})
        self.assertEqual(chars["凱拉斯"]["buggy"], [{"job_name": "聖戰士"}])
        self.assertFalse(chars["凱拉斯"]["promotable"])

    def test_the_parameters_of_the_page_give_the_stats_of_the_guide(self):
        """What the page holds is enough to reach the guide's stats: spawn stats, then one gain per level-up; a
        promotion adds one gain at once and starts at level 1. The page's own JavaScript is not run here:
        verify_js_browser.js compares it."""
        build_page.main(["--out", str(self.page)])
        got = {}
        for c in self.data()["chars"]:
            first, *promotions = c["segments"]
            joined = {s: c["base"][s] + first["growth"][s][0] * (c["join"] - (s in ("hp", "mp"))) for s in STATS}
            got[c["name"], first["job_name"], c["join"]] = joined, joined
            low, high = ({s: joined[s] + first["growth"][s][k] * (c["cap"] - c["join"]) for s in STATS}
                         for k in (0, 1))
            got[c["name"], first["job_name"], c["cap"]] = low, high
            for p in promotions:
                got[c["name"], p["job_name"], p["to"]] = tuple(
                    {s: start[s] + p["growth"][s][k] * p["to"] for s in STATS} for k, start in enumerate((low, high)))
        joins = {(name, level) for name, (level, _) in guide_joins().items()}
        listed = [r for r in guide_stats() if r[3] != "M" and (r[2] in (40, 99) or (r[0], r[2]) in joins)
                  and (r[0], r[2]) not in (("蓋亞", 40), ("渥德", 40))]
        self.assertEqual({r[:3] for r in listed}, set(got))
        for name, job, level, which, stats in listed:
            low, high = got[name, job, level]
            with self.subTest(character=name, job=job, level=level, which=which):
                self.assertEqual({s: high[s] if which else (low[s] + high[s]) / 2 for s in STATS}, stats)

    def test_check_tells_whether_the_page_is_up_to_date(self):
        build_page.main(["--out", str(self.page)])
        fresh = self.page.read_bytes()
        crlf = fresh.replace(b"\n", b"\r\n")            # as git checks it out on Windows
        for content, want in ((fresh, 0), (crlf, 0), (fresh.replace(b'"join": 12', b'"join": 8'), 1)):
            self.page.write_bytes(content)
            self.assertEqual(build_page.main(["--check", "--out", str(self.page)]), want)
            self.assertEqual(self.page.read_bytes(), content)
        self.page.unlink()
        self.assertEqual(build_page.main(["--check", "--out", str(self.page)]), 1)

    def test_addresses_on_the_page_come_from_ghidra(self):
        self.assertEqual(re.findall(r"0x[0-9A-Fa-f]{5}", build_page.TEMPLATE.read_text(encoding="utf-8")), [])
        build_page.main(["--out", str(self.page)])
        # the addresses in assets/tables/character_base.md and character_growth.md
        self.assertEqual(re.findall(r"0x[0-9A-Fa-f]{5}", self.page.read_text(encoding="utf-8")),
                         ["0x61DA1", "0x620A1"])


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    unittest.main()
