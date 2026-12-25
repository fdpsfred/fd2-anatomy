"""The data of the character growth page, read from the real FD2.LE and game files.

load().characters gives every character that can join the party with the forms it can take. Addresses,
names and constants come from Ghidra (FD2.LE open on 127.0.0.1:8089), the values from fd2_game_files/.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cut_content"))
import survey  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "workspace" / "growth_table"
PAGE_STATS = ("hp", "mp", "ap", "dp", "dx")             # the order of the page
GROWTH_FIELDS = ("ap", "dp", "dx", "hp", "mp")          # the order of struct character_growth

# Characters whose default promotion the menu offers but that stops the game: program_info/known_bugs.md, item 1.
CRASHING_PROMOTIONS = {"CHAR_KAILAS"}


class Row(NamedTuple):
    """Stats at one level when every level-up so far gave the smallest gain, and the largest."""
    level: int
    low: dict[str, int]
    high: dict[str, int]


@dataclass(frozen=True)
class Form:
    """A form of a character: the one it joins in, or one it is promoted to."""
    form_id: int
    job_name: str
    key_item: str | None                    # what the character must carry to be promoted into the form
    mv_bonus: int                           # added to the move range by the promotion into the form
    move_range: int
    gains: dict[str, tuple[int, int]]       # stat -> smallest and largest gain of one level-up
    spell_learning_idx: int
    rows: tuple[Row, ...]


@dataclass(frozen=True)
class Character:
    char_id: int
    name: str
    race_name: str
    join_level: int
    base: dict[str, int]                    # stats of the base entry
    forms: tuple[Form, ...]                 # the first is the one it joins in
    crashing_jobs: tuple[str, ...]          # jobs the menu offers whose promotion stops the game


def _gains(low: int, limit: int) -> tuple[int, int]:
    """fd2_roll_stat_gain_and_show_message: low + random % (limit - low), or low when they are equal."""
    return low, max(low, limit - 1)


class Base(NamedTuple):
    """An entry of data_fd2_battle_character_base_table."""
    race: int
    job: int
    level: int
    hp: int
    mp: int
    move_range: int
    ap: int
    dp: int
    dx: int


def _joined(base: Base, level: int, gains: dict[str, tuple[int, int]]) -> Row:
    """fd2_init_runtime_char_from_base_growth and fd2_init_runtime_char_for_battle: the smallest gain for
    each level, counted from level 1 for HP and MP and from level 0 for the others."""
    stats = {f: getattr(base, f) + low * (level - 1 if f in ("hp", "mp") else level)
             for f, (low, _) in gains.items()}
    return Row(level, stats, stats)


def _grow(start: Row, levels: range, gains: dict[str, tuple[int, int]]) -> tuple[Row, ...]:
    """start plus one roll of the growth for each of levels."""
    return tuple(Row(level, {f: v + gains[f][0] * n for f, v in start.low.items()},
                     {f: v + gains[f][1] * n for f, v in start.high.items()})
                 for n, level in enumerate(levels, 1))


class _Reader:
    def __init__(self, s: survey.Survey):
        self.s, self.p = s, s.p
        self.base = [Base(*r[:6], *r[-3:]) for r in
                     self.p.table("data_fd2_battle_character_base_table", "<3B2HB4B2B4B3H")]
        self.growth = self.p.table("data_fd2_battle_character_growth_table", "<11B")
        self.promotion = self.p.table("data_fd2_battle_class_promotion_data_table", "<2B")
        rule = self.p.enum("promotion_rule")
        self.promoted_base, self.key_item_base = rule["PROMOTED_FORM_BASE"], rule["PROMOTED_FORM_KEY_ITEM_BASE"]
        self.key_items = self.p.table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")
        self.pages = self.p.enum("game_text_page")
        limits = self.p.enum("level_limit")
        self.level_cap = {s.u.id[n]: limits["LEVEL_MAX_GAIA_WARD"] for n in ("CHAR_GAIA", "CHAR_WARD")}
        self.level_max = limits["LEVEL_MAX"]

    def name(self, kind: str, number: int) -> str:
        """A name of the table that starts at GAME_TEXT_<kind>_NAME_BASE in the game text."""
        return self.s.page_text(0, self.pages[f"GAME_TEXT_{kind}_NAME_BASE"] + number)

    def key_item(self, basic_form: int, form_id: int) -> str | None:
        """fd2_build_promotion_candidates_with_targets. The summoner has an item of its own, the only one
        written in the code."""
        if form_id < self.key_item_base:
            return None
        if form_id == self.s.u.id["CHAR_YUNI_SUMMONER"]:
            item, = {a.value for a in self.p.call_args("fd2_find_inventory_slot_with_item", 1)
                     if a.func == "fd2_build_promotion_candidates_with_targets" and a.value is not None}
        else:
            item = self.key_items[basic_form]
        return self.name("ITEM", item)

    def gains(self, form_id: int) -> dict[str, tuple[int, int]]:
        row = self.growth[form_id]
        return {f: _gains(*row[2 * k:2 * k + 2]) for k, f in enumerate(GROWTH_FIELDS)}

    def basic_form(self, char_id: int, join_level: int, level_cap: int) -> Form:
        base, gains = self.base[char_id], self.gains(char_id)
        joined = _joined(base, join_level, gains)
        return Form(char_id, self.name("JOB", base.job), None, 0, base.move_range, gains, self.growth[char_id][10],
                    (joined, *_grow(joined, range(join_level + 1, level_cap + 1), gains)))

    def promoted_form(self, basic: Form, form_id: int) -> Form:
        """fd2_execute_class_promotion_with_dialog: level 1 with one roll of the new growth on top of the
        stats before the promotion; the page promotes at the level cap."""
        job, bonus = self.promotion[form_id - self.promoted_base]
        gains = self.gains(form_id)
        return Form(form_id, self.name("JOB", job), self.key_item(basic.form_id, form_id), bonus,
                    basic.move_range + bonus, gains, self.growth[form_id][10],
                    _grow(basic.rows[-1], range(1, self.level_max + 1), gains))

    def join_level(self, char_id: int) -> int:
        """fd2_init_runtime_char_from_base_growth gives a new member the level of its base entry. Then
        fd2_save_runtime_char_to_template writes the units on the field back over the members at the end of
        the chapter, so a member that joins before it and stands on the field has the level of its spawn
        record (levels gained in that battle come on top)."""
        story = self.s.s
        saves = {at for _, at in self.p.calls["fd2_save_runtime_char_to_template"]}
        levels = set()
        for join in self.p.call_args("fd2_init_runtime_char_from_base_growth", 0):
            if join.value != char_id:
                continue
            in_battle = join.func in story.handler_names
            placed = set()
            if in_battle or saves & self.p.flow_after(join.push):
                placed = {r.level for m in story.maps_of(join.push) for r in story.placed_spawns(m)
                          if r.char_id == char_id}
            levels |= placed or {self.base[char_id].level}
        level, = levels                     # one level, or there is no single answer
        return level

    def character(self, char_id: int) -> Character:
        crash = {self.promoted_base + char_id for c in CRASHING_PROMOTIONS if self.s.u.id[c] == char_id}
        targets = [f for f in self.s.u.promotions.get(char_id, ()) if f not in crash]
        level = self.join_level(char_id)
        basic = self.basic_form(char_id, level, self.level_cap.get(char_id, self.level_max))
        return Character(char_id, self.s.page_text(0, char_id + 1),     # assets/text/global_text.md
                         self.name("RACE", self.base[char_id].race), level,
                         {f: getattr(self.base[char_id], f) for f in PAGE_STATS},
                         (basic, *(self.promoted_form(basic, f) for f in targets)),
                         tuple(self.promoted_form(basic, f).job_name for f in crash))


@dataclass(frozen=True)
class Game:
    characters: tuple[Character, ...]
    address: Callable[[str], int]           # Ghidra name -> address


def load() -> Game:
    s = survey.Survey()
    r = _Reader(s)
    return Game(tuple(r.character(c) for c in sorted(s.u.joined)), s.p.addr)


def page_data(characters: Iterable[Character]) -> dict:
    """What the page embeds: the parameters its JavaScript computes every level from."""
    def segment(form: Form, basic: bool) -> dict:
        return {"kind": "base" if basic else "promotion", "form": form.form_id, "job_name": form.job_name,
                "item_name": form.key_item, "mv_bonus": form.mv_bonus, "mv": form.move_range,
                "from": form.rows[0].level, "to": form.rows[-1].level,
                "growth": {s: list(form.gains[s]) for s in PAGE_STATS}, "spell_idx": form.spell_learning_idx}

    return {"stats": list(PAGE_STATS), "chars": [
        {"id": c.char_id, "name": c.name, "race": c.race_name, "base_job": c.forms[0].job_name,
         "join": c.join_level, "cap": c.forms[0].rows[-1].level, "base": c.base,
         "base_mv": c.forms[0].move_range, "promotable": len(c.forms) > 1,
         "buggy": [{"job_name": j} for j in c.crashing_jobs],
         "segments": [segment(f, f is c.forms[0]) for f in c.forms]} for c in characters]}


def main() -> int:
    """Writes the two files verify_js_browser.js and verify_js.mjs compare: the page data, and every level."""
    characters = load().characters
    levels = {"characters": [
        {"char_id": c.char_id, "name": c.name, "segments": [
            {"rows": [{"lv": r.level, "min": r.low, "max": r.high} for r in f.rows]} for f in c.forms]}
        for c in characters]}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in (("growth_compact.json", page_data(characters)), ("growth_data.json", levels)):
        (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(f"寫出 {OUT / name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
