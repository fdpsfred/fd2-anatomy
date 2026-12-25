"""Who takes the field: forms of the player characters, enemy and neutral forms, their items and spells."""
from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from typing import NamedTuple

from game_data import GameData
from program import Program
from story import Story

NONE = 0xFF
# Where code hands a form to a unit already on the field: function, form.
FORM_REWRITES = (("fd2_chapter_event_handler_1e__ch9_laiting_defeat", "CHAR_LAITEN"),
                 ("fd2_chapter_29_end", "UNIT_SKY_FIEND"))



class Known(NamedTuple):
    """How a form has a spell; slot is its cell in the row of the spell learning table, None for a start spell."""
    why: str
    slot: int | None = None
    placed: bool = False             # from a spawn record, not from the player's own form


class Units:
    def __init__(self, prog: Program, data: GameData, story: Story):
        self.p, self.d, self.s = prog, data, story
        self.id = {**prog.enum("char_id")}

    # ------------------------------------------------------------ player characters
    @cached_property
    def characters(self) -> list[dict]:
        rows = self.p.table("data_fd2_battle_character_base_table", "<3B2HB4B2B4B3H")
        return [dict(race=r[0], job=r[1], level=r[2],
                     spells={8 * k + b for k in range(4) for b in range(8) if r[6 + k] >> b & 1},
                     items=[x for x in r[10:16] if x != NONE]) for r in rows]

    @cached_property
    def joined(self) -> dict[int, list[str]]:
        """Characters that ever enter the party -> where."""
        out = defaultdict(list)
        for a in self.p.call_args("fd2_init_runtime_char_from_base_growth", 0):
            if a.value is None:
                raise LookupError(f"{a.func} {a.call:#x}：加入隊伍的角色是算出來的，沒有規則")
            out[a.value].append(f"{a.func} {a.push:#x}")
        return dict(out)

    @cached_property
    def _promotion(self) -> tuple[int, int, int]:
        """(basic forms that can promote, first promoted form, first key-item form)."""
        f = "fd2_build_promotion_candidates_with_targets"
        self.p.find(f, r"cmp .*, 0x14$")
        self.p.find(f, r"cmp .*, 0x12$")
        self.p.find(f, r"add .*, 0x20$")
        self.p.find(f, r"add .*, 0x32$")
        return 0x12, 0x20, 0x32

    @cached_property
    def promotions(self) -> dict[int, list[int]]:
        """Basic form -> forms it can promote to."""
        count, first, key_first = self._promotion
        keys = self.p.table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")
        out = {}
        for c in self.joined:
            if c >= count or c == self.id["CHAR_LANCELOT"]:
                continue
            out[c] = [c + first] + ([c + key_first] if keys[c] != NONE else [])
        out[self.id["CHAR_YUNI"]].append(self.id["CHAR_YUNI_SUMMONER"])
        return out

    @cached_property
    def player_forms(self) -> dict[int, str]:
        out = {c: f"角色 {c:#04x} 加入時的形態" for c in self.joined}
        for c, forms in self.promotions.items():
            out.update({f: f"角色 {c:#04x} 轉職後的形態" for f in forms})
        return out

    # ------------------------------------------------------------ units placed by the chapter data
    @cached_property
    def placed(self) -> dict[int, dict[int, list[str]]]:
        """Map -> form -> which records and events put it there."""
        out = {}
        for c in range(self.d.maps):
            forms = defaultdict(list)
            for r in self.s.placed_spawns(c):
                forms[r.char_id].append(f"地圖 {c} 出場紀錄 {r.index}（第 {r.group} 組）")
            out[c] = dict(forms)
        for func, name in FORM_REWRITES:
            v = self.id[name]                         # runtime_char.form_id is at +7
            at = self.p.find(func, rf"mov byte ptr \[e.. \+ 7\], ({v}|{v:#x})$")
            for c in range(self.s.chapters):
                if func in self.s.functions(c):
                    out[c].setdefault(self.id[name], []).append(f"事件改寫形態（{func} {at:#x}）")
        return out

    def forms(self, battle_only: bool) -> dict[int, list[str]]:
        """Every form drawn on a map; with battle_only, on a map where the player fights."""
        out = defaultdict(list)
        for f, why in self.player_forms.items():
            out[f].append(why)
        for c, forms in self.placed.items():
            if battle_only and c >= self.s.chapters:
                continue
            for f, why in forms.items():
                out[f] += why
        return dict(out)

    # ------------------------------------------------------------ spells
    @cached_property
    def learned(self) -> dict[int, dict[int, Known]]:
        """Player form -> spells it can know -> how."""
        growth = [r[10] for r in self.p.table("data_fd2_battle_character_growth_table", "<11B")]
        rows = [list(zip(r[::2], r[1::2])) for r in self.p.table("data_fd2_battle_spell_learning_table", "<12B")]
        top = 0x28                                    # LEVEL_MAX
        self.p.find("fd2_process_xp_and_level_up_for_char", r"cmp .*, 0x28$")

        def from_level(form: int, level: int) -> dict[int, Known]:
            i = growth[form]
            if i == NONE:
                return {}
            return {sp: Known(f"形態 {form:#04x} 升到 {lv} 級習得", j) for j, (lv, sp) in enumerate(rows[i])
                    if (lv, sp) != (NONE, NONE) and level < lv <= top}

        out = {}
        for c in self.joined:
            base = {s: Known(f"角色 {c:#04x} 加入時就會") for s in self.characters[c]["spells"]}
            base.update(from_level(c, self.characters[c]["level"]))
            out[c] = base
            for f in self.promotions.get(c, ()):
                out[f] = {**base, **from_level(f, 1)}
        return out

    @cached_property
    def spell_users(self) -> dict[int, dict[int, Known]]:
        """Form -> spells -> how it has them, player and placed units together."""
        out = {f: dict(v) for f, v in self.learned.items()}
        for c in range(self.s.chapters):
            for r in self.s.placed_spawns(c):
                for sp in r.spells:
                    out.setdefault(r.char_id, {}).setdefault(sp, Known(f"地圖 {c} 出場紀錄 {r.index}", placed=True))
        return out
