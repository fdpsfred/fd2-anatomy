"""Survey of the game data for content nothing uses: every item of every resource kind, who refers to
it, and the clue list that clue_list.py reads. Usage and the clue format: usage.md; rules: reference_rules.md.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from functools import cached_property
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import program  # noqa: E402
import rules_graphics  # noqa: E402
import rules_sound  # noqa: E402
import rules_text  # noqa: E402
import rules_units  # noqa: E402
from game_data import GameData  # noqa: E402
from kinds import Kind  # noqa: E402
from story import HANDLERS, Story  # noqa: E402
from units import Units  # noqa: E402

CLUES = program.REPO / ".scratch" / "src-ghidra-refine-run" / "cut_content_clues.tsv"
SOURCE = "第 69 張"
COLUMNS = ("來源", "函式或資料", "位址", "原文", "資源種類", "狀態")
TOTALS = ("資源種類", "資料", "項目總數", "有引用", "空格", "線索項目", "線索列")
NONE = 0xFF
START, SHOP, PICKUP, DROP, GIVEN = "start", "shop", "pickup", "drop", "given"
SIZE = re.compile(r"\d+ byte$")            # says nothing about a group of items


class Survey:
    def __init__(self, prog: program.Program | None = None):
        self.p = prog or program.Program()
        self.d = GameData(self.p.facts)
        self.s = Story(self.p, self.d)
        self.u = Units(self.p, self.d, self.s)

    @cached_property
    def _reached(self) -> tuple[set[str], set[int]]:
        live = {h for c in range(self.s.chapters) for h in self.s.handlers(c)}
        return self.p.reachable({HANDLERS: live})

    @property
    def reach(self) -> set[str]:
        """Functions the game can run; event handlers count only when a chapter triggers them."""
        return self._reached[0]

    @property
    def data_reached(self) -> set[int]:
        """Data items those functions point at, directly or through other data."""
        return self._reached[1]

    # ------------------------------------------------------------ items
    def battle_spawns(self):
        """(map, record) of every unit placed on a map where the player fights."""
        for c in range(self.s.chapters):
            for r in self.s.placed_spawns(c):
                yield c, r

    @cached_property
    def towns(self) -> set[int]:
        """Chapter ids whose town menu opens."""
        flags = self.p.table("data_fd2_chapter_no_town_flag_table")
        return {c for c in range(1, len(flags)) if not flags[c]}

    @cached_property
    def shop_lists(self) -> dict[tuple[int, str], list[int]]:
        rows = self.p.table("data_fd2_chapter_town_metadata_table", "<31B")
        out = {}
        for c in self.towns:
            r = rows[c - 1]
            for name, part in (("武器店", r[3:15]), ("道具店", r[15:23]), ("神祕店", r[23:31])):
                out[c, name] = list(part[:part.index(NONE)] if NONE in part else part)
        return out

    @cached_property
    def shop_items(self) -> set[int]:
        return {i for v in self.shop_lists.values() for i in v}

    @cached_property
    def item_ways(self) -> dict[str, dict[int, list[str]]]:
        """START, SHOP, PICKUP, DROP or GIVEN -> item -> where the player gets it that way."""
        out: dict[str, dict[int, list[str]]] = {w: {} for w in (START, SHOP, PICKUP, DROP, GIVEN)}

        def put(way, item, why):
            out[way].setdefault(item, []).append(why)

        for c in self.u.joined:
            for i in self.u.characters[c]["items"]:
                put(START, i, f"角色 {c:#04x} 的初始道具")
        for c, r in self.u.guests:
            for i in r.items:
                put(START, i, f"由玩家操作的地圖 {c} 出場紀錄 {r.index} 帶著")
        for (c, name), items in self.shop_lists.items():
            for i in items:
                put(SHOP, i, f"章節 id {c} 的{name}")
        for c in range(self.s.chapters):
            for i, (kind, param) in enumerate(self.d.setup(c).pickups):
                if i in self.s.walkable_pickups(c) and kind == 0:
                    put(PICKUP, param, f"地圖 {c} 的寶箱或埋藏物 {i}")
        for c, r in self.battle_spawns():
            if r.drop[0] == 0:
                put(DROP, r.drop[1], f"擊倒地圖 {c} 出場紀錄 {r.index}")
        for callee, k in (("fd2_add_item_to_inventory", 1), ("fd2_give_item_to_first_player_char", 0)):
            for a in self.p.call_args(callee, k):
                if a.value is not None and a.func in self.reach:
                    put(GIVEN, a.value, f"{a.func} {a.push:#x}")
        for name in self.p.ghidra.addresses:
            if name.startswith("data_fd2_chapter_event_handler_") and name.endswith("_drop_entry_inline"):
                (kind, param), = self.p.table(name, "<BH")
                if kind == 0 and set(self.p.users(name)) & self.reach:
                    put(DROP, param, name)
        inline = "data_fd2_chapter_event_handler_3a_pickup_item_id_table_inline"
        for i in self.p.table(inline):
            put(PICKUP, i, inline)
        return out

    @cached_property
    def item_sources(self) -> dict[int, list[str]]:
        """Item -> every way the player can get it."""
        out: dict[int, list[str]] = {}
        for items in self.item_ways.values():
            for i, why in items.items():
                out.setdefault(i, []).extend(why)
        return out

    @property
    def party_items(self) -> set[int]:
        return set(self.item_sources)

    @cached_property
    def enemy_items(self) -> dict[int, list[str]]:
        out: dict[int, list[str]] = {}
        for c, r in self.battle_spawns():
            for i in r.items:
                out.setdefault(i, []).append(f"地圖 {c} 出場紀錄 {r.index}")
        return out

    @property
    def items_seen(self) -> set[int]:
        return self.party_items | set(self.enemy_items)

    @cached_property
    def item_rows(self) -> list[tuple]:
        return self.p.table("data_fd2_battle_item_effect_table", "<B4HBBBBBHBBBHBB")

    @cached_property
    def weapon_types(self) -> set[int]:
        first_armor = self.p.enum("item_type")["ITEM_TYPE_CLOTHES"]
        return {self.item_rows[i][0] for i in self.items_seen if self.item_rows[i][0] < first_armor}

    # ------------------------------------------------------------ spells, jobs, races
    @cached_property
    def player_spells(self) -> set[int]:
        return {s for v in self.u.player_spells.values() for s in v}

    @cached_property
    def level_spells(self) -> set[int]:
        return {s for way in (self.u.learned, self.u.guests_learn) for v in way.values()
                for s, known in v.items() if known.slot is not None}

    @cached_property
    def full_screen_spells(self) -> tuple[set[int], set[int]]:
        """Spells that open the full-screen cinematic when the player, and when the computer, casts them."""
        menu, ai = "fd2_spell_selection_menu_main", "fd2_execute_ai_offensive_spell"
        self.p.find(menu, r"^cmp eax, 9$ ; ^jl ")
        self.p.find(menu, r"^cmp eax, 0x18$ ; ^je ")
        self.p.find(menu, r"^cmp eax, 0x1b$ ; ^jle ")
        self.p.find(ai, r"best_spell_id\], 0xa$ ; ^jge ")
        spells = range(self.p.size("data_fd2_battle_spell_effect_table") // 7)
        return {s for s in spells if s < 9 or s == 0x18 or s > 0x1B}, {s for s in spells if s < 0x0A}

    def cinematic_spells(self, team: int) -> dict[int, set[int]]:
        """Form -> spells it casts in the full-screen cinematic while it is on this team."""
        by_player, by_computer = self.full_screen_spells
        users, shown = ((self.u.player_spells, by_player) if team == self.u.team["TEAM_PLAYER"] else
                        (self.u.computer_spells[team], by_computer))
        return {f: set(v) & shown for f, v in users.items()}

    @cached_property
    def item_spells(self) -> dict[int, list[int]]:
        """Spell -> items that cast it when used."""
        effects = self.p.enum("item_use_effect")
        casting = {effects[e] for e in ("USE_EFFECT_SPELL_DAMAGE", "USE_EFFECT_FLASH_SPELL_DAMAGE",
                                        "USE_EFFECT_BEAM_SPELL_DAMAGE")}
        out: dict[int, list[int]] = {}
        for i in sorted(self.items_seen):
            if self.item_rows[i][9] in casting:
                out.setdefault(self.item_rows[i][10], []).append(i)
        return out

    @cached_property
    def impact_spells(self) -> set[int]:
        """Spells shown on the map by fd2_animate_spell_impact_per_target. The computer's
        spells skip the cinematic while data_fd2_ui_game_speed_flag is set, the player's own never do."""
        self.p.find("fd2_execute_ai_offensive_spell", r"data_fd2_ui_game_speed_flag")
        handlers = [self.p.symbol(a) for a in self.p.table("data_fd2_battle_spell_handler_table", "<I")]
        cast = self.player_spells - self.full_screen_spells[0]
        cast |= {s for forms in self.u.computer_spells.values() for v in forms.values() for s in v}
        return set(self.item_spells) | {
            s for s, h in enumerate(handlers) if s in cast
            and "fd2_animate_spell_impact_per_target" in self.p.closure((h,))}

    @cached_property
    def promoted_jobs(self) -> set[int]:
        rows = self.p.table("data_fd2_battle_class_promotion_data_table", "<2B")
        return {rows[f - 0x20][0] for forms in self.u.promotions.values() for f in forms}

    @cached_property
    def party_jobs(self) -> set[int]:
        return {self.u.characters[c]["job"] for c in self.u.joined} | self.promoted_jobs

    @cached_property
    def party_races(self) -> set[int]:
        return {self.u.characters[c]["race"] for c in self.u.joined}

    @cached_property
    def status_spawns(self) -> list:
        """Spawn records of the units whose status screen opens: neither form 0x79 nor race 0x0A."""
        for at in (r"\+ 7\]$ ; ^cmp ebx, 0x79$ ; ^je ", r"\+ 0x1f\]$ ; ^cmp ebx, 0xa$ ; ^je ", r"^cmp eax, 0xa$ ; ^je "):
            self.p.find("fd2_game_main_loop", at)
        swamp_monster, dragon = 0x79, 0x0A
        return [r for _, r in self.battle_spawns()
                if r.char_id != swamp_monster and self.job_and_race(r.char_id)[1] != dragon]

    def job_and_race(self, form: int) -> tuple[int, int]:
        first = self.p.enum("char_id_range")["UNIT_ID_BASE"]
        if form >= first:
            race, job = self.p.table("data_fd2_battle_enemy_data_table", "<BBHBBBBBB")[form - first][:2]
            return job, race
        return self.u.characters[form]["job"], self.u.characters[form]["race"]

    @cached_property
    def jobs_and_races(self) -> tuple[set[int], set[int]]:
        """Of the units whose status screen opens."""
        seen = [self.job_and_race(r.char_id) for r in self.status_spawns]
        return self.party_jobs | {j for j, _ in seen}, self.party_races | {r for _, r in seen}

    # ------------------------------------------------------------ shared by the rules
    @cached_property
    def _poses(self):
        return rules_graphics.poses(self)

    @property
    def poses_shown(self) -> dict[int, dict[int, str]]:
        return self._poses[0]

    @property
    def poses_heard(self) -> dict[int, set[int]]:
        return self._poses[1]

    @cached_property
    def weapon_steps(self) -> list[tuple[int, int, int]]:
        return rules_sound.script_steps(self, self.weapon_types)

    @cached_property
    def entry_kind(self) -> Kind:
        return rules_graphics.entries(self)

    @cached_property
    def _text(self):
        return rules_text.survey(self)

    @property
    def pages_shown(self) -> set[tuple[int, int]]:
        return self._text[1]

    @cached_property
    def glyph_chars(self) -> dict[int, str]:
        """Glyph -> character, only to make the clues readable."""
        with (program.REPO / "assets" / "tables" / "glyph_id_to_character.csv").open(encoding="utf-8-sig") as f:
            return {int(r["glyph_id_hex"], 16): r["character"] for r in csv.DictReader(f)}

    def page_text(self, entry: int, page: int) -> str:
        return "".join(self.glyph_chars.get(t.value, "?") if t.name == "GLYPH" else
                       "／" if t.name in ("LINE_ADVANCE", "PAGE_BREAK") else "" for t in self.d.tokens(entry, page))

    # ------------------------------------------------------------ result
    @cached_property
    def kinds(self) -> list[Kind]:
        return [*rules_graphics.survey(self), self._text[0], *rules_units.survey(self),
                rules_sound.music(self), rules_sound.samples(self)]

    def clue_rows(self) -> list[tuple[str, ...]]:
        rows = []
        for k in self.kinds:
            for run in _runs(k.clues):
                rows.append(_row(k, run))
        return rows

    def totals(self) -> list[tuple[str, ...]]:
        out = []
        for k in self.kinds:
            used = sum(e.status is None for e in k.entries.values())
            counts = (len(k.entries), used, len(k.entries) - used - len(k.clues), len(k.clues), len(_runs(k.clues)))
            out.append((k.name, k.data, *map(str, counts)))
        return out


def _runs(clues) -> list[list]:
    """Clues with the same group and status become one."""
    out: dict[object, list] = {}
    for key, e in clues:
        out.setdefault(("group", e.group, e.status) if e.group is not None else ("item", key), []).append(e)
    return list(out.values())


def _ranges(numbers) -> str:
    out: list[list[int]] = []
    for n in sorted(numbers):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return "、".join(f"{a:#x}" if a == b else f"{a:#x}-{b:#x}" for a, b in out)


def _row(k: Kind, run: list) -> tuple[str, ...]:
    e = run[0]
    label = e.label if len(run) == 1 else f"{e.title} {_ranges(x.n for x in run)}（共 {len(run)} 項）"
    if e.unsure:
        why = e.unsure
    elif e.unread:
        why = e.unread
    elif e.refs:
        why = "引用：" + "；".join(e.refs[:3])
    elif e.limited or e.dead:
        why = "；".join((e.limited or e.dead)[:3])
    else:
        why = e.reason or k.absence
    notes = [n for n in dict.fromkeys(x.note for x in run) if n]
    shown = [n for n in notes if len(run) == 1 or not SIZE.match(n)]
    return SOURCE, k.data, e.where, f"{label}：{why}" + (f"（{'；'.join(shown)}）" if shown else ""), \
        k.name, e.status


def tsv(header, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="遊戲資料中沒有用到的內容：全部項目、引用與線索清單")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("clues", help=f"重新產生 {CLUES.relative_to(program.REPO).as_posix()} 與各種資源的統計")
    refs = sub.add_parser("refs", help="列出一種資源的每個項目與引用")
    refs.add_argument("kind", nargs="?", help="資源種類的名稱（省略時列出全部種類）")
    a = ap.parse_args(argv)
    sv = Survey()
    program.OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == "clues":
        CLUES.write_text(tsv(COLUMNS, sv.clue_rows()), encoding="utf-8", newline="\n")
        totals = program.OUT / "totals.tsv"
        totals.write_text(tsv(TOTALS, sv.totals()), encoding="utf-8", newline="\n")
        print(f"{CLUES}\n{totals}")
        return 0
    rows = [(k.name, e.label, e.where, e.status or "有引用", "；".join(e.refs or e.dead or e.limited), e.note)
            for k in sv.kinds if a.kind in (None, k.name) for e in k.entries.values()]
    if not rows:
        ap.error(f"沒有這種資源：{a.kind}；有 {'、'.join(k.name for k in sv.kinds)}")
    out = program.OUT / "references.tsv"
    out.write_text(tsv(("資源種類", "項目", "位址", "狀態", "引用", "附註"), rows), encoding="utf-8", newline="\n")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
