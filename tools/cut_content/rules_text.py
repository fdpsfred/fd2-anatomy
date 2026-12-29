"""Which pages of FDTXT.DAT are ever shown, and which glyphs and portraits those pages use."""
from __future__ import annotations

import re
from collections import defaultdict

from kinds import Kind

SHOW = "fd2_display_dialog_scene"
ALL_GAME = "data_fd2_all_game_text_ptr"
SHOPS = (1, 3, 5)                # town_menu_option: weapon, item and mystery shop run the buy menu
SHOPS_AND_CHURCH = (1, 3, 4, 5)


def chapter_pages(sv) -> dict[int, dict[int, list[str]]]:
    """Map -> page of its own text -> where it is shown."""
    out: dict[int, dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))

    def put(maps, pages, func, addr, why=""):
        for m in maps:
            for pg in pages:
                out[m][pg].append(f"{why}{func} {addr:#x}")

    source = sv.p.arg_symbols(SHOW, 0)
    for a in sv.p.call_args(SHOW, 1):
        if a.func == SHOW or ALL_GAME in source[a.call] or a.func not in sv.reach:
            continue
        if a.value is not None:
            put(sv.s.maps_of(a.push), {a.value}, a.func, a.push)
        elif a.func == "fd2_process_battle_drop_entries":
            sv.p.find(a.func, r"cmp .*, 3$")
        elif a.func in COMPUTED_PAGES:
            pattern, pages = COMPUTED_PAGES[a.func]
            sv.p.find(a.func, pattern)
            put(sv.s.maps_of(a.push), pages(sv) if callable(pages) else pages, a.func, a.push)
        else:
            raise LookupError(f"{a.func} {a.call:#x}：頁碼是算出來的，沒有規則")
    for a in sv.p.call_args("fd2_show_portrait_dialog_with_input", 1):
        put(sv.s.maps_of(a.push), {a.value}, a.func, a.push)
    for c in range(sv.s.chapters):
        for r in sv.s.placed_spawns(c):
            if r.drop[0] == 3:
                out[c][r.drop[1]].append(f"擊倒地圖 {c} 出場紀錄 {r.index}")
    return out


COMPUTED_PAGES = {
    # page = base chosen by a flag: 0 or 3, then base, base + 1, base + 2
    "fd2_chapter_15_init": (r"mul ah", set(range(0, 6))),
    "fd2_chapter_15_end": (r"add al, 0xc", {0x0C, 0x0D}),
    "fd2_chapter_26_end": (r"add eax, 5$", {5, 6, 8, 9}),
    "fd2_chapter_event_handler_40__ch27_mech_captain_defeat": (r"cmp eax, 2$", {1, 2}),
    "fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene": (r"cmp ebx, 6$", {3, 4, 5, 6}),
    "fd2_chapter_event_handler_52__ch30_fiend_warp": (r"add eax, 2$", {3, 4, 5, 6}),
    "fd2_show_portrait_dialog_with_input": (r"push dword ptr \[esp \+ 0x28\]", set()),   # counted by its callers
    # 0x0C + char_id of each party member in the first pass, 0x2D in the last
    "fd2_play_final_chapter_30_ending": (r"add bl, 0xc", lambda sv: {0x0C + c for c in sv.u.joined} | {0x2D}),
}


def game_pages(sv) -> dict[int, list[str]]:
    """Page of the all-game text -> where it is shown."""
    out: dict[int, list[str]] = defaultdict(list)
    u = sv.u
    chars = {r.char_id for _, r in sv.battle_spawns()} | set(u.joined)
    jobs, races = sv.jobs_and_races
    items = {i for r in sv.status_spawns for i in r.items}
    spells = {s for r in sv.status_spawns for s in r.spells}
    saved = range(1, sv.s.chapters)       # with or without a town, the player can save before every later battle
    sv.p.find("fd2_chapter_transition_menu", r"call fd2_save_current_state_to_slot$")
    rules = {
        "fd2_render_full_char_stat_panel": [
            (r"^inc eax$", {c + 1 for c in chars}, "狀態畫面的名字"),
            (r"add eax, 0x8c$", {r + 0x8C for r in races}, "狀態畫面的種族"),
            (r"add eax, 0x96$", {j + 0x96 for j in jobs}, "狀態畫面的職業")],
        "fd2_render_inventory_item_grid": [
            (r"add eax, 0xb5$", {i + 0xB5 for i in sv.party_items | items}, "道具欄的道具名")],
        "fd2_render_mini_char_status_panel": [(r"^inc eax$", {c + 1 for c in chars}, "小狀態框的名字")],
        "fd2_tick_status_effects_and_show_messages": [
            (r"lea eax, \[edi \+ 0x1e1\]", {0x1E1 + i for i in range(6)}, "狀態結束訊息")],
        "fd2_render_party_status_overview_content": [
            (r"add edi, 0x255$", {0x255 + 2 * c + k for c in range(sv.s.chapters) for k in (0, 1)},
             "勝敗條件")],
        "fd2_draw_spell_selection_list": [
            (r"add eax, 0x1b9", {0x1B9 + s for s in sv.player_spells | spells}, "法術選單與狀態畫面的法術名")],
        "fd2_roll_stat_gain_and_show_message": [
            (r"push dword ptr \[esp \+ 0x38\]",
             {a.value for a in sv.p.call_args("fd2_roll_stat_gain_and_show_message", 2)}, "能力上升訊息")],
        "fd2_play_final_chapter_30_ending": [
            (r"^inc eax$", {c + 1 for c in u.joined}, "結局點名的名字"),
            (r"add eax, 0x96$", {j + 0x96 for j in sv.party_jobs}, "結局點名的職業")],
        "fd2_render_town_screen": [(r"mov eax, 0x1ef", {0x1EF + i for i in range(6)}, "城鎮招牌")],
        "fd2_render_shop_item_grid": [
            (r"add eax, 0xb5$", {i + 0xB5 for i in sv.shop_items | sv.party_items}, "商店清單的道具名")],
        "fd2_run_town_shop_menu": [
            (r"mov esi, 0x1f5", {0x1F5}, "商店招呼"), (r"mov esi, 0x1b8", {0x1B8}, "商店招呼"),
            (r"mov esi, 0x1f7", {0x1F7}, "商店招呼")],
        "fd2_render_party_roster_grid": [(r"^inc eax$", {c + 1 for c in u.joined}, "隊伍名單的名字")],
        "fd2_render_party_roster_with_item_stat_preview": [
            (r"^inc eax$", {c + 1 for c in u.joined}, "隊伍名單的名字")],
        "fd2_render_save_slot_grid": [
            (r"add eax, 0x202", {0x202 + c for c in saved}, "存檔列的章名"),
            (r"add eax, 0x226", {0x226 + c for c in saved}, "存檔列的副標")],
        "fd2_render_revive_members_grid": [
            (r"^inc eax$", {c + 1 for c in u.joined}, "復活名單的名字"),
            (r"add eax, 0x8c$", {r + 0x8C for r in sv.party_races}, "復活名單的種族"),
            (r"add eax, 0x96$", {j + 0x96 for j in sv.party_jobs}, "復活名單的職業")],
        "fd2_render_promote_candidates_grid": [
            (r"^inc eax$", {c + 1 for c in u.promotions}, "轉職名單的名字"),
            (r"add eax, 0x96$", {j + 0x96 for j in sv.party_jobs}, "轉職名單的職業")],
        # pages embedded in another page: the two parameters written before the page is shown
        SHOW: [
            (r"push dword ptr \[data_fd2_dialog_last_action_text_id_param\]",
             {i + 0xB5 for i in sv.party_items}
             | {0x1B9 + s for s in sv.level_spells} | {j + 0x96 for j in sv.promoted_jobs}
             | {c + 1 for c in u.joined} | {f + 1 for f in u.player_forms}, "嵌入的名稱"),
            (r"push dword ptr \[data_fd2_dialog_drop_swap_text_id_param\]",
             {i + 0xB5 for i in sv.party_items}, "嵌入的換下道具名")],
    }
    for func, table, options in (
            ("fd2_run_buy_item_menu", "no_equip_dialog_text_id", SHOPS), ("fd2_run_buy_item_menu", "buy_for_dialog_text_id", SHOPS),
            ("fd2_run_buy_item_menu", "no_money_dialog_text_id", SHOPS),
            ("fd2_run_buy_item_menu", "inventory_full_dialog_text_id", SHOPS),
            ("fd2_run_buy_item_menu", "equip_now_page", SHOPS),
            ("fd2_run_sell_item_menu", "sell_nothing_to_sell_text_id", SHOPS),
            ("fd2_run_sell_item_menu", "sell_for_dialog_text_id", SHOPS),
            ("fd2_run_give_item_menu", "inventory_full_dialog_text_id", SHOPS_AND_CHURCH)):
        name = f"data_fd2_dialog_shop_{table}_table"
        row = sv.p.table(name, "<h")
        rules.setdefault(func, []).append((re.escape(name), {row[o] for o in options}, f"{table} 表"))
    done = set()
    for a in sv.p.call_args(SHOW, 1):
        if a.func not in sv.reach:
            continue
        if a.value is None and a.func not in rules and a.func not in COMPUTED_PAGES \
                and a.func != "fd2_process_battle_drop_entries":
            raise LookupError(f"{a.func} {a.call:#x}：頁碼是算出來的，沒有規則")
    for func, rows in rules.items():
        for pattern, pages, why in rows:
            at = sv.p.find(func, pattern)
            for pg in pages:
                out[pg].append(f"{why}（{func} {at:#x}）")
            done.add(func)
    source = sv.p.arg_symbols(SHOW, 0)
    for a in sv.p.call_args(SHOW, 1):
        if a.value is not None and ALL_GAME in source[a.call] and a.func in sv.reach:
            out[a.value].append(f"{a.func} {a.push:#x}")
    return out


def survey(sv) -> tuple[Kind, set[tuple[int, int]]]:
    text = sv.d.text
    k = Kind(sv, "文字", "FDTXT.DAT 的頁", "查過 fd2_display_dialog_scene 的每一個呼叫點與內嵌頁參數")
    entry_start = [e.start for e in sv.d.entries("FDTXT.DAT")]
    for e in range(text.entry_count):
        offs = text.page_offsets(e)
        for pg in range(text.page_count(e)):
            words = [t for t in sv.d.tokens(e, pg) if t.name == "GLYPH"]
            owner = "全遊戲文字" if e == 0 else f"地圖 {e - 1} 的文字"
            k.add((e, pg), f"{owner}第 {pg:#x} 頁", f"FDTXT.DAT+{entry_start[e] + offs[pg]:#x}",
                  note=f"「{sv.page_text(e, pg)}」" if words else "",
                  empty=not words, group=None if words else e, title=f"{owner}的空白頁")
    for pg, why in game_pages(sv).items():
        if (0, pg) not in k.entries:
            raise KeyError(f"全遊戲文字沒有第 {pg:#x} 頁：{why[0]}")
        for w in why:
            k.use([(0, pg)], w)
    for m, pages in chapter_pages(sv).items():
        for pg, why in pages.items():
            if (m + 1, pg) not in k.entries:
                raise KeyError(f"地圖 {m} 的文字沒有第 {pg:#x} 頁：{why[0]}")
            for w in why:
                k.use([(m + 1, pg)], w)
    shown = {key for key, e in k.entries.items() if e.refs}
    return k, shown
