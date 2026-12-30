"""Tests of the growth page as the reader sees it: opened in a headless browser, read from the screen and
worked through its controls (Ghidra has FD2.LE open).

    python tools/growth_table/test_page.py [-k NAME]

Needs `pip install playwright`; it drives the installed Chrome, or Edge, with a temporary profile. The stats
at every level are compared with gen_growth, which test_growth_table.py checks against the strategy guide.
"""
from __future__ import annotations

import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import Error, Page, expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page  # noqa: E402
import gen_growth  # noqa: E402

WIDE, PHONE = (1512, 900), (390, 844)
STATS = gen_growth.PAGE_STATS


def launch(chromium, *args: str):
    for channel in ("chrome", "msedge"):
        try:
            return chromium.launch(channel=channel, args=args)
        except Error as e:
            missing = e
    raise missing


def setUpModule():
    global BROWSER, URL, CHARS
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    path = Path(tmp.name) / "page.html"
    build_page.main(["--out", str(path)])
    URL = path.as_uri()
    CHARS = {c.name: c for c in gen_growth.load().characters}
    playwright = sync_playwright().start()
    unittest.addModuleCleanup(playwright.stop)
    BROWSER = launch(playwright.chromium)
    unittest.addModuleCleanup(BROWSER.close)


class Case(unittest.TestCase):
    def open(self, tab: str = "", size: tuple[int, int] = WIDE, **options) -> Page:
        """The page in a browser that has never seen it. A test fails when the page reports an error or asks
        for another file."""
        width, height = size
        context = BROWSER.new_context(viewport={"width": width, "height": height}, **options)
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(5000)
        faults: list[str] = []
        page.on("pageerror", lambda e: faults.append(str(e)))
        page.on("console", lambda m: faults.append(m.text) if m.type in ("error", "warning") else None)
        page.on("request", lambda r: None if r.url.startswith(URL) else faults.append(r.url))
        self.addCleanup(lambda: self.assertEqual(faults, []))
        page.goto(URL + (f"#{tab}" if tab else ""))
        return page


class Document(Case):
    def test_the_file_is_a_complete_html_document(self):
        html = self.open().content()
        page = self.open()
        self.assertEqual(page.evaluate("document.compatMode"), "CSS1Compat")
        self.assertTrue(html.startswith("<!DOCTYPE html>"), html[:80])
        self.assertEqual(page.locator("html").get_attribute("lang"), "zh-Hant")
        self.assertEqual(page.title(), "炎龍騎士團 2 · 角色成長數值表")
        self.assertIn("炎龍騎士團 2", page.locator('meta[name="description"]').get_attribute("content"))


def cells(rows) -> list[list[str]]:
    """Rows of gen_growth as the page writes them."""
    return [[str(r.low[s]) if r.low[s] == r.high[s] else f"{r.low[s]}–{r.high[s]}" for s in STATS] for r in rows]


# For every character and job, all of a character at once on the page: [character and heading, the level table
# without the rows on the promotion]
READ_LEVEL_TABLES = """() => {
  const out = [];
  for (let i = 0; i < document.querySelectorAll("#roster button").length; i++) {
    document.querySelectorAll("#roster button")[i].click();
    const name = document.querySelector("#dpanel h2").textContent;
    for (const job of document.querySelectorAll(".job")) if (job.checkVisibility())
      out.push([name + " " + job.querySelector("h4").textContent, [...job.querySelectorAll("tbody tr:not(.promo)")]
        .map(tr => [...tr.cells].slice(0, 6).map(td => td.textContent))]);
  }
  return out;
}"""


def builds(promote_at: int):
    """(character, promotion or None, the levels in its first job, those after the promotion) for every way to
    play a character promoted at promote_at, or when it joins if that is later."""
    for c in CHARS.values():
        basic, *promoted = c.forms
        at = max(promote_at, c.join_level)
        for f in promoted or [None]:
            yield (c, f, [r for r in basic.rows if f is None or r.level <= at], c.promoted_at(f, at) if f else ())


def level_tables(promote_at: int = 40) -> dict[str, list]:
    """What READ_LEVEL_TABLES should find when characters are promoted at promote_at, or when they join."""
    out = {}
    for c, f, _, after in builds(promote_at):
        basic = c.forms[0]                                              # to its last level, whenever it is left
        out[f"{c.name} {basic.job_name}"] = [[f"{basic.job_name} {r.level}", *x]
                                             for r, x in zip(basic.rows, cells(basic.rows))]
        if f:
            out[f"{c.name} 轉職為{f.job_name}"] = [[f"{f.job_name} {r.level}", *x] for r, x in zip(after, cells(after))]
    return out


def show(page: Page, name: str, promoted: int = 40):
    """The details of a character, promoted at level `promoted`."""
    page.get_by_role("tab", name="角色明細").click()
    promote_at(page, promoted)
    page.locator("#roster button", has_text=name).click()


def level_table(page: Page, name: str):
    """The level table under the heading `name`."""
    return page.locator(".job", has=page.get_by_role("heading", name=name, exact=True)).locator("table.levels")


def learned(page: Page, name: str) -> dict[str, str]:
    """Level -> text of the column 「學會的法術」 of the level table `name`, where there is any."""
    table = level_table(page, name)
    head = table.locator("thead th").all_text_contents()
    rows = table.locator("tbody tr:not(.promo)").evaluate_all(
        "trs => trs.map(tr => [...tr.cells].map(td => td.textContent))")
    k = head.index("學會的法術")
    return {r[0]: r[k] for r in rows if r[k]}


def pick(page: Page, *builds: str):
    """Compare exactly these builds, each given as "character job"."""
    page.get_by_role("tab", name="成長曲線比較").click()
    page.get_by_role("button", name="清除所有選擇").click()
    for build in builds:
        choice(page, build).click()


def choice(page: Page, build: str):
    name, job = build.split()
    return page.locator("#pickgrid .cgroup", has_text=name).locator(".pick", has_text=job)


def hover(page: Page, chart, x: int) -> str:
    """The text that appears over the chart (its box) at the level x of the horizontal axis."""
    chart.scroll_into_view_if_needed()              # choosing a build far down the menu scrolls the chart away
    (first, x0), *_, (last, x1) = chart.locator("svg .xtick").evaluate_all(
        "ts => ts.map(t => { const r = t.getBoundingClientRect(); return [+t.textContent, r.left + r.width / 2]; })")
    box = chart.locator("svg").bounding_box()
    page.mouse.move(x0 + (x - first) / (last - first) * (x1 - x0), box["y"] + box["height"] / 2)
    expect(chart.locator(".tip")).to_have_css("opacity", "1")
    return chart.locator(".tip").inner_text()


def promote_at(page: Page, level: int):
    page.get_by_label("轉職時的等級").fill(str(level))


class Detail(Case):
    def check_level_tables(self, page: Page, promote_at: int):
        tables, want = page.evaluate(READ_LEVEL_TABLES), level_tables(promote_at)
        shown = dict(tables)
        self.assertEqual(sorted(who for who, _ in tables), sorted(want))
        for who in want:
            with self.subTest(who, promote_at=promote_at):
                self.assertEqual(len(shown[who]), len(want[who]))
                self.assertEqual([(a, b) for a, b in zip(shown[who], want[who]) if a != b][:3], [])

    def test_every_level_of_every_character_and_promotion(self):
        page = self.open()
        page.get_by_role("tab", name="角色明細").click()
        self.check_level_tables(page, 40)

    def test_every_level_when_promoted_earlier(self):
        """At each level the slider offers. 哈瓦特 joins at level 23, so he can not be promoted at 20."""
        page = self.open()
        page.get_by_role("tab", name="角色明細").click()
        slider = page.get_by_label("轉職時的等級")
        self.assertEqual([slider.get_attribute(x) for x in ("min", "max")], ["20", "40"])
        for level in range(20, 41):
            promote_at(page, level)
            self.assertIn(f"LV{level}", page.locator("#promoteOut").text_content())
            self.check_level_tables(page, level)

    def test_the_five_stats_side_by_side(self):
        page = self.open()
        show(page, "洛娜", promoted=20)
        charts = page.locator("#sparkBox .mult")
        expect(charts.locator("h4")).to_have_text(["生命 HP", "魔力 MP", "攻擊 AP", "防禦 DP", "敏捷 DX"])
        tops = {round(b["y"]) for b in (x.bounding_box() for x in charts.all())}
        self.assertLess(len(tops), 5)                                  # not all below each other
        hp = charts.first.locator(".chart-box")
        # HP at level 20 as in test_growth_table, at level 5 of the new job, and at level 25 without promotion
        self.assertRegex(hover(page, hp, 20), r"騎士 LV20\s+186–194")
        text = hover(page, hp, 25)
        self.assertRegex(text, r"聖騎士 LV5\s+241–264")
        self.assertRegex(text, r"騎士 LV25\s+216–229")
        expect(page.locator("#sparkLegend")).to_contain_text("不轉職（騎士）")
        show(page, "洛娜", promoted=40)                                 # the same line until level 40
        expect(page.locator("#sparkLegend")).not_to_contain_text("不轉職")

    def test_one_stat_by_itself(self):
        page = self.open()
        show(page, "洛娜")
        pick_stat = page.get_by_role("group", name="曲線的屬性")
        pick_stat.get_by_role("button", name="AP").click()
        expect(page.locator("#sparkBox svg")).to_have_count(1)
        # AP 0, 6 to 7 a level: 72 at level 12
        self.assertRegex(hover(page, page.locator("#sparkBox"), 14), r"騎士 LV14\s+84–86")
        pick_stat.get_by_role("button", name="全部").click()
        expect(page.locator("#sparkBox svg")).to_have_count(5)

    def test_a_row_marks_the_promotion(self):
        page = self.open()
        show(page, "洛娜", promoted=20)
        row = level_table(page, "轉職為龍騎士").locator("tbody tr").first
        # growth and move range of form 0x37 in assets/characters.md and class_promotion.md
        expect(row).to_have_text("在 LV20 轉職為龍騎士，需要飛龍卵。等級回到 1，移動力 +2，並立刻得到一次新職業的成長："
                                 "HP +11–14、AP +9–13、DP +8–9、DX +2–3（已算進下一列）。")
        show(page, "哈瓦特", promoted=20)
        expect(level_table(page, "轉職為聖戰士").locator("tbody tr").first).to_contain_text("在 LV23 轉職為聖戰士，不需要道具。等級回到 1，移動力不變，")
        show(page, "蓋亞")
        expect(page.locator("tr.promo")).to_have_count(0)

    def test_the_open_details_follow_the_slider(self):
        """悠妮, without another click. 大法師 1 at HP: what she has at the level of the promotion, plus 9 to 12."""
        page = self.open()
        show(page, "悠妮")
        expect(page.locator(".job h4")).to_have_text(["法師", "轉職為大法師", "轉職為聖者", "轉職為召喚師"])
        first = level_table(page, "轉職為大法師").locator("tbody tr").nth(1).locator("td").nth(1)
        for level, hp in ((20, "132–192"), (30, "182–272"), (40, "232–352")):      # 28 at level 1, 5 to 8 a level
            promote_at(page, level)
            expect(first).to_have_text(hp)
            expect(level_table(page, "法師").locator("tr.promo")).to_contain_text(f"在 LV{level} 轉職")
            ticks = page.locator("#sparkBox svg").first.locator(".xtick").evaluate_all(
                "ts => ts.map(t => [+t.textContent, +t.getAttribute('x')])")
            (v0, x0), *_, (v1, x1) = ticks
            mark = float(page.locator("#sparkBox .mark").first.get_attribute("x1"))
            self.assertAlmostEqual(v0 + (mark - x0) / (x1 - x0) * (v1 - v0), level, delta=0.1)

    def test_the_first_job_shows_where_the_promotion_leaves_it(self):
        page = self.open()
        for name, basic, promoted, above, said in (
                ("洛娜", "騎士", 20, "騎士 20", "在 LV20 轉職就到這裡為止，以下是不轉職時的數值。"),
                ("哈瓦特", "戰士", 20, "戰士 23", "在 LV23 轉職就到這裡為止，以下是不轉職時的數值。"),       # joins at 23
                ("洛娜", "騎士", 40, "騎士 40", "在 LV40 轉職。")):
            with self.subTest(name, promoted=promoted):
                show(page, name, promoted=promoted)
                row = level_table(page, basic).locator("tr.promo")
                expect(row).to_have_text(said)
                expect(row.locator("xpath=preceding-sibling::tr[1]/td[1]")).to_have_text(above)
                self.assertEqual(row.locator("xpath=following-sibling::tr").count(), 40 - int(above.split()[1]))

    def test_how_a_character_joins(self):
        page = self.open()
        facts = page.locator("#dpanel dl")
        for name, when, condition, spells in (
                ("洛娜", "第 8 章結尾，LV12", "一定會加入", "無"),
                ("哈諾", "第 1 章第 3 回合友軍行動前，LV1", "戰鬥進行到這個時候就會加入", "無"),
                ("鐵諾", "第 3 章結尾，LV4", "他在這一場戰鬥中沒有陣亡", "無"),
                ("達克塞", "第 20 章結尾，LV10", "在第 15 回合以內結束戰鬥", "回復術、魔刃術、毒擊術")):
            with self.subTest(name):
                show(page, name)
                expect(facts.locator("dt")).to_have_text(["加入時機", "加入條件", "加入時會的法術"])
                expect(facts.locator("dd")).to_have_text([when, condition, spells])

    def test_the_condition_of_every_character(self):
        """Only these join whatever happens: assets/characters.md, 「加入時機」, gives them no condition and the
        start or the end of a chapter."""
        page = self.open("detail")
        shown = {}
        for name in CHARS:
            show(page, name)
            shown[name] = page.locator("#dpanel dl dd").nth(1).text_content()
        for name, c in CHARS.items():
            with self.subTest(name):
                self.assertEqual(shown[name], c.join.condition or
                                 ("一定會加入" if c.join.when in ("開場", "結尾") else "戰鬥進行到這個時候就會加入"))

    def test_characters_that_can_not_promote_are_marked(self):
        page = self.open()
        page.get_by_role("tab", name="角色明細").click()
        expect(page.locator("#roster h3")).to_have_text(["可轉職角色", "不可轉職", "可升至 LV99"])
        for name in ("莎拉", "蓋亞", "達克塞"):
            show(page, name)
            expect(page.locator("#dpanel .chip", has_text="不可轉職")).to_have_count(1)
            expect(page.locator(".job")).to_have_count(1)
        show(page, "凱拉斯")
        expect(page.locator("#dpanel")).to_contain_text("可轉 聖戰士，但轉職會當掉")

    def test_the_growth_of_every_job(self):
        page = self.open()
        show(page, "索爾")
        rows = page.locator("table.forms tr").evaluate_all("trs => trs.map(tr => [...tr.cells].map(td => td.textContent))")
        # the forms 0x00, 0x20 and 0x32 in assets/characters.md; the upper limit there is one more
        self.assertEqual(rows, [
            ["職業", "HP", "MP", "AP", "DP", "DX", "移動力", "怎麼成為這個職業"],
            ["劍士", "8–11", "0", "6–7", "4–5", "2", "4", "加入時的職業"],
            ["劍聖", "10–12", "7–8", "8–11", "5–7", "3–4", "5（+1）", "轉職，不需要道具"],
            ["英雄", "12–14", "8–11", "10–14", "7–9", "2–3", "6（+2）", "轉職，需要勇者徽章"]])

    def test_the_spells_learned_on_the_way(self):
        page = self.open()
        show(page, "悠妮")
        self.assertEqual(learned(page, "法師"), {
            "法師 5": "魔刃術", "法師 9": "烈炎術", "法師 15": "毒擊術", "法師 21": "炎龍術", "法師 26": "麻庳術"})
        self.assertEqual(learned(page, "轉職為大法師"), {
            "大法師 3": "麻庳術（已經會了）", "大法師 7": "天火術", "大法師 13": "風行術", "大法師 22": "地震術"})
        show(page, "悠妮", promoted=25)
        self.assertEqual(learned(page, "轉職為大法師")["大法師 3"], "麻庳術")          # the promotion comes before 法師 26
        self.assertEqual(learned(page, "法師")["法師 26"], "麻庳術")
        show(page, "索菲亞")
        self.assertEqual(learned(page, "轉職為祭師")["祭師 10"], "封咒術（已經會了）")  # she joins with it
        show(page, "達克塞")
        self.assertEqual(learned(page, "？？？"),
                         {"？？？ 15": "地震術", "？？？ 20": "魔鎧術", "？？？ 23": "地震術（已經會了）"})


# How a colour looks (linear RGB): in normal vision, and without the red or the green cones
# (Machado, Oliveira and Fernandes 2009, severity 1.0)
VISION = {
    "normal": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881))}


def mix(matrix, v) -> list[float]:
    return [sum(m * x for m, x in zip(row, v)) for row in matrix]


def oklab(colour: str, vision: str) -> list[float]:
    """A colour "#rrggbb" in OKLab, where distances match how different two colours look."""
    rgb = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    seen = mix(VISION[vision], [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb])
    cones = mix(((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566),
                 (0.0883024619, 0.2817188376, 0.6299787005)), [min(1, max(0, c)) for c in seen])
    return mix(((0.2104542553, 0.7936177850, -0.0040720468), (1.9779984951, -2.4285922050, 0.4505937099),
                (0.0259040371, 0.7827717662, -0.8086757660)), [c ** (1 / 3) for c in cones])


class Compare(Case):
    def test_the_colours_of_the_lines_are_told_apart(self):
        """Colours next to each other in the order they are given out, and any two of the first three."""
        for theme, system, chosen in (("light", "light", False), ("dark", "dark", False),
                                      ("light", "dark", True), ("dark", "light", True)):
            page = self.open(color_scheme=system)
            if chosen:
                page.get_by_role("button", name="主題").click()
            colours = page.evaluate(
                "SERIES.map(s => getComputedStyle(document.documentElement).getPropertyValue(s).trim())")
            self.assertEqual(len(set(colours)), 8)
            for a, b in {*zip(colours, colours[1:]), (colours[0], colours[2])}:
                for vision, least in (("normal", 15), ("protan", 8), ("deutan", 8)):
                    with self.subTest(theme=theme, chosen=chosen, pair=f"{a} {b}", vision=vision):
                        self.assertGreaterEqual(100 * math.dist(oklab(a, vision), oklab(b, vision)), least)

    def test_the_axis_counts_the_levels_of_both_jobs(self):
        """索爾: HP 42 at level 1, 8 to 11 a level, as 英雄 12 to 14. 莎拉 joins in a job others are promoted to."""
        page = self.open()
        chart, sub = page.locator("#chartBox"), page.locator("#chartY")
        pick(page, "索爾 英雄", "莎拉 龍騎士")
        expect(sub).to_contain_text("橫軸是累計等級：在 LV40 轉職，轉職後的 LV1 接在第 41 級。")
        expect(sub).to_contain_text("莎拉加入時已經是進階職業，LV1 也畫在第 41 級。")
        self.assertEqual(chart.locator(".xtick").all_text_contents(), ["20", "40", "60", "80"])
        expect(chart.locator(".xtitle")).to_have_text("累計等級")
        self.assertRegex(hover(page, chart, 40), r"第 40 級（累計）\s+索爾\D+劍士 LV40\s+471$")          # 42 + 39 * 11
        self.assertRegex(hover(page, chart, 52), r"索爾\D+英雄 LV12\s+639\s+莎拉\D+龍騎士 LV12\s")        # 471 + 12 * 14
        promote_at(page, 25)
        expect(sub).to_contain_text("在 LV25 轉職，轉職後的 LV1 接在第 26 級。")
        self.assertRegex(hover(page, chart, 37), r"索爾\D+英雄 LV12\s+474\s+莎拉\D+龍騎士 LV12\s")        # 42 + 24 * 11 + 168

    def test_the_range_between_smallest_and_largest_growth(self):
        """洛娜 at level 20: HP 186 to 194, as in test_growth_table."""
        page = self.open()
        chart = page.locator("#chartBox")
        pick(page, "洛娜 聖騎士")
        for button, value in (("全程最小數值成長", "186"), ("全程最大數值成長", "194"), ("範圍", "186–194")):
            page.get_by_role("group", name="版本").get_by_role("button", name=button).click()
            self.assertRegex(hover(page, chart, 20), rf"騎士 LV20\s+{value}$")
        expect(page.locator("#legend")).to_contain_text("虛線＝全程最小")

    def test_some_builds_are_chosen_at_first(self):
        page = self.open()
        page.get_by_role("tab", name="成長曲線比較").click()
        names = page.locator("#legend .lg:not(.lgnote)")
        expect(names).to_have_text(["索爾（英雄）", "哈諾（聖戰士）", "凱麗（武聖）", "蓋亞（機兵）"])
        expect(page.locator("#chartBox .curve")).to_have_count(4)
        page.get_by_role("button", name="清除所有選擇").click()
        expect(names).to_have_count(0)
        expect(page.locator("#chartBox")).to_contain_text("請於左方勾選至少一個職業組合。")

    def test_at_most_eight_builds(self):
        page = self.open()
        eight = ["索爾 劍聖", "索爾 英雄", "哈諾 聖戰士", "哈諾 魔戰士", "悠妮 大法師", "悠妮 聖者", "悠妮 召喚師", "莎拉 龍騎士"]
        pick(page, *eight)
        expect(page.locator("#legend .lg:not(.lgnote)")).to_have_count(8)
        self.assertEqual(page.locator("#pickgrid .pick:disabled").count(), 47 - 8)
        choice(page, "索爾 劍聖").click()
        expect(page.locator("#pickgrid .pick:disabled")).to_have_count(0)

    def test_a_line_keeps_its_colour(self):
        page = self.open()

        def colours():
            return dict(page.locator("#legend .lg:not(.lgnote)").evaluate_all(
                "ls => ls.map(l => [l.textContent, getComputedStyle(l.querySelector('.sw')).backgroundColor])"))

        pick(page, "索爾 英雄", "哈諾 聖戰士", "凱麗 武聖")
        before = colours()
        self.assertEqual(len(set(before.values())), 3)
        choice(page, "索爾 英雄").click()
        after = colours()
        self.assertEqual(after, {k: v for k, v in before.items() if k != "索爾（英雄）"})
        choice(page, "蓋亞 機兵").click()                                 # takes the colour that came free
        self.assertEqual(colours(), after | {"蓋亞（機兵）": before["索爾（英雄）"]})

    def test_the_lines_are_labelled_at_their_end(self):
        page = self.open()
        labels = page.locator("#chartBox .endlabel")
        pick(page, "洛娜 聖騎士", "洛娜 龍騎士", "蓋亞 機兵")
        # 洛娜: 138 + 28 * 7 at level 40, then 40 * 14 in both jobs; 蓋亞: 50 + 98 * 14
        self.assertEqual(sorted(labels.all_text_contents()),
                         sorted(["洛娜→聖騎士 894", "洛娜→龍騎士 894", "蓋亞 機兵 1422"]))
        boxes = sorted((b["y"], b["height"]) for b in (x.bounding_box() for x in labels.all()))
        for (y, height), (below, _) in zip(boxes, boxes[1:]):
            self.assertGreaterEqual(below, y + height - 3)
        pick(page, "洛娜 聖騎士", "洛娜 龍騎士", "蓋亞 機兵", "索爾 英雄", "索爾 劍聖")
        expect(labels).to_have_count(0)                                # the legend names them
        phone = self.open(size=PHONE)
        pick(phone, "洛娜 聖騎士")
        expect(phone.locator("#chartBox svg")).to_have_count(1)
        expect(phone.locator("#chartBox .endlabel")).to_have_count(0)

    def test_the_table_of_the_compared_values(self):
        page = self.open()
        pick(page, "洛娜 聖騎士", "蓋亞 機兵")
        table = page.locator("#cmpTableView")
        expect(table).to_be_hidden()
        page.get_by_role("button", name="顯示數值表").click()
        rows = table.locator("tr").evaluate_all("trs => trs.map(tr => [...tr.cells].map(td => td.textContent))")
        self.assertEqual(rows[0], ["累計等級", "洛娜（聖騎士）", "蓋亞（機兵）"])
        self.assertEqual([r[0] for r in rows[1:]], [*map(str, range(5, 100, 5)), "99"])
        cells = {r[0]: r[1:] for r in rows[1:]}
        self.assertEqual(cells["10"][0], "")                           # she joins at level 12
        self.assertEqual(cells["20"][0], "194 騎士 LV20")               # as in test_growth_table
        # HP 50 at level 1, 8 to 14 a level
        self.assertEqual(cells["20"][1], f"{50 + 19 * 14} 機兵 LV20")
        self.assertEqual(cells["45"][0], f"{138 + 28 * 7 + 5 * 14} 聖騎士 LV5")
        page.get_by_role("button", name="範圍").click()
        self.assertEqual(table.locator("tr").nth(4).locator("td").nth(1).text_content(), "186–194 騎士 LV20")
        page.get_by_role("button", name="隱藏數值表").click()
        expect(table).to_be_hidden()

    def test_every_compared_value(self):
        """The table of the range, for every build and stat, eight builds at a time."""
        page = self.open()
        page.get_by_role("tab", name="成長曲線比較").click()
        page.get_by_role("button", name="範圍").click()
        page.get_by_role("button", name="顯示數值表").click()
        chips = page.locator("#pickgrid .pick")
        stat_buttons = page.get_by_role("group", name="屬性", exact=True)
        for promoted in (40, 25):
            promote_at(page, promoted)
            choices = list(builds(promoted))
            self.assertEqual(chips.count(), len(choices))
            for start in range(0, len(choices), 8):
                group = choices[start:start + 8]
                page.get_by_role("button", name="清除所有選擇").click()
                for k in range(start, start + len(group)):
                    chips.nth(k).click()
                mixed = any(f for _, f, *_ in group)
                for i, stat in enumerate(STATS):
                    stat_buttons.get_by_role("button", name=stat.upper()).click()
                    expect(page.locator("#chartTitle")).to_contain_text(stat.upper())
                    shown = page.locator("#cmpTableView tbody tr").evaluate_all(
                        "trs => trs.map(tr => [...tr.cells].map(td => td.textContent))")
                    for k, (c, f, before, after) in enumerate(group, 1):
                        shift = promoted if mixed and not f and c.forms[0].rows[-1].level == 40 else 0
                        jobs = [c.forms[0].job_name] * len(before) + [f.job_name for _ in after]
                        rows = (*before, *after)
                        want = {shift + c.join_level + n: f"{x[i]} {name} LV{r.level}"
                                for n, (name, r, x) in enumerate(zip(jobs, rows, cells(rows)))}
                        with self.subTest(c.name, job=f and f.job_name, stat=stat, promoted=promoted):
                            self.assertEqual({int(r[0]): r[k] for r in shown if r[k]},
                                             {x: v for x, v in want.items() if x in {int(r[0]) for r in shown}})

    def test_the_curves_are_drawn_at_their_values(self):
        """索爾 as 英雄: HP 42 at level 1 and 471 + 40 * 14 at the end, read against the numbers of the axes."""
        page = self.open()
        pick(page, "索爾 英雄")
        ticks = page.locator("#chartBox .ytick").evaluate_all("ts => ts.map(t => [+t.textContent, +t.getAttribute('y') - 5])")
        (v0, y0), *_, (v1, y1) = ticks
        ys = [float(y) for y in re.findall(r"[ML][\d.]+ ([\d.]+)", page.locator("#chartBox .curve").get_attribute("d"))]
        self.assertEqual(len(ys), 80)
        for y, value in ((ys[0], 42), (ys[39], 471), (ys[-1], 1031)):
            self.assertAlmostEqual(v0 + (y - y0) / (y1 - y0) * (v1 - v0), value, delta=1)

    def test_the_range_is_drawn_at_its_values(self):
        """索爾 as 英雄: at the end HP from 834 to 1031."""
        page = self.open()
        pick(page, "索爾 英雄")
        page.get_by_role("button", name="範圍").click()
        ticks = page.locator("#chartBox .ytick").evaluate_all("ts => ts.map(t => [+t.textContent, +t.getAttribute('y') - 5])")
        (v0, y0), *_, (v1, y1) = ticks
        area, low, high = page.locator("#chartBox path").evaluate_all("ps => ps.map(p => p.getAttribute('d'))")
        points = lambda d: [v0 + (float(y) - y0) / (y1 - y0) * (v1 - v0) for y in re.findall(r"[ML][\d.]+ ([\d.]+)", d)]
        self.assertAlmostEqual(points(low)[-1], 834, delta=1)
        self.assertAlmostEqual(points(high)[-1], 1031, delta=1)
        self.assertEqual(points(area), points(high) + points(low)[::-1])

    def test_no_table_without_a_build(self):
        page = self.open("compare")
        button = page.locator("#cmpTable")
        button.click()
        expect(button).to_have_text("隱藏數值表")
        page.get_by_role("button", name="清除所有選擇").click()
        expect(page.locator("#cmpTableView")).to_be_hidden()
        expect(button).to_have_text("顯示數值表")
        expect(button).to_be_disabled()
        choice(page, "索爾 英雄").click()
        expect(page.locator("#cmpTableView")).to_be_visible()

    def test_the_chart_follows_the_window_and_the_finger(self):
        page = self.open()
        page.get_by_role("tab", name="成長曲線比較").click()
        svg, before = page.locator("#chartBox svg"), page.locator("#chartBox svg").get_attribute("viewBox")
        page.set_viewport_size({"width": 1000, "height": 800})
        expect(svg).not_to_have_attribute("viewBox", before)
        page.locator("#chartBox .hitrect").evaluate("""e => {
          const r = e.getBoundingClientRect();
          const touch = new Touch({identifier: 1, target: e, clientX: r.right - 1, clientY: r.top + 20});
          e.dispatchEvent(new TouchEvent("touchmove", {touches: [touch], cancelable: true}));
        }""")
        expect(page.locator("#chartBox .tip")).to_contain_text("第 99 級（累計）")

    def test_the_axis_of_characters_that_do_not_fit_it(self):
        page = self.open()
        chart, sub, title = page.locator("#chartBox"), page.locator("#chartY"), page.locator("#chartBox .xtitle")
        for alone, x in (("莎拉 龍騎士", 30), ("蓋亞 機兵", 60)):
            with self.subTest(alone):
                pick(page, alone)
                expect(sub).to_contain_text("橫軸是等級。")
                expect(title).to_have_text("等級")
                expect(chart.locator(".marklabel")).to_have_count(0)
                self.assertRegex(hover(page, chart, x), rf"^LV{x}\s[\s\S]*LV{x}\s")
        pick(page, "索爾 英雄", "莎拉 龍騎士", "蓋亞 機兵")
        expect(sub).to_contain_text("蓋亞不能轉職，照實際等級畫。")
        self.assertRegex(hover(page, chart, 52), r"英雄 LV12\s[\s\S]*龍騎士 LV12\s[\s\S]*機兵 LV52\s")
        self.assertNotRegex(hover(page, chart, 10), "莎拉")                    # she is not there yet
        pick(page, "索爾 英雄", "哈瓦特 聖戰士")
        promote_at(page, 20)
        expect(sub).to_contain_text("哈瓦特加入時已經 LV23，所以在 LV23 轉職。")
        expect(chart.locator(".marklabel")).to_have_count(2)
        self.assertRegex(hover(page, chart, 30), r"英雄 LV10\s[\s\S]*聖戰士 LV7\s")


def ranking(page: Page, stat: str) -> list[list[str]]:
    """The rows of a column of the ranking: place, build, value."""
    return page.locator(f'.rcol[data-stat="{stat}"] .rrow').evaluate_all(
        "rows => rows.map(r => ['.rk', '.rname', '.rval'].map(c => r.querySelector(c).textContent))")


def last_levels(promote_at: int) -> dict[str, gen_growth.Row]:
    """Build -> its last level."""
    return {f"{c.name}→{f.job_name}" if f else f"{c.name} {c.forms[0].job_name}": (*before, *after)[-1]
            for c, f, before, after in builds(promote_at)}


class Ranking(Case):
    def test_every_value_of_every_column_and_order(self):
        page = self.open()
        for promoted in (40, 20):
            promote_at(page, promoted)
            last = last_levels(promoted)
            for stat in STATS:
                column = page.locator(f'.rcol[data-stat="{stat}"]')
                for which, end in (("最大", "high"), ("最小", "low")):
                    for order in ("升冪", "降冪"):
                        column.get_by_role("button", name=which).click()
                        column.get_by_role("button", name=order).click()
                        rows = ranking(page, stat)
                        with self.subTest(promoted=promoted, stat=stat, which=which, order=order):
                            self.assertEqual([r[0] for r in rows], [str(i) for i in range(1, 48)])
                            self.assertEqual({r[1]: r[2] for r in rows},
                                             {n: x[STATS.index(stat)] for n, x in zip(last, cells(last.values()))})
                            values = [getattr(last[r[1]], end)[stat] for r in rows]
                            self.assertEqual(values, sorted(values, reverse=order == "降冪"))

    def test_the_bar_spans_the_smallest_to_the_largest_value(self):
        """蓋亞 has the most HP at level 99: 50 + 98 * 8 to 50 + 98 * 14."""
        page = self.open()
        row = page.locator('.rcol[data-stat="hp"] .rrow').first
        expect(row).to_contain_text("蓋亞 機兵834–1422")
        whole, span = row.bounding_box(), row.locator(".rspan").bounding_box()
        self.assertAlmostEqual((span["x"] - whole["x"]) / whole["width"], 834 / 1422, delta=0.01)
        self.assertAlmostEqual((span["x"] + span["width"] - whole["x"]) / whole["width"], 1, delta=0.01)
        for which, value in (("最大", 1422), ("最小", 834)):               # the mark is at the value that ranks
            page.locator('.rcol[data-stat="hp"]').get_by_role("button", name=which).click()
            row = page.locator('.rcol[data-stat="hp"] .rrow', has_text="蓋亞")
            mark = row.locator(".rend").bounding_box()
            self.assertAlmostEqual((mark["x"] + mark["width"] - whole["x"]) / whole["width"], value / 1422, delta=0.01)

    def test_a_narrow_screen_shows_one_column(self):
        page = self.open(size=PHONE)
        columns = page.locator(".rcol:visible h3")
        expect(columns).to_have_text(["生命 HP"])
        page.get_by_role("group", name="排名的屬性").get_by_role("button", name="DP").click()
        expect(columns).to_have_text(["防禦 DP"])
        page.locator('.rcol[data-stat="dp"]').get_by_role("button", name="升冪").click()
        expect(columns).to_have_text(["防禦 DP"])                       # sorting does not bring the others back
        wide = self.open()
        expect(wide.locator(".rcol:visible")).to_have_count(5)
        expect(wide.get_by_role("group", name="排名的屬性")).to_be_hidden()


class Tabs(Case):
    def test_the_address_remembers_the_tab(self):
        page = self.open()
        for name, tab in (("角色明細", "detail"), ("成長曲線比較", "compare"), ("屬性排名", "rank")):
            page.get_by_role("tab", name=name).click()
            self.assertTrue(page.url.endswith("#" + tab), page.url)
            page.reload()
            expect(page.get_by_role("tab", name=name)).to_have_attribute("aria-selected", "true")
            expect(page.get_by_role("tabpanel")).to_have_count(1)
            expect(page.get_by_role("tabpanel")).to_have_attribute("id", f"panel-{tab}")

    def test_the_arrow_keys_move_between_the_tabs(self):
        page = self.open()
        page.get_by_role("tab", name="屬性排名").focus()
        for key, name in (("ArrowRight", "成長曲線比較"), ("ArrowRight", "角色明細"), ("ArrowRight", "屬性排名"),
                          ("ArrowLeft", "角色明細")):
            page.keyboard.press(key)
            tab = page.get_by_role("tab", name=name)
            expect(tab).to_be_focused()
            expect(tab).to_have_attribute("aria-selected", "true")
        page.keyboard.press("Tab")                                     # the other tabs are not on the way
        self.assertEqual(page.evaluate("document.activeElement.closest('[role=tablist]')"), None)

    def test_an_address_typed_by_hand_opens_its_tab(self):
        page = self.open()
        for tab in ("detail", "compare", "rank"):
            page.goto(f"{URL}#{tab}")
            expect(page.get_by_role("tabpanel")).to_have_attribute("id", f"panel-{tab}")
        for other in ("", "#nothing"):                                  # these open the first tab, as when loaded
            page.goto(f"{URL}#detail")
            page.evaluate("hash => { location.hash = hash; }", other)
            expect(page.get_by_role("tabpanel")).to_have_attribute("id", "panel-rank")

    def test_the_keyboard_stays_on_the_button_it_pressed(self):
        page = self.open()
        for tab, group in (("屬性排名", '.rcol[data-stat="ap"] [data-kind="ver"]'),
                           ("屬性排名", '.rcol[data-stat="ap"] [data-kind="order"]'),
                           ("成長曲線比較", "#cmpStat"), ("成長曲線比較", "#cmpVer"), ("成長曲線比較", "#pickgrid"),
                           ("角色明細", "#roster"), ("角色明細", "#sparkSeg")):
            with self.subTest(group):
                page.get_by_role("tab", name=tab).click()
                button = page.locator(f"{group} button").nth(1)
                button.focus()
                page.keyboard.press("Enter")
                expect(button).to_be_focused()

    def test_the_keyboard_stays_where_it_was_when_the_window_changes(self):
        page = self.open("detail")
        button = page.locator("#sparkSeg button").nth(1)
        button.focus()
        before = page.locator("#sparkBox svg").first.get_attribute("viewBox")
        page.set_viewport_size({"width": 1000, "height": 800})
        expect(page.locator("#sparkBox svg").first).not_to_have_attribute("viewBox", before)
        expect(button).to_be_focused()

    def test_the_level_of_the_promotion_after_going_back(self):
        """The browser may bring the slider back where it was: the page has to agree with it."""
        page = self.open()
        promote_at(page, 22)
        page.goto("about:blank")
        page.go_back()
        level = page.get_by_label("轉職時的等級").input_value()
        expect(page.locator("#promoteOut")).to_have_text(f"LV{level}")
        expect(page.locator(".rankintro")).to_contain_text(f"在 LV{level} 轉職")

    def test_the_theme_is_remembered(self):
        light, dark = "rgb(244, 241, 234)", "rgb(18, 16, 12)"
        for system, first, other in (("light", light, dark), ("dark", dark, light)):
            with self.subTest(system=system):
                page = self.open(color_scheme=system)
                body = page.locator("body")
                expect(body).to_have_css("background-color", first)
                page.get_by_role("button", name="主題").click()
                expect(body).to_have_css("background-color", other)
                page.reload()
                expect(body).to_have_css("background-color", other)

    def test_every_button_can_be_read_in_the_other_theme(self):
        """A theme chosen on the page, against that of the system: the text of a button against what is behind it."""
        for system in ("light", "dark"):
            page = self.open(color_scheme=system)
            page.get_by_role("button", name="主題").click()
            for tab in ("屬性排名", "成長曲線比較", "角色明細"):
                page.get_by_role("tab", name=tab).click()
                with self.subTest(system=system, tab=tab):
                    self.assertEqual(page.evaluate(FAINT), [])

    def test_the_charts_follow_the_theme(self):
        page = self.open(color_scheme="light")
        for tab, box in (("成長曲線比較", "#chartBox"), ("角色明細", "#sparkBox")):
            with self.subTest(tab):
                page.get_by_role("tab", name=tab).click()
                line = page.locator(f"{box} .curve").first
                before = line.get_attribute("stroke")
                page.get_by_role("button", name="主題").click()
                expect(line).not_to_have_attribute("stroke", before)

# Every visible text of the page smaller than 14px, with what holds it
SMALL_TEXT = """() => [...new Set([...document.querySelectorAll("body *")].filter(e =>
  [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.checkVisibility()
  && parseFloat(getComputedStyle(e).fontSize) < 14).map(e => e.tagName + "." + (e.getAttribute("class") || "") + " " + getComputedStyle(e).fontSize))]"""

# Buttons whose contrast with what is behind them is below 4.5
FAINT = """() => {
  const dot = document.createElement("canvas").getContext("2d", {willReadFrequently: true});
  const over = colours => {                       // from the back to the front, as they add up
    dot.clearRect(0, 0, 1, 1);
    for (const c of colours) { dot.fillStyle = c; dot.fillRect(0, 0, 1, 1); }
    return [...dot.getImageData(0, 0, 1, 1).data].slice(0, 3).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
  };
  const light = rgb => .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2];
  return [...document.querySelectorAll("button:not(:disabled)")].filter(b => b.checkVisibility()).filter(b => {
    b.getAnimations().forEach(a => a.finish());
    const behind = [];
    for (let e = b; e; e = e.parentElement) behind.unshift(getComputedStyle(e).backgroundColor);
    const words = b.querySelector(".nm") || b;
    const [x, y] = [light(over(behind)), light(over([...behind, getComputedStyle(words).color]))].sort((p, q) => q - p);
    return (x + .05) / (y + .05) < 4.5;
  }).map(b => b.textContent);
}"""

# Texts of the page that are wider than the box that should hold them, run over their neighbour, or are a label
# broken into more than one line
TIGHT = """() => {
  const out = [];
  for (const row of document.querySelectorAll(".rrow")) if (row.checkVisibility()) {
    const name = row.querySelector(".rname").getBoundingClientRect(), value = row.querySelector(".rval").getBoundingClientRect();
    if (name.right > value.left) out.push(row.textContent);
  }
  for (const e of document.querySelectorAll(".pick, .rbtn, .cgname, .tab, .seg button, .chip")) if (e.checkVisibility()) {
    const parent = e.parentElement.getBoundingClientRect(), own = e.getBoundingClientRect();
    if (own.right > parent.right + 1 || e.scrollWidth > e.clientWidth + 1 && e.clientWidth) out.push(e.textContent);
  }
  for (const e of document.querySelectorAll("button, h2, h3, .cgsub")) if (e.checkVisibility()) {
    const text = document.createRange(); text.selectNodeContents(e);
    const lines = [...text.getClientRects()].filter(r => r.width);
    if (lines.length && Math.max(...lines.map(r => r.top)) >= Math.min(...lines.map(r => r.bottom))) out.push("wraps: " + e.textContent);
  }
  const root = document.documentElement;
  if (root.scrollWidth > root.clientWidth) out.push("page " + root.scrollWidth);
  return out;
}"""

# The first cell of each of these rows that reaches below something that holds it
CUT = """rows => {
  const cut = [];
  for (const row of rows)
    for (let e = row.parentElement; e !== document.body; e = e.parentElement)
      if (row.getBoundingClientRect().bottom > e.getBoundingClientRect().bottom + 1) { cut.push(row.cells[0].textContent); break; }
  return cut;
}"""

# The first cell of each head that is neither at the top of its table nor, when that is above the window, at the top
# of the window or at the end of the table
ASTRAY = """boxes => boxes.map(box => {
  const {top, bottom} = box.getBoundingClientRect(), name = box.querySelector("thead th"), own = name.getBoundingClientRect();
  return [name.textContent, own.top, top > 0 ? top : Math.min(0, bottom - own.height)];
}).filter(([, is, due]) => Math.abs(is - due) > 1.5)"""

# What has to be scrolled up and down by itself, and what stays in the window though it is taller than the window
SCROLLS = """() => [...document.querySelectorAll("body *")].filter(e => e.checkVisibility()).filter(e => {
  const {overflowY, position} = getComputedStyle(e);
  return ["auto", "scroll"].includes(overflowY) && e.scrollHeight > e.clientHeight
    || ["sticky", "fixed"].includes(position) && e.offsetHeight > innerHeight;
}).map(e => `${e.tagName}.${e.className}#${e.id} ${e.scrollHeight}/${e.clientHeight}`)"""

# As many builds as can be compared, with the two characters that go up to level 99
EIGHT = ("蓋亞 機兵", "渥德 機兵", "索爾 英雄", "悠妮 召喚師", "洛娜 聖騎士", "米亞斯多德 龍劍士", "巴拿羅西亞 龍劍士", "聖寇拉斯 龍劍士")

# After this the page has answered what was done to it before
PAINTED = "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"


def read_down(table, row: int):
    """Scroll the page until this row of the table is just below where the head should be."""
    table.locator("tbody tr").nth(row).evaluate(
        "tr => window.scrollBy(0, tr.getBoundingClientRect().top - (tr.closest('table').tHead.offsetHeight + 40))")
    table.page.evaluate(PAINTED)


class Layout(Case):
    def views(self, size):
        """The page with each tab open, and what there is to unfold unfolded."""
        page = self.open(size=size)
        page.get_by_text("推導依據").click()
        for tab in ("屬性排名", "成長曲線比較", "角色明細"):
            page.get_by_role("tab", name=tab).click()
            if tab == "成長曲線比較":
                page.get_by_role("button", name="顯示數值表").click()
            yield tab, page

    def test_no_text_is_smaller_than_14px(self):
        for size in (WIDE, PHONE):
            for tab, page in self.views(size):
                with self.subTest(size=size, tab=tab):
                    self.assertEqual(page.evaluate(SMALL_TEXT), [])

    def test_everything_fits(self):
        for size in (WIDE, PHONE, (1920, 1080), (1280, 800), (1000, 800), (768, 1024), (360, 740)):
            for tab, page in self.views(size):
                with self.subTest(size=size, tab=tab):
                    self.assertEqual(page.evaluate(TIGHT), [])

    def test_every_level_lies_open_on_the_page(self):
        """No box around a level table cuts rows off or has to be scrolled up and down."""
        for size in (WIDE, (1000, 800), PHONE):
            page = self.open(size=size)
            for name in ("悠妮", "蓋亞"):
                with self.subTest(size=size, name=name):
                    show(page, name, promoted=30)
                    self.assertEqual(page.locator("table.levels tr").evaluate_all(CUT), [])

    def test_the_ranking_and_the_comparison_scroll_only_with_the_page(self):
        """Nothing in these two tabs is scrolled up and down by itself, whatever is chosen or unfolded."""
        for size in (WIDE, PHONE, (1920, 1080), (1280, 600), (1000, 800), (768, 1024), (360, 740)):
            page = self.open(size=size)

            def check(state: str):
                with self.subTest(size=size, state=state):
                    self.assertEqual(page.evaluate(SCROLLS), [])

            check("ranking")
            if page.locator("#rankStat").is_visible():
                for button in page.locator("#rankStat button").all():
                    button.click()
                    check("ranking " + button.text_content())
            for button in page.locator(".rseg button:visible").all():
                button.click()
                check("ranking " + button.text_content())
            page.get_by_text("推導依據").click()
            check("ranking, explanation")
            page.get_by_role("tab", name="成長曲線比較").click()
            check("comparison, explanation")
            page.get_by_text("推導依據").click()
            page.get_by_role("button", name="顯示數值表").click()
            for builds in (None, EIGHT, EIGHT[:1], ()):
                if builds is not None:
                    pick(page, *builds)
                for mode in ("全程最大", "全程最小", "範圍"):
                    page.get_by_role("group", name="版本").get_by_role("button", name=mode).click()
                    check(f"comparison, {'the first' if builds is None else len(builds)} builds, {mode}")

    def test_the_names_of_the_columns_stay_while_reading_down(self):
        """At the top of the window, over their column, as long as a row of the table is below them."""
        for size, aside in ((WIDE, 0), ((1000, 800), 60), (PHONE, 0), (PHONE, 120)):
            page = self.open(size=size)
            show(page, "悠妮", promoted=30)
            for heading in ("法師", "轉職為召喚師"):
                table = level_table(page, heading)
                table.evaluate("(t, x) => { t.parentElement.scrollLeft = x; }", aside)
                for row in (15, 38):
                    with self.subTest(size=size, aside=aside, table=heading, row=row):
                        read_down(table, row)
                        name, column = (table.locator(s).bounding_box() for s in (
                            "thead th:nth-child(3)", f"tbody tr:nth-child({row + 1}) td:nth-child(3)"))
                        self.assertAlmostEqual(name["y"], 0, delta=1.5)
                        self.assertAlmostEqual(name["x"], column["x"], delta=1)
                        at = page.evaluate_handle("() => (x, y) => document.elementFromPoint(x, y).textContent")
                        corner = table.locator("xpath=..").bounding_box()["x"] + 20
                        self.assertEqual([at.evaluate("(at, x) => at(x, 15)", x) for x in (
                            name["x"] + name["width"] / 2, corner)], ["MP", "等級"])

    def test_the_names_of_the_columns_follow_a_redraw_and_end_with_the_table(self):
        page = self.open(size=PHONE)
        show(page, "悠妮", promoted=30)
        table = level_table(page, "法師")
        table.locator("tbody tr").nth(20).evaluate("tr => scrollBy(0, tr.getBoundingClientRect().top - 100)")
        page.get_by_label("轉職時的等級").evaluate(                     # fill() would scroll up to the slider
            "e => { e.value = 25; e.dispatchEvent(new Event('input')); }")
        expect(level_table(page, "轉職為大法師")).to_contain_text("在 LV25 轉職為大法師")
        self.assertAlmostEqual(table.locator("thead").bounding_box()["y"], 0, delta=1.5)
        level_table(page, "轉職為大法師").evaluate("t => scrollBy(0, t.getBoundingClientRect().top + 300)")
        page.evaluate(PAINTED)
        self.assertEqual(table.evaluate("t => t.parentElement.scrollHeight - t.parentElement.clientHeight"), 0)

    def test_the_names_of_the_columns_are_in_place_after_a_redraw(self):
        """Wherever the page is scrolled to, and without scrolling on."""
        for size in (WIDE, (1000, 800), PHONE):
            page = self.open(size=size)
            show(page, "悠妮", promoted=30)
            boxes = page.locator("#dpanel .tbl-open")
            for table in range(4):
                for name in ("索爾", "悠妮"):
                    with self.subTest(size=size, table=table, name=name):
                        boxes.nth(min(table, boxes.count() - 1)).evaluate("e => scrollBy(0, e.getBoundingClientRect().top + 200)")
                        page.locator("#roster button", has_text=name).evaluate("e => e.click()")     # click() may scroll
                        expect(page.locator("#dpanel h2")).to_contain_text(name)
                        self.assertEqual(boxes.evaluate_all(ASTRAY), [])

    def test_the_names_of_the_builds_are_in_place_after_a_redraw(self):
        for size in (WIDE, (1000, 800), PHONE):
            page, table = self.compare_table(size)
            box = page.locator("#cmpTableView")
            for build in (*EIGHT[:0:-1], *EIGHT[1:]):                  # down to one build, and up to eight again
                with self.subTest(size=size, build=build):
                    read_down(table, 8)
                    before = table.locator("thead th").count()
                    choice(page, build).evaluate("e => e.click()")     # click() may scroll
                    expect(table.locator("thead th")).not_to_have_count(before)
                    self.assertLess(box.bounding_box()["y"], -20)
                    self.assertEqual(box.evaluate_all(ASTRAY), [])

    def test_a_table_moved_aside_stays_there(self):
        page = self.open(size=PHONE)
        show(page, "悠妮", promoted=30)
        box = page.locator("#dpanel .tbl-open").nth(1)
        box.evaluate("e => { e.scrollLeft = 120; }")
        promote_at(page, 25)
        expect(level_table(page, "轉職為大法師")).to_contain_text("在 LV25 轉職為大法師")
        self.assertEqual(box.evaluate("e => e.scrollLeft"), 120)
        page.locator("#roster button", has_text="索爾").click()              # another character starts at the left
        self.assertEqual(box.evaluate("e => e.scrollLeft"), 0)

    def test_a_window_that_only_gets_taller_draws_nothing_anew(self):
        """As when a phone hides its address bar in the middle of a swipe."""
        page = self.open(size=PHONE)
        show(page, "悠妮")
        page.locator("#dpanel .tbl-open").first.evaluate("e => { e.dataset.seen = 'yes'; }")
        page.set_viewport_size({"width": PHONE[0], "height": PHONE[1] - 56})
        page.wait_for_timeout(400)                                             # the page redraws 180 ms after a change
        expect(page.locator("#dpanel .tbl-open").first).to_have_attribute("data-seen", "yes")

    def compare_table(self, size):
        """The page with the table of eight builds, and that table."""
        page = self.open(size=size)
        pick(page, *EIGHT)
        page.get_by_role("button", name="顯示數值表").click()
        expect(page.locator("#cmpTableView thead th")).to_have_count(1 + len(EIGHT))
        return page, page.locator("#cmpTableView table")

    def test_every_row_of_the_compared_values_lies_open_on_the_page(self):
        for size in (WIDE, (1000, 800), PHONE):
            with self.subTest(size=size):
                _, table = self.compare_table(size)
                self.assertEqual(table.locator("tr").evaluate_all(CUT), [])

    def test_the_names_of_the_builds_stay_while_reading_down(self):
        """As with the level tables, for eight builds, and for one, which needs no scrolling sideways."""
        for size, aside in ((WIDE, 0), (WIDE, 200), ((1000, 800), 60), (PHONE, 0), (PHONE, 300)):
            page, table = self.compare_table(size)
            for count in (len(EIGHT), 1):
                if count == 1:
                    pick(page, EIGHT[0])
                table.evaluate("(t, x) => { t.parentElement.scrollLeft = x; }", aside)
                for row in (8, 18):
                    with self.subTest(size=size, aside=aside, builds=count, row=row):
                        read_down(table, row)
                        for k in range(2, count + 2):
                            name, column = (table.locator(s).bounding_box() for s in (
                                f"thead th:nth-child({k})", f"tbody tr:nth-child({row + 1}) td:nth-child({k})"))
                            self.assertAlmostEqual(name["y"], 0, delta=1.5)
                            self.assertAlmostEqual(name["x"], column["x"], delta=1)
                        corner = table.locator("xpath=..").bounding_box()["x"] + 20
                        self.assertEqual(page.evaluate("x => document.elementFromPoint(x, 15).textContent", corner),
                                         "累計等級" if count > 1 else "等級")

    def test_the_compared_values_moved_aside_stay_there(self):
        page, table = self.compare_table(PHONE)
        box = table.locator("xpath=..")
        box.evaluate("e => { e.scrollLeft = 300; }")
        for change, shown in ((lambda: promote_at(page, 25), "龍劍士 LV5"),
                              (lambda: page.get_by_role("group", name="屬性", exact=True).get_by_role("button", name="DP").click(), None),
                              (lambda: page.get_by_role("button", name="範圍").click(), "–"),
                              (lambda: choice(page, "聖寇拉斯 龍劍士").click(), None)):
            before = table.text_content()
            change()
            expect(table).not_to_have_text(before)
            if shown:
                expect(table).to_contain_text(shown)
            self.assertEqual(box.evaluate("e => e.scrollLeft"), 300)

    def test_eight_builds_leave_the_page_as_wide_as_the_window(self):
        """The table scrolls sideways in its box, and there every name can be brought in sight as a whole."""
        for size in (WIDE, (1000, 800), (800, 1000), PHONE, (360, 740)):
            page, table = self.compare_table(size)
            for mode in ("最大", "範圍"):
                page.get_by_role("button", name=mode).click()
                with self.subTest(size=size, mode=mode):
                    self.assertEqual(page.evaluate(TIGHT), [])
                    self.assertEqual(table.evaluate("""table => {
                      const box = table.parentElement, out = [];
                      box.scrollIntoView();
                      for (const th of [...table.tHead.rows[0].cells].slice(1)) {
                        box.scrollLeft = th.offsetLeft + th.offsetWidth - box.clientWidth;
                        const text = document.createRange(); text.selectNodeContents(th);
                        const lines = text.getClientRects(), {left, right, top, bottom} = lines[0], y = (top + bottom) / 2;
                        if (lines.length !== 1 || [left + 1, right - 1].some(x => document.elementFromPoint(x, y) !== th)) out.push(th.textContent);
                      }
                      return out;
                    }"""), [])

    def test_the_level_tables_fit_beside_the_menu(self):
        """Where the menu stands beside them, all their columns are in sight."""
        for width in (901, 1000, 1220, 1221, 1250, 1251, 1512):
            page = self.open(size=(width, 800))
            page.add_style_tag(content="html { padding-right: 15px }")             # the scroll bar, which is hidden here
            for name in ("悠妮", "蓋亞", "哈瓦特"):
                with self.subTest(width=width, name=name):
                    show(page, name)
                    self.assertEqual(page.locator("#dpanel .tbl-open").evaluate_all(
                        "es => es.map(e => e.querySelector('table').offsetWidth - e.clientWidth).filter(x => x > 0)"), [])

    def test_the_menu_is_above_or_beside_at_every_width(self):
        """A scaled display has widths between 900 and 901, and others that are 900 but for the last digits.
        The menu is three columns above the details, or one column beside them, which leaves the spells less room."""
        for scale in (1.333, 1.75):
            browser = launch(BROWSER.browser_type, f"--force-device-scale-factor={scale}")
            self.addCleanup(browser.close)
            page = browser.new_context(no_viewport=True).new_page()
            page.goto(URL + "#detail")
            page.locator("#roster button", has_text="悠妮").click()
            cdp = page.context.new_cdp_session(page)
            window = cdp.send("Browser.getWindowForTarget")["windowId"]
            seen = set()
            for width in range(905, 926):                              # of the window with its frame
                cdp.send("Browser.setWindowBounds", {"windowId": window, "bounds": {"width": width, "height": 800}})
                page.wait_for_timeout(100)
                inner, *layout = page.evaluate("""() => {
                  const style = s => getComputedStyle(document.querySelector(s)), columns = s => style(s).gridTemplateColumns.split(" ").length;
                  return [innerWidth, columns(".detail-grid"), columns(".rostercols"), style("table.levels td.sp").minWidth];
                }""")
                seen.add(inner)
                with self.subTest(scale=scale, window=width, inner=inner):
                    self.assertEqual(layout, [1, 3, "154px"] if layout[0] == 1 else [2, 1, "98px"])
            self.assertLessEqual({899, 900, 902}, seen)

    def test_what_a_promotion_gives_is_read_without_scrolling_sideways(self):
        """The table is wider than a phone; the text of its rows on the promotion stays in what can be seen."""
        for size in (WIDE, PHONE):
            page = self.open(size=size)
            show(page, "悠妮", promoted=30)
            self.assertEqual(page.evaluate(TIGHT), [])
            rows = page.locator("tr.promo")
            expect(rows).to_have_count(4)
            for row in rows.all():
                with self.subTest(size=size, row=row.text_content()[:20]):
                    outside = row.evaluate("""tr => {
                      const box = tr.closest(".tbl-open");
                      const text = document.createRange();
                      text.selectNodeContents(document.createTreeWalker(tr, NodeFilter.SHOW_TEXT).nextNode());
                      return [0, 200].flatMap(x => {
                        box.scrollLeft = x;
                        const seen = box.getBoundingClientRect();
                        return [...text.getClientRects()].filter(r => r.left < seen.left || r.right > seen.right).map(r => r.right);
                      });
                    }""")
                    self.assertEqual(outside, [])

    def test_nothing_covers_the_page_on_a_narrow_screen(self):
        for size in (PHONE, (800, 1000)):
            for tab, below in (("成長曲線比較", "#chartBox"), ("角色明細", "#sparkBox")):
                with self.subTest(size=size, tab=tab):
                    page = self.open(size=size)
                    page.get_by_role("tab", name=tab).click()
                    page.locator(below).evaluate("e => e.scrollIntoView()")
                    menu, chart = (page.locator(s).bounding_box() for s in (".charpick:visible, .roster:visible", below))
                    self.assertLessEqual(menu["y"] + menu["height"], chart["y"])


class Method(Case):
    def test_the_explanation_unfolds(self):
        page = self.open()
        heading = page.get_by_role("heading", name="沒有算進來的")
        expect(heading).to_be_hidden()
        page.get_by_text("推導依據").click()
        expect(heading).to_be_visible()
        # the items of assets/items.md that raise a stat or the move range for good
        for item in ("生命之實", "魔力水晶", "風精之羽", "力量藥水", "耐力藥水", "速度藥水"):
            expect(page.locator(".method")).to_contain_text(item)
        page.get_by_role("tab", name="成長曲線比較").click()              # there it is below the chart
        expect(page.locator(".cmp-right .method")).to_have_count(1)
        expect(heading).to_be_visible()

    def test_the_text_names_the_level_of_the_promotion(self):
        page = self.open()
        promote_at(page, 27)
        expect(page.locator(".rankintro")).to_contain_text("在 LV27 轉職")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    unittest.main()
