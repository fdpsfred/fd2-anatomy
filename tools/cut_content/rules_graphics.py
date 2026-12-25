"""Which pictures are ever drawn: FDOTHER.DAT, DATO.DAT, FIGANI.DAT, BG.DAT, TAI.DAT, FDSHAP.DAT, FDICON.B24,
the font, ANI.DAT and TITLE.DAT."""
from __future__ import annotations

from collections import Counter

import rules_sound
from kinds import Kind

LOAD = "fd2_load_dat_resource"
FACES, SETS = 4, 3                 # frames of a portrait; idle, attack and cast sheet of a form
IDLE, ATTACK, CAST = range(SETS)
TRANSPARENT_RUN = 0xD7             # a row of 24 transparent pixels in the 24x24 run code
SKILLS = {0x18, 0x1C, 0x1D, 0x1E}       # spells run by fd2_execute_special_attack_skill

UI, EFFECT, MENU, CURSOR = ("data_fd2_ui_anim_sprite_sheet_ptr", "data_fd2_resource_effect_sheet_ptr",
                            "data_fd2_menu_dialog_box_sprite_sheet_ptr", "data_fd2_cursor_highlight_sprite_sheet_ptr")
# Function, the instruction that shows which pictures it picks, the pictures. The index of a picture
# reached through its slot in the offset table is (displacement - 6) / 4.
UI_RULES = [
    ("fd2_play_dialog_open_animation", r"movsx eax, word ptr \[edx \+ 6\]", {0}, "對話框展開"),
    ("fd2_wait_for_input_dialog_with_blink", r"cmp esi, 0x14$", {0x12, 0x13}, "閃爍的游標"),
    ("fd2_render_status_screen_static_layout", r"add ebx, dword ptr \[ebx \+ 0x56\]", {0x14}, "狀態畫面底圖"),
    ("fd2_render_status_screen_static_layout", r"add ebx, dword ptr \[ebx \+ 0x5a\]", {0x15}, "狀態畫面底圖"),
    ("fd2_render_mini_char_status_panel", r"add eax, dword ptr \[eax \+ 0x5e\]", {0x16}, "小狀態框底圖"),
    ("fd2_render_horizontal_bar_segments", r"add edx, 2$", set(range(0x17, 0x1D)), "HP 與 MP 條"),
    ("fd2_render_number_white_when_full", r"mov eax, 0x1f$", set(range(0x1F, 0x2A)), "白色數字"),
    ("fd2_render_number_white_when_full", r"mov eax, 0x2a$", set(range(0x2A, 0x35)), "綠色數字"),
    ("fd2_render_full_char_stat_panel", r"mov al, 0x77$", set(range(0x77, 0x82)), "黃色數字"),
    ("fd2_render_full_char_stat_panel", r"mov esi, 0x36$", {0x35, 0x36}, "陣營旗"),
    ("fd2_render_full_char_stat_panel", r"lea eax, \[esi \+ 0x37\]", {0x37, 0x38, 0x39}, "狀態圖示"),
    ("fd2_render_inventory_item_grid", r"add eax, 3$", set(range(0x3B, 0x40)), "道具框"),
    ("fd2_play_death_animation_and_mark_dead", r"lea ebx, \[edi \+ 0x44\]", set(range(0x44, 0x50)), "倒下動畫"),
    ("fd2_run_full_turn_cycle", r"lea eax, \[esi \+ 0x53\]", set(range(0x53, 0x5C)), "回合數橫幅"),
    ("fd2_animate_floating_damage_queue", r"\+ eax\*4 \+ 6\]", set(range(0x5E, 0x77)), "浮起的數字與 MISS"),
    ("fd2_render_terrain_info_hud_panel", r"\[eax \+ 0x20e\]", {0x82}, "地形資訊底圖"),
    ("fd2_render_signed_modifier_with_icon", r"mov ebx, 0x84$", {0x83, 0x84}, "加減號"),
]
EFFECT_RULES = [
    ("fd2_animate_combat_panels_open", r"lea esi, \[ebx \+ 0x27\]", set(range(0x27, 0x31)), "戰鬥框展開"),
    ("fd2_animate_warp_portal_open_at", r"lea eax, \[esi \+ 0x72\]", set(range(0x72, 0x7D)), "傳送門"),
]
# FDOTHER.DAT entry -> rules for its pictures.
SHEET_RULES = {
    0x03: [("fd2_blit_animated_tile_at_pos", r"data_fd2_graphics_range_mark_remap_table_idx_lookup", set(range(11)), "移動範圍的閃爍"),
           ("fd2_play_spell_cast_sequence", r"cmp edi, 4$", set(range(0x0B, 0x17)), "施法時背景變色"),
           ("fd2_play_figani_animation_loop", r"\+ eax\*4 \+ 6\]", set(range(0x0B, 0x17)), "施法時背景變色")],
    0x07: [("fd2_render_title_menu_options", r"mov eax, 6$", set(range(1, 7)), "標題選單"),
           ("fd2_title_attract_and_main_menu", r"^push 0$ ; ^push ebx$ ; ^push 0x140$", {0}, "標題選單底圖")],
    0x09: [("fd2_animate_party_addition_with_appear_effect", r"cmp dword ptr \[esp \+ 0xc\], 0xc$", set(range(12)), "加入隊伍的特效")],
    0x12: [("fd2_tick_cast_anim_fire", r"_frame_counter_array\], 0x10$", set(range(0x10)), "施法動畫")],
    0x13: [("fd2_tick_cast_anim_blaze", r"add eax, 0xf$", set(range(0x1E)), "施法動畫")],
    0x16: [("fd2_tick_cast_anim_shock", r"_frame_counter_array\], 7$", set(range(14)), "施法動畫")],
    0x18: [("fd2_tick_cast_anim_thunderbolt", r"_frame_counter_array\], 6$", set(range(12)), "施法動畫")],
    0x1C: [("fd2_tick_cast_anim_holy_bolt", r"_frame_counter_array\], 8$", set(range(32)), "施法動畫")],
    0x20: [("fd2_tick_cast_anim_thunderclap", r"cmp eax, 0xa$", set(range(10)), "施法動畫")],
    0x22: [("fd2_play_chapter_21_hidden_stage_unlock_cinematic", r"cmp esi, 0x65$", set(range(0x65)), "隱藏關過場")],
    0x25: [("fd2_tick_cast_anim_divine_thunder", r"_frame_counter_array\], 5$", set(range(5)), "施法動畫")],
    0x27: [("fd2_tick_cast_anim_skyfire", r"_frame_counter_array\], 0xb$", set(range(33)), "施法動畫")],
    0x2C: [("fd2_tick_cast_anim_death_curse", r"mov eax, 0x3c$", set(range(31)), "施法動畫")],
    0x2D: [("fd2_chapter_event_handler_3d__ch26_ward_recruit", r"cmp ebx, 0x3b$", set(range(0x3B)), "過場")],
    0x36: [("fd2_play_game_ending_cinematic", r"^push ebx$ ; ^push 0$ ; ^push eax$", {0}, "結局"),
           ("fd2_play_game_ending_cinematic", r"push 9$", {9}, "結局"),
           ("fd2_play_game_ending_cinematic", r"cmp ebx, 0x6d$", set(range(0x0C, 0x6D)), "結局"),
           ("fd2_play_game_ending_cinematic", r"add edi, 5$", set(range(1, 9)), "結局")],
    0x3A: [("fd2_play_game_ending_cinematic", r"cmp ebx, 0x14$", set(range(0x14)), "結局")],
    0x4F: [("fd2_play_game_over_sequence", rf"^push {i}$ ; ^push ebx$", {i}, "遊戲結束") for i in (0, 1)],
    **{e: [("fd2_execute_summon_spell_cast", r"^movzx eax, byte ptr \[edi\]$ ; ^cmp ebx, eax$", None, "召喚動畫")] for e in range(0x41, 0x45)},
}
ENEMY_SHEETS = {0x14: 0x12, 0x15: 0x13, 0x17: 0x16, 0x19: 0x18, 0x1E: 0x1C, 0x21: 0x20, 0x26: 0x25, 0x2B: 0x27}
DRAGON_SHEETS = (0x1A, 0x1B)
# Atlas of the town screens -> functions that show it; each loads its own atlas.
ATLASES = {0x0C: ("fd2_run_town_shop_menu",), 0x1D: ("fd2_run_town_shop_menu",), 0x3F: ("fd2_run_town_shop_menu",),
           0x0E: ("fd2_run_town_church_menu",),
           0x0D: ("fd2_run_town_tavern_menu", "fd2_chapter_transition_menu", "fd2_main_menu_dispatcher")}
ATLAS_RULES = [
    ("fd2_run_town_shop_menu", r"push 0$", {0}, "底圖"),
    ("fd2_run_town_church_menu", r"push 0$", {0}, "底圖"),
    ("fd2_run_town_tavern_menu", r"push 0$", {0}, "底圖"),
    ("fd2_run_town_shop_menu", r"dword ptr \[.* \+ 0xa\]", {1}, "金錢框"),
    ("fd2_run_town_church_menu", r"dword ptr \[.* \+ 0xa\]", {1}, "金錢框"),
    ("fd2_run_revive_menu_main", r"dword ptr \[.* \+ 0xa\]", {1}, "金錢框"),
    ("fd2_blit_money_digit_sprite", r"add ebx, dword ptr \[ebx \+ 0xe\]", {2}, "金錢數字"),
    ("fd2_animate_town_menu_options_spread", r"lea edx, \[esi \+ esi \+ 3\]", {3, 5, 7, 9}, "選項"),
    ("fd2_render_town_menu_panels", r"add edi, 3$", set(range(3, 0x0B)), "選項"),
    ("fd2_render_town_menu_panels", r"add eax, 0xb$", {0x0B, 0x0C}, "向上箭頭"),
    ("fd2_render_town_menu_panels", r"add eax, 0xd$", {0x0D, 0x0E}, "向下箭頭"),
    ("fd2_render_town_menu_panels", r"\[eax \+ 0x4a\]", {0x11}, "沒有箭頭時的底圖"),
    ("fd2_render_shop_item_grid", r"push 0xf$", {0x0F}, "金幣圖示"),
    ("fd2_render_revive_members_grid", r"push 0xf$", {0x0F}, "金幣圖示"),
    ("fd2_open_shop_dialog_panel", r"\+ 0x46\]", {0x10}, "清單底圖"),
    ("fd2_save_slot_selector_ui", r"\+ 0x46\]", {0x10}, "清單底圖"),
    ("fd2_party_roster_single_select_loop", r"\+ 0x46\]", {0x10}, "清單底圖"),
    ("fd2_revive_member_select_loop", r"\+ 0x46\]", {0x10}, "清單底圖"),
    ("fd2_promote_member_select_loop", r"\+ 0x46\]", {0x10}, "清單底圖"),
    *[("fd2_render_party_roster_with_item_stat_preview", rf"\[eax \+ {6 + 4 * i:#x}\]", {i}, "裝備前後的能力")
      for i in range(0x12, 0x17)],
]
TRADE = "fd2_animate_shop_transaction_feedback"
TRADE_FIRST = 0x17


# ---------------------------------------------------------------- FDOTHER.DAT
def entries(sv) -> Kind:
    k = Kind(sv, "圖像條目", "FDOTHER.DAT 的條目", "查過 fd2_load_dat_resource 的每一個呼叫點與它們讀的資源編號表")
    for e in sv.d.entries("FDOTHER.DAT"):
        sheet = sv.d.fdother_sheet(e.index)
        k.add(e.index, f"FDOTHER.DAT 第 {e.index:#04x} 條", f"FDOTHER.DAT+{e.start:#x}",
              note=f"{len(e.data)} byte" + (f"，{sheet.layout}，{len(sheet.items)} 個" if sheet else ""))
    p = sv.p

    def values(func, i):
        got = {a.value for a in p.call_args(func, i)}
        if None in got:
            raise LookupError(f"{func} 的引數 {i} 有算出來的值，沒有規則")
        return got

    backgrounds = {int(i.args.split(", ")[1], 0) for i in p.code["fd2_load_chapter_background_layers"]
                   if i.op == "mov" and i.args.startswith("bl, 0x")}
    p.find("fd2_load_chapter_background_layers", r"inc ebp$")
    p.find("fd2_title_attract_and_main_menu", r"lea eax, \[esi \+ 0x45\]")
    p.find("fd2_execute_summon_spell_cast", r"add eax, 0x21$")
    p.find("fd2_run_town_shop_menu", r"mov esi, 0x3f$")
    summons = {s + 0x21 for s in sv.player_spells if s >= 0x20}
    tables = {"fd2_execute_summon_spell_cast": "data_fd2_battle_summon_spell_sfx_bank_index_table",
              "fd2_load_figani_sfx_bank": "data_fd2_audio_figani_sfx_bank_fdother_index_lut",
              "fd2_chapter_transition_menu": "data_fd2_chapter_town_picture_resource_table"}
    dynamic = {
        "fd2_load_chapter_background_layers": backgrounds | {b + 1 for b in backgrounds},
        "fd2_display_cinematic_image_with_fade": values("fd2_display_cinematic_image_with_fade", 0)
        | values("fd2_display_cinematic_image_with_fade", 1),
        "fd2_load_and_fade_in_cinematic_image": values("fd2_load_and_fade_in_cinematic_image", 2),
        "fd2_title_attract_and_main_menu": set(range(0x45, 0x4A)),
        "fd2_run_town_shop_menu": {0x0C, 0x1D, 0x3F},
        "fd2_play_spell_cast_sequence": set(spell_sheets(sv)) | set(
            p.table("data_fd2_battle_spell_intro_sfx_bank_index_table")),
        **{f: set(p.table(t)) for f, t in tables.items()}}
    dynamic["fd2_execute_summon_spell_cast"] |= summons
    archive = {a.call: a.text for a in p.call_args(LOAD, 0)}
    for a in p.call_args(LOAD, 2):
        if "fdother" not in archive[a.call]:
            continue
        func = a.func or "main"
        if a.value is None and func not in dynamic:
            raise LookupError(f"{func} {a.call:#x}：條目編號是算出來的，沒有規則")
        k.use(sorted({a.value} if a.value is not None else dynamic[func]), f"{func} {a.push:#x}",
              live=a.func is None or func in sv.reach)
    for s, e in enumerate(p.table(ENEMY_TABLE)):
        if not k.entries[e].refs:
            k.entries[e].reason = f"敵方施放法術 {s:#04x} 時才載入，沒有敵方單位會這個法術"
    return k


ENEMY_TABLE = "data_fd2_battle_spell_enemy_sprite_sheet_resource_table"


def spell_sheets(sv) -> dict[int, set[int]]:
    """FDOTHER.DAT entry of a spell animation -> spells that show it."""
    out: dict[int, set[int]] = {}
    player = sv.p.table("data_fd2_battle_spell_player_side_sprite_sheet_resource_table")
    enemy = sv.p.table(ENEMY_TABLE)
    sv.p.find("fd2_play_spell_cast_sequence", r"^movzx eax, byte ptr \[eax \+ 6\]$ ; ^test eax, eax$ ; ^jne ")  # team 0: enemy
    for team in sv.u.team.values():
        shown = {s for v in sv.cinematic_spells(team).values() for s in v}
        for s, e in enumerate(enemy if team == sv.u.team["TEAM_ENEMY"] else player):
            if s in shown:
                out.setdefault(e, set()).add(s)
    return out


def _dragon_frames(sheet) -> set[int]:
    """fd2_tick_cast_anim_flame_dragon: 0..9 and 0xF.. while casting, 0xA.. for the 10 closing ticks."""
    out, left, i = set(range(0, 10)) | set(range(0x0F, 0x12)), 10, 0x0A
    while left > 0:
        out.add(i)
        left -= max(sheet.items[i].data[6], 1)
        i += 1
    return out


def sheets(sv) -> Kind:
    k = Kind(sv, "圖集格", "FDOTHER.DAT 圖集裡的圖", "查過所有用這個圖集的繪圖呼叫與直接讀 offset 表的指令")
    p = sv.p
    sounds = rules_sound.banks(sv)
    used_entries = {i for i, e in sv.entry_kind.entries.items() if e.refs}
    for e in range(sv.d.count("FDOTHER.DAT")):
        s = sv.d.fdother_sheet(e)
        if s and e not in sounds:
            for i in s.items:
                k.add((e, i.index), f"第 {e:#04x} 條圖集第 {i.index:#04x} 格", f"FDOTHER.DAT+{i.start:#x}",
                      note=f"{len(i.data)} byte", empty=not i.data, group=e, title=f"第 {e:#04x} 條圖集的格")

    def apply(e, rules, only=None):
        for func, pattern, frames, why in rules:
            if only is None or func in only:
                k.rule([(e, i) for i in (range(len(sv.d.fdother_sheet(e).items)) if frames is None else frames)],
                       func, pattern, why)

    def immediates(e, sheet, callee, s, i):
        shown = {a.call for a in p.call_args(callee, s) if sheet in a.text}
        for a in p.call_args(callee, i):
            if a.call in shown and a.value is not None:
                k.use([(e, a.value)], f"{a.func} {a.push:#x}", live=a.func in sv.reach)

    for callee, s, i in (("fd2_blit_sheet_sprite_at_offset", 2, 3), ("fd2_blit_indexed_sprite_rle", 2, 3),
                         ("fd2_alloc_and_blit_indexed_sprite_chunk", 0, 5)):
        immediates(0x05, UI, callee, s, i)
        immediates(0x06, EFFECT, callee, s, i)
    for a in p.call_args("fd2_animate_phase_banner_slide_in", 0):
        k.use([(0x05, a.value)], f"{a.func} {a.push:#x}")
    apply(0x05, UI_RULES)
    apply(0x06, EFFECT_RULES)
    for a in p.call_args("fd2_blit_24x24_at_window_relative_pos", 2):
        k.use([(0x01, a.value)], f"{a.func} {a.push:#x}", live=a.func in sv.reach)

    # spell impacts, weapon scripts and the full-screen flash of the effect sheet
    first = p.table("data_fd2_animation_spell_impact_first_sprite_table")
    count = p.table("data_fd2_animation_spell_frame_count_table")
    for s in sorted(sv.impact_spells):
        k.rule([(0x06, first[s] + i) for i in range(count[s])], "fd2_animate_spell_impact_per_target",
               r"\+ eax\*4 \+ 6\]", f"法術 {s:#x} 的命中動畫")
    for t, sprite, _ in sv.weapon_steps:
        k.rule([(0x06, sprite)], "fd2_animate_attack_hit_sequence", r"\[edi \+ eax\*2 \+ 1\]",
               f"武器類型 {t:#x} 的動畫腳本")
    for a in p.call_args("fd2_composite_chars_with_spell_effect_overlay", 3):
        k.use([(0x06, a.value)], f"{a.func} {a.push:#x}", live=a.func in sv.reach)

    # cross menus: three pictures per option (two blinking, one disabled)
    options: dict[int, str] = {}
    toggles = "data_fd2_ui_game_options_menu_slots_template"           # its values are computed again before use
    for name in p.ghidra.addresses:
        if name.startswith("data_fd2_ui_") and name.endswith("_template") and "menu" in name and "state" not in name \
                and name != toggles:
            options.update({g: name for g in p.table(name, "<i")})
    prompt = "data_fd2_dialog_prompt_expand_template"
    options.update({g: prompt for g in p.table(prompt, "<i")})
    loop = "fd2_game_options_menu_loop"                 # on and off picture of each option: base + (flag == 0)
    p.find(loop, r"^sete al$ ; ^movzx eax, al$ ; ^add eax, ")
    for i in p.code[loop]:
        if i.op == "add" and i.args.startswith("eax, "):
            g = int(i.args.split(", ")[1], 0)
            options.update({g: f"{loop} {i.addr:#x}", g + 1: f"{loop} {i.addr:#x}"})
    for g, name in options.items():
        k.use([(0x02, 3 * g), (0x02, 3 * g + 1)], name)
    for func, pattern, template, slot in DISABLED:
        g = p.table(template, "<i")[slot]
        k.rule([(0x02, 3 * g + 2)], func, pattern, "停用的選項")

    for e, rules in SHEET_RULES.items():
        if e in used_entries:
            apply(e, rules)
    for enemy, same in ENEMY_SHEETS.items():
        if enemy in used_entries:
            apply(enemy, SHEET_RULES[same])
    for e in used_entries & set(DRAGON_SHEETS):
        k.rule([(e, i) for i in _dragon_frames(sv.d.fdother_sheet(e))], "fd2_tick_cast_anim_flame_dragon",
               r"sprite_idx\], 0xa$", "施法動畫")

    roots = {f for v in ATLASES.values() for f in v}
    p.find(TRADE, r"lea eax, \[ebx \+ 0x17\]")
    shop = {0x0C: 1, 0x1D: 3, 0x0E: 4, 0x3F: 5}        # town_menu_option whose branch of TRADE draws the atlas
    for e, owners in ATLASES.items():
        run = p.closure(owners, roots - set(owners))
        apply(e, ATLAS_RULES, run)
        if e in shop:
            p.find(TRADE, rf"_town_menu_cursor\], {shop[e]}$")
            p.find(TRADE, rf"cmp ebx, {TRADE_FRAMES[e]}$" if TRADE_FRAMES[e] > 1 else r"push 0x17$")
            n = len(sv.d.fdother_sheet(e).items) - TRADE_FIRST
            shown = TRADE_FRAMES[e]
            if shown > n:
                raise ValueError(f"第 {e:#x} 條圖集只有 {n} 格交易動畫")
            k.use([(e, TRADE_FIRST + i) for i in range(shown)], f"交易動畫（{TRADE}）")

    pictures = {(e, i.index): i.data for e in range(sv.d.count("FDOTHER.DAT"))
                if (s := sv.d.fdother_sheet(e)) for i in s.items}
    for (sheet, _), e in k.entries.items():
        e.reason = sv.entry_kind.entries[sheet].reason
    used = {pictures[key]: key for key, e in k.entries.items() if e.refs}
    for key, e in k.entries.items():
        if not e.refs and pictures[key] in used:
            e.note = "{:#x} 和有用到的第 {:#04x} 條第 {:#x} 格內容相同".format(key[1], *used[pictures[key]])
    return k


# frames of the trade animation: the loop limit of the branch in fd2_animate_shop_transaction_feedback
TRADE_FRAMES = {0x0C: 5, 0x1D: 1, 0x0E: 9, 0x3F: 7}
DISABLED = [
    ("fd2_player_inline_action_menu_dispatch", r"mov dword ptr \[eax\], 1$", "data_fd2_ui_inline_action_menu_template", 0),
    ("fd2_player_inline_action_menu_dispatch", r"mov dword ptr \[eax \+ 4\], 1$", "data_fd2_ui_inline_action_menu_template", 1),
    ("fd2_player_inline_action_menu_dispatch", r"mov dword ptr \[eax \+ 8\], 1$", "data_fd2_ui_inline_action_menu_template", 2),
    ("fd2_field_menu_status_save_load_quit_dispatch", r"mov dword ptr \[esp \+ 4\], 1$",
     "data_fd2_ui_field_status_save_load_quit_menu_template", 1),
    ("fd2_field_menu_status_save_load_quit_dispatch", r"mov dword ptr \[esp \+ 8\], 1$",
     "data_fd2_ui_field_status_save_load_quit_menu_template", 2),
    ("fd2_item_command_menu_dispatch", r"mov dword ptr \[esp \+ 0x48\], 1$", "data_fd2_ui_item_command_menu_template", 1),
]


# ---------------------------------------------------------------- portraits
def _one_colour(picture: bytes) -> bool:
    """A portrait that is one flat colour: width, height, then runs FF colour, FF colour, ..."""
    return len(set(picture[4:])) <= 3 and len(set(picture[5::2])) == 1


def portraits(sv) -> Kind:
    k = Kind(sv, "頭像", "DATO.DAT 的頭像與表情", "查過 fd2_dialog_open_speaker_portrait、狀態畫面、結局與每一頁顯示文字的頭像控制碼")
    n = sv.d.count("DATO.DAT")
    for i in range(n):
        for f in sv.d.portrait_frames(i):
            k.add((i, f.index), f"頭像 {i:#04x} 表情 {f.index}", f"DATO.DAT+{f.start:#x}", group=i,
                  title=f"頭像 {i:#04x} 的表情", note=f"{len(f.data)} byte", empty=_one_colour(f.data))
    if 0 not in {a.value for a in sv.p.call_args("fd2_paint_portrait_to_dialog_area", 0)}:
        raise LookupError("沒有畫表情 0 的呼叫")
    faces = {1: ("fd2_portrait_blink_animation_step", r"cmp eax, 3$"),
             3: ("fd2_wait_for_input_dialog_with_blink", r"push 3$")}
    for f, pattern in faces.values():
        sv.p.find(f, pattern)

    def show(form, why):
        k.use([(form, f) for f in range(FACES)], why)

    for form, why in sv.u.forms(battle_only=True).items():      # any unit on the field: status screen, end of a status
        show(form, f"狀態畫面與狀態結束的訊息：{why[0]}")
    for a in sv.p.call_args("fd2_dialog_open_speaker_portrait", 0):
        if a.value is not None:
            show(a.value, f"{a.func} {a.push:#x}")
    for a in sv.p.call_args("fd2_show_portrait_dialog_with_input", 0):
        show(a.value, f"{a.func} {a.push:#x}")
    for i, form in enumerate(sv.p.table("data_fd2_ui_town_menu_speaker_portrait_id_table")):
        if form or i == 0:
            show(form, f"data_fd2_ui_town_menu_speaker_portrait_id_table[{i}]")
    for entry, page in sorted(sv.pages_shown):
        for t in sv.d.tokens(entry, page):
            if t.name.startswith("SPEAKER") and t.name.endswith("BY_CHAR_ID"):
                c = t.args[0]
                for form in ({c} if c not in sv.u.promotions else {c, *sv.u.promotions[c]}):
                    if form < n:
                        show(form, f"FDTXT.DAT 第 {entry} 條第 {page:#x} 頁的頭像控制碼")
            elif t.name.startswith("SPEAKER") and entry > sv.s.chapters:      # every unit of a battle is shown already
                units = sv.s.units_in_order(entry - 1)
                show(units[t.args[0]].char_id, f"FDTXT.DAT 第 {entry} 條第 {page:#x} 頁的頭像控制碼（單位 {t.args[0]}）")
    return k


# ---------------------------------------------------------------- FIGANI.DAT
HOLD_COUNT, KIND = 6, 4            # bytes of anim_frame
CREDITS = "data_fd2_chapter_ending_credit_roll_{}_form_id_table"


def poses(sv) -> tuple[dict[int, dict[int, str]], dict[int, set[int]]]:
    """Pose sheet of FIGANI.DAT -> frame -> why it is shown; and the frames whose sample is played."""
    p, team = sv.p, sv.u.team
    shown: dict[int, dict[int, str]] = {}
    heard: dict[int, set[int]] = {}

    def show(form, kind, why, frames=None, held=True, sound=False):
        """held: each frame is drawn hold count times, so 0 hides it; else it is drawn once, then held."""
        sheet, pose = SETS * form + kind, sv.d.pose_sheet(SETS * form + kind)
        out = shown.setdefault(sheet, {})
        if pose:
            frames = range(len(pose.frames)) if frames is None else frames
            if sound:                 # the sample starts before the frame is drawn
                heard.setdefault(sheet, set()).update(frames)
            for i in frames:
                if not held or pose.frames[i].data[HOLD_COUNT] or kind == ATTACK and pose.lead_in and i < pose.first_part:
                    out.setdefault(i, why)

    forms = sv.u.forms(battle_only=True)
    armed = {f: f"角色 {f:#04x} 可以裝備武器" for f in sv.u.player_forms}
    beams = {}
    first_armor = p.enum("item_type")["ITEM_TYPE_CLOTHES"]
    p.find("fd2_ai_score_physical_attack", r"^call fd2_find_equipped_item_by_kind ; .* ; ^cmp eax, -1$")
    p.find("fd2_check_can_counter_attack", r"^call fd2_find_equipped_item_by_kind")
    p.find("fd2_execute_ai_item_use", r"^cmp eax, 0x10$ ; ^jge ")
    # the frame loop goes on from the number of targets, which the caller left in edi: at least 1
    p.find("fd2_execute_ai_item_use", r"^call fd2_compute_aoe_targets ; ^add esp, 0x18$ ; ^mov edi, eax$")
    p.find("fd2_play_figani_char_intro_animation", r"^inc edi$ ; ^movzx ebx, byte ptr \[esi\]$ ; ^cmp edi, ebx$")
    for c, r in sv.battle_spawns():
        for i in r.items:
            kind, range_max, use_effect, cast_range = (sv.item_rows[i][k] for k in (0, 8, 9, 11))
            if kind < first_armor and range_max:         # range 0 reaches no unit
                armed.setdefault(r.char_id, f"地圖 {c} 出場紀錄 {r.index} 有武器")
            if use_effect and cast_range >= 0x10:        # a straight line
                beams.setdefault(r.char_id, f"地圖 {c} 出場紀錄 {r.index} 使用道具 {i:#04x}")
    for f, why in forms.items():
        show(f, IDLE, why[0])
    for f, why in armed.items():
        show(f, ATTACK, why, sound=True)
    for f, why in beams.items():
        if pose := sv.d.pose_sheet(SETS * f + ATTACK):
            show(f, ATTACK, why, range(1, len(pose.frames)), held=False, sound=True)

    # spells: up to first_part, then the first and the last frame; an empty cast sheet gives the attack sheet
    p.find("fd2_play_figani_animation_loop", r"^movzx e.., byte ptr \[e.. \+ 2\]$")
    p.find("fd2_execute_special_attack_skill", r"^movzx eax, byte ptr \[eax\]$ ; ^cmp eax, dword ptr \[esp \+ 0xb8\]$")
    p.find("fd2_play_spell_cast_sequence", r"^movzx eax, byte ptr \[eax\]$ ; ^dec eax$")
    for t in team.values():
        for f, spells in sv.cinematic_spells(t).items():
            if spells & SKILLS and t == team["TEAM_PLAYER"]:            # the player's branch into the skills
                show(f, CAST, f"形態 {f:#04x} 的特技", sound=True)
            if any(s < 0x0A for s in spells):
                kind = CAST if sv.d.pose_sheet(SETS * f + CAST) else ATTACK
                if pose := sv.d.pose_sheet(SETS * f + kind):
                    last = len(pose.frames) - 1
                    show(f, kind, f"形態 {f:#04x} 施法", {*range(pose.first_part), 0, last})

    # the ending: the roll call of the party, then twenty duels without weapons or sound
    p.find("fd2_play_final_chapter_30_ending", r"^cmp edi, eax$")
    for f in sv.u.player_forms:
        show(f, IDLE, "結局的隊員介紹")
        if pose := sv.d.pose_sheet(SETS * f + ATTACK):
            show(f, ATTACK, "結局的隊員介紹", range(pose.first_part), held=False)
    ending, duel = "fd2_play_game_ending_cinematic", "fd2_execute_combat_hit_cinematic"
    p.find(duel, r"scripted_cinematic_mode_or_terrain_idx\], 1$")
    if 1 in p.table("data_fd2_chapter_ending_credit_roll_terrain_table"):
        raise ValueError("結局的地形編號 1 會讓上排的攻擊提早結束")
    for row in ("top", "bottom"):
        table = CREDITS.format(row)
        p.find(ending, table)
        for f in p.table(table):
            show(f, IDLE, table)
            if pose := sv.d.pose_sheet(SETS * f + ATTACK):
                first = pose.first_part if pose.lead_in else 0
                hits = sum(bool(x.data[KIND]) for x in pose.frames) or 1
                seen = [i for i in range(first, len(pose.frames)) if pose.frames[i].data[KIND]]
                early = row == "bottom" and len(seen) >= hits         # it returns after the last hit
                show(f, ATTACK, table, range(seen[hits - 1] + 1 if early else len(pose.frames)))
    return shown, heard


def pose_frames(sv) -> Kind:
    k = Kind(sv, "戰鬥圖", "FIGANI.DAT 的畫格", "這個形態不會出現在戰鬥畫面或沒有武器，或施法圖的這一格沒有法術或特技會播放")
    names = ("待機", "攻擊", "施法")
    for sheet in range(sv.d.count("FIGANI.DAT")):
        form, kind = divmod(sheet, SETS)
        pose, label = sv.d.pose_sheet(sheet), f"形態 {form:#04x} 的{names[kind]}圖（第 {sheet} 條）"
        if pose is None:
            k.add((None, sheet), label, f"FIGANI.DAT+{sv.d.entry('FIGANI.DAT', sheet).start:#x}", empty=True,
                  group=("empty", kind), title=f"{names[kind]}圖是空的條目")
            if sheet in sv.poses_shown:
                k.use([(None, sheet)], sv.u.forms(battle_only=True)[form][0])
            continue
        for f in pose.frames:
            k.add((sheet, f.index), f"{label}第 {f.index} 格", f"FIGANI.DAT+{f.start:#x}", group=sheet,
                  title=f"{label}的格", note=f"共 {len(pose.frames)} 格")
        for i, why in sv.poses_shown.get(sheet, {}).items():
            k.use([(sheet, i)], why)
        for f in pose.frames:
            if f.index not in sv.poses_shown.get(sheet, {0: ""}) and not f.data[HOLD_COUNT]:
                k.entries[sheet, f.index].reason = "停留次數是 0，戰鬥畫面不畫這一格"
            elif kind == ATTACK and f.index not in sv.poses_shown.get(sheet, {f.index: ""}):
                k.entries[sheet, f.index].reason = "會播放這張攻擊圖的場合都不播這一格，這一格被跳過"
    return k


# ---------------------------------------------------------------- battle backgrounds
def backgrounds(sv) -> list[Kind]:
    bg = Kind(sv, "戰鬥背景", "BG.DAT", "沒有任何戰鬥地圖的格子、預設地形表或結局地形表用這個地形")
    tai = Kind(sv, "戰鬥平台", "TAI.DAT", bg.absence)
    for k in (bg, tai):
        rows = sv.d.entries(k.data)
        blank, _ = Counter(e.data for e in rows).most_common(1)[0]        # the 10x3 picture repeated in unused slots
        for e in rows:
            empty = e.data == blank
            k.add(e.index, f"{k.data} 第 {e.index} 條", f"{k.data}+{e.start:#x}", empty=empty,
                  note=f"{len(e.data)} byte", group="empty" if empty else None, title=f"{k.data} 的空條目")
    terrain: dict[int, str] = {}
    for c in range(sv.s.chapters):
        attrs = sv.d.tile_attributes(sv.d.setup(c).tile_set)
        for word, _, _, at in sv.d.tile_map(c)[2]:
            _, cls, ground, _ = attrs[word & 0x3FF]
            if ground and cls not in sv.s.walls:
                terrain.setdefault(ground, f"地圖 {c} 的格子 FDFIELD.DAT+{at:#x}")
    for t in ("data_fd2_chapter_combat_cinematic_default_terrain_table", "data_fd2_chapter_ending_credit_roll_terrain_table"):
        for i, g in enumerate(sv.p.table(t)):
            terrain.setdefault(g, f"{t}[{i}]")
    for g, why in terrain.items():
        bg.use([g], why)
        tai.use([g], why)
    for f in ("fd2_execute_special_attack_skill", "fd2_play_full_combat_cinematic", "fd2_play_class_promotion_cinematic"):
        bg.rule([0, 1, 2], f, r"battle_special_cinematic_bg_layers", "特技的捲動背景")
    tai.rule([3], "fd2_play_figani_char_intro_animation", r"push 3$", "沒有平台時的空圖")
    return [bg, tai]


# ---------------------------------------------------------------- map pictures
def icons(sv) -> Kind:
    k = Kind(sv, "地圖圖示", "FDICON.B24", "這個形態不會被放到任何地圖上")
    for i in sv.d.icons:
        form, frame = divmod(i.index, 12)
        k.add((form, frame), f"形態 {form:#04x} 的地圖圖示第 {frame} 格", f"FDICON.B24+{i.start:#x}", group=form,
              title=f"形態 {form:#04x} 的地圖圖示", note=f"{len(i.data)} byte", empty=set(i.data) == {TRANSPARENT_RUN})
    for form, why in sv.u.forms(battle_only=False).items():
        k.use([(form, i) for i in range(12)], why[0])
    return k


def _tile_frames(word: int, flags: int) -> set[int]:
    """The pictures one tile word shows: fd2_composite_battle_tile_map, and the layer over the units."""
    if flags & 0x08:
        base = {0, 2}
    elif flags & 0x14:
        base = {0, 1}
    else:
        base = {0}
    if flags & 0x80:                                   # second layer drawn over the units
        base |= {1, 3} if flags & 0x08 else {1}
    return {word + i for i in base}


def tiles(sv) -> Kind:
    k = Kind(sv, "圖磚", "FDSHAP.DAT 的圖磚", "這組圖磚的地圖沒有任何格子用到，動畫與開過的寶箱也沒有")
    for f, pattern in (("fd2_composite_battle_tile_map", r"test al, 8$"), ("fd2_composite_battle_tile_map", r"test al, 0x10$"),
                       ("fd2_composite_battle_tile_map", r"test al, 4$"), ("fd2_blit_animated_tile_at_pos", r"test bl, 8$"),
                       ("fd2_blit_animated_tile_at_pos", r"test bl, 0x80$")):
        sv.p.find(f, pattern)
    sv.p.find("fd2_tick_tile_event_animations", r"^inc word ptr")
    sets = {}
    for c in range(sv.d.maps):
        sets.setdefault(sv.d.setup(c).tile_set, []).append(c)
    if set(sets) != set(range(sv.d.count("FDSHAP.DAT") // 2)):
        raise ValueError("有地圖不用的圖磚組")
    for s, users in sorted(sets.items()):
        images, attrs = sv.d.tile_images(s), sv.d.tile_attributes(s)
        for i in images:
            k.add((s, i.index), f"第 {s} 組第 {i.index} 張圖磚", f"FDSHAP.DAT+{i.start:#x}", group=s,
                  title=f"第 {s} 組圖磚的", empty=not i.data, note=f"{len(i.data)} byte")
        for c in users:
            for word, _, _, at in sv.d.tile_map(c)[2]:
                w = word & 0x3FF
                words = {w} | ({w + 1} if attrs[w][0] & 0x60 == 0x20 else set())
                for x in words:
                    for t in _tile_frames(x, attrs[x][0]):
                        if (s, t) in k.entries and not k.entries[s, t].refs:
                            k.use([(s, t)], f"地圖 {c} 的格子 FDFIELD.DAT+{at:#x}")
    return k


def glyphs(sv) -> Kind:
    k = Kind(sv, "字模", "FDOTHER.DAT 第 0x04 條的字模", "會顯示的文字頁都沒有用到")
    entry = 4
    chars = sv.glyph_chars
    for g in sv.d.glyphs(entry):
        k.add(g.index, f"字模 {g.index:#05x}「{chars.get(g.index, '?')}」", f"FDOTHER.DAT+{g.start:#x}",
              group="glyph", title="字模", note=f"「{chars.get(g.index, '?')}」")
    for e, page in sorted(sv.pages_shown):
        for t in sv.d.tokens(e, page):
            if t.name == "GLYPH" and not k.entries[t.value].refs:
                k.use([t.value], f"FDTXT.DAT 第 {e} 條第 {page:#x} 頁")
    k.rule(range(10), "fd2_display_dialog_scene", r"sprintf|itoa|0xfffa$", "文字中的數字")
    return k


def films(sv) -> list[Kind]:
    ani = Kind(sv, "片頭與結局動畫", "ANI.DAT", "查過 fd2_play_ani_file_animation_sequence 的每一個呼叫點")
    for e in sv.d.entries("ANI.DAT"):
        ani.add(e.index, f"ANI.DAT 第 {e.index} 條", f"ANI.DAT+{e.start:#x}", note=f"{len(e.data)} byte")
    for f in ("fd2_play_ani_file_animation_sequence", "fd2_load_and_fade_in_cinematic_image"):
        for a in sv.p.call_args(f, 0):
            if a.value is not None:
                ani.use([a.value], f"{a.func} {a.push:#x}", live=a.func in sv.reach)
    title = Kind(sv, "TITLE.DAT 的圖", "TITLE.DAT", "FD2.LE 裡沒有這個檔名，程式不開這個檔")
    same = {i.data: i.index for i in sv.d.fdother_sheet(7).items}
    for e in sv.d.entries("TITLE.DAT"):
        title.add(e.index, f"TITLE.DAT 第 {e.index} 條", f"TITLE.DAT+{e.start:#x}",
                  note=f"內容與 FDOTHER.DAT 第 0x07 條第 {same[e.data]} 格相同" if e.data in same else f"{len(e.data)} byte")
    return [ani, title]


def survey(sv) -> list[Kind]:
    return [sv.entry_kind, sheets(sv), portraits(sv), pose_frames(sv), *backgrounds(sv), icons(sv), tiles(sv),
            glyphs(sv), *films(sv)]
