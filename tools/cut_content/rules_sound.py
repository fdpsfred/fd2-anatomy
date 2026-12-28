"""Which music tracks and which samples of the FDOTHER.DAT sound banks are ever played."""
from __future__ import annotations

from kinds import Kind

PLAYERS = ("fd2_play_sfx_with_handle", "fd2_play_sfx_sample_from_bank")
STOP = -1
PLACEHOLDER = 3                    # size of an empty archive entry
CAST_BANK = "data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr"
SPELL_BANK = "data_fd2_audio_spell_sfx_bank_buf_ptr"
FIGANI_BANK = "data_fd2_audio_figani_sfx_bank_buf_ptr"
IMPACT_SFX = "data_fd2_animation_spell_sfx_id_table"
SCRIPTS = "data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21"
UI_BANK, ATTACK_BANK, HIT_BANK, CH25_BANK = 0x1F, 0x40, 0x50, 0x58
# Banks loaded by one function into a local variable: loader -> entry.
LOCAL_BANKS = {"fd2_title_attract_and_main_menu": 0x4D, "fd2_play_ani_file_animation_sequence": 0x4E,
               "fd2_animate_warp_teleport_char": 0x51, "fd2_animate_party_addition_with_appear_effect": 0x5F}


def music(sv) -> Kind:
    k = Kind(sv, "音樂", "FDMUS.DAT 的曲目", "查過 fd2_set_bgm_track_with_fade 的每一個呼叫點與兩張章節配樂表")
    for e in sv.d.entries("FDMUS.DAT"):
        k.add(e.index, f"曲目 {e.index}", f"FDMUS.DAT+{e.start:#x}", empty=len(e.data) <= PLACEHOLDER)
    tables = ("data_fd2_audio_per_chapter_player_turn_bgm_track", "data_fd2_audio_per_chapter_enemy_turn_bgm_track")
    dynamic = {"fd2_load_save_and_init_engine", "fd2_run_full_turn_cycle", "main", "fd2_main_menu_dispatcher"}
    for a in sv.p.call_args("fd2_set_bgm_track_with_fade", 0):
        if a.value == STOP:
            continue
        if a.value is not None:
            k.use([a.value], f"{a.func} {a.push:#x}", live=a.func in sv.reach)
        elif a.func == "fd2_chapter_transition_menu":
            sv.p.find(a.func, r"cmp edx, 0x22$")         # scan code of G
            sv.p.find(a.func, r"cmp eax, 0xa$")
            k.use(range(10), f"城鎮畫面的 G 鍵輪播 0 到 9（{a.func} {a.push:#x}）")
        elif a.func not in dynamic:
            raise LookupError(f"{a.func} {a.call:#x}：曲目是算出來的，沒有規則")
    for t in tables:
        if not set(sv.p.users(t)) <= dynamic:
            raise LookupError(f"{t} 有沒列入的使用者：{sorted(sv.p.users(t))}")
        for c, track in enumerate(sv.p.table(t)):
            k.use([track], f"{t}[{c}]")
    return k


def script_steps(sv, weapon_types) -> list[tuple[int, int, int]]:
    """(weapon type, sprite, sfx) of every step of the weapon scripts."""
    img, out = sv.p.img, []
    ptrs = sv.p.table(SCRIPTS, "<I")
    for t in sorted(weapon_types):
        a = ptrs[t]
        out += [(t, img[a + 1 + 2 * i], img[a + 2 + 2 * i]) for i in range(img[a])]
    return out


def bank_tables(sv) -> tuple[list[int], list[int], list[int]]:
    """Banks by spell, by summon spell and by the bank id of a FIGANI.DAT sheet."""
    return tuple(sv.p.table(t) for t in ("data_fd2_battle_spell_intro_sfx_bank_index_table",
                                         "data_fd2_battle_summon_spell_sfx_bank_index_table",
                                         "data_fd2_audio_figani_sfx_bank_fdother_index_lut"))


def banks(sv) -> set[int]:
    """FDOTHER.DAT entries that are sound banks."""
    loaded = {(a.func, a.value) for a in sv.p.call_args("fd2_load_dat_resource", 2)}
    for func, b in (*LOCAL_BANKS.items(), ("fd2_chapter_25_init", CH25_BANK)):
        if (func, b) not in loaded:
            raise LookupError(f"{func} 沒有載入第 {b:#x} 條")
    if not {b for b in (UI_BANK, ATTACK_BANK, HIT_BANK)} <= {b for _, b in loaded}:
        raise LookupError("共用的音效庫沒有被載入")
    return {UI_BANK, ATTACK_BANK, HIT_BANK, *LOCAL_BANKS.values()}.union(*bank_tables(sv))


def samples(sv) -> Kind:
    k = Kind(sv, "音效", "FDOTHER.DAT 音效庫的取樣", "查過兩個播放函式的每一個呼叫點、法術與武器動畫的音效欄位")
    intro, summon, figani = bank_tables(sv)
    for b in sorted(banks(sv)):
        for s in sv.d.fdother_sheet(b).items:
            k.add((b, s.index), f"第 {b:#04x} 條音效庫的取樣 {s.index}", f"FDOTHER.DAT+{s.start:#x}",
                  note=f"{len(s.data)} byte", empty=not s.data)
    phases = [sv.p.symbol(a) for a in
              sv.p.table("data_fd2_battle_spell_cast_cinematic_phase_handler_table", "<I")]
    bank_text = {call: names for f in PLAYERS for call, names in sv.p.arg_symbols(f, 0).items()}
    impacts = sv.p.table(IMPACT_SFX)
    for f in PLAYERS:
        for a in sv.p.call_args(f, 1):
            if a.value == STOP:
                continue
            live = a.func in sv.reach
            where = f"{a.func} {a.push:#x}"
            for bank in bank_text[a.call]:
                if a.func in LOCAL_BANKS:
                    b = LOCAL_BANKS[a.func]
                    value = {a.value} if a.value is not None else _local_values(sv, a.func)
                    k.use([(b, v) for v in value], where, live)
                elif bank == "data_fd2_audio_fdother_sfx_bank_buf_ptr":
                    k.use([(UI_BANK, a.value)], where, live)
                elif a.func == "fd2_chapter_25_init":          # loads bank 0x58 into the spell bank pointer
                    k.use([(CH25_BANK, a.value)], where, live)
                elif bank == SPELL_BANK:
                    if a.value is not None:
                        k.use([(HIT_BANK, a.value)], where, live)
                    else:
                        for sp in sorted(sv.impact_spells):
                            if impacts[sp]:
                                k.use([(HIT_BANK, impacts[sp])], f"法術 {sp:#x} 的命中音效（{where}）", live)
                elif bank == "data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr":
                    if a.value is not None:
                        k.use([(ATTACK_BANK, a.value)], where, live)
                    else:
                        for t, _, sfx in sv.weapon_steps:
                            if sfx != 0xFF:
                                k.use([(ATTACK_BANK, sfx)], f"武器類型 {t:#x} 的動畫腳本（{where}）", live)
                elif bank == CAST_BANK:
                    if a.func in phases:
                        values = {a.value} if a.value is not None else _local_values(sv, a.func)
                        k.use([(intro[phases.index(a.func)], v) for v in values], where, live)
                    elif a.func == "fd2_execute_summon_spell_cast":
                        two = a.value == 2               # only in the branches of spell 0x20 and 0x23
                        for s in (0x20, 0x23) if two else ():
                            sv.p.find(a.func, rf"cmp dword ptr \[esp \+ 0x50\], {s:#x}$")
                        k.use([(b, a.value) for b in ((summon[0], summon[3]) if two else summon)], where, live)
                    elif a.func == "fd2_play_figani_animation_loop":
                        # called by the spell cinematic and by the summon cinematic, each with its own bank
                        k.use([(b, a.value) for b in (*intro, *summon)], where, live)
                    else:
                        raise LookupError(f"{where}：施法音效庫沒有規則")
                elif a.value is None or bank == FIGANI_BANK or a.func == "fd2_execute_combat_hit_cinematic":
                    if a.func not in FIGANI_PLAYERS:
                        raise LookupError(f"{where}：取樣編號是算出來的，沒有規則")
                    if a.value is not None:
                        k.use([(b, a.value) for b in figani], f"沒打中的音效（{where}）", live)
                else:
                    raise LookupError(f"{where}：音效庫 {bank} 沒有規則")
    for sheet, frames in sv.poses_heard.items():
        pose = sv.d.pose_sheet(sheet)
        if pose and pose.sfx_bank:
            b = figani[pose.sfx_bank - 1]
            for fr in sorted(frames):
                if pose.sfx[fr]:
                    k.use([(b, pose.sfx[fr])], f"FIGANI.DAT 第 {sheet} 條第 {fr} 格")
    return k


FIGANI_PLAYERS = {"fd2_execute_special_attack_skill", "fd2_play_figani_char_intro_animation",
                  "fd2_play_figani_animation_loop", "fd2_execute_combat_hit_cinematic"}
# Sample numbers that reach the call in a register, not as an immediate:
# function -> instruction that fixes the value, values.
LOCAL_VALUES = {
    "fd2_play_ani_file_animation_sequence": (r"test esi, esi$", {0}),
    "fd2_animate_warp_teleport_char": (r"mov byte ptr \[esp \+ 0x18\], 1$", {0, 1}),
    "fd2_tick_cast_anim_divine_thunder": (r"cmp ebx, 1$", {1}),
}


def _local_values(sv, func: str) -> set[int]:
    pattern, values = LOCAL_VALUES[func]
    sv.p.find(func, pattern)
    return values
