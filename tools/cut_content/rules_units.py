"""Units, items, spells, maps, events and tables: who refers to them in the chapter data and the program."""
from __future__ import annotations

from bisect import bisect_right

from kinds import Kind

NONE = 0xFF
TABLE_ENEMY = "data_fd2_battle_enemy_data_table"
TOWN = "data_fd2_chapter_town_metadata_table"


def _hexes(items) -> str:
    return "、".join(f"{i:#04x}" for i in items)


def _names(sv, enum: str) -> dict[int, str]:
    out: dict[int, str] = {}
    for n, v in sv.p.enum(enum).items():
        out.setdefault(v, n)
    return out


def forms(sv) -> Kind:
    k = Kind(sv, "單位", "單位形態（角色、敵兵、友軍）", f"查過 {sv.d.maps} 份章節資料中會被放置的出場紀錄、入隊、轉職與改寫形態的指令")
    names = _names(sv, "char_id")
    growth = sv.p.addr("data_fd2_battle_character_growth_table")
    enemy = sv.p.addr(TABLE_ENEMY)
    n_growth = len(sv.p.table("data_fd2_battle_character_growth_table", "<11B"))
    rows = sv.p.table(TABLE_ENEMY, "<BBHBBBBBB")
    for f in range(len(sv.d.icons) // 12):
        if f < n_growth:
            where, note = f"{growth + 11 * f:#x}", ""
        elif f < n_growth + len(rows):
            where, note = f"{enemy + 10 * (f - n_growth):#x}", f"能力資料 {rows[f - n_growth]}"
        else:
            where, note = f"FDICON.B24+{sv.d.icons[12 * f].start:#x}", "只有地圖圖示，沒有能力資料"
        k.add(f, f"形態 {f:#04x} {names.get(f, '')}".strip(), where, note=note,
              empty=f >= n_growth and f < n_growth + len(rows) and not any(rows[f - n_growth]))
    for f, why in sv.u.forms(battle_only=False).items():
        for w in why:
            k.use([f], w)
    portraits = {a.value for a in sv.p.call_args("fd2_dialog_open_speaker_portrait", 0) if a.value is not None}
    portraits |= set(sv.p.table("data_fd2_ui_town_menu_speaker_portrait_id_table"))
    for f in portraits:
        if not k.entries[f].refs:
            k.entries[f].note += "；頭像用在系統或商店對話"
    return k


def spawn_records(sv) -> Kind:
    k = Kind(sv, "出場紀錄", "FDFIELD.DAT 的 char_spawn_record", "查過三個放置函式的每一個呼叫點，沒有放置這一組")
    names = _names(sv, "char_id")
    for c in range(sv.d.maps):
        s = sv.d.setup(c)
        for r in s.spawns:
            within = r.index < s.spawn_count
            k.add((c, r.index), f"地圖 {c} 紀錄 {r.index}", f"FDFIELD.DAT+{r.start:#x}", empty=r.empty,
                  group=(c, r.group, within), title=f"地圖 {c} 的出場紀錄",
                  note="" if r.empty else f"第 {r.group} 組{'' if within else '（超出紀錄數）'}："
                  f"{names.get(r.char_id, hex(r.char_id))}，陣營 {r.team}，等級 {r.level}，道具 {_hexes(r.items) or '無'}")
            if within and r.group in sv.s.groups(c):
                k.use([(c, r.index)], f"第 {r.group} 組：{sv.s.groups(c)[r.group][0]}")
    return k


def items(sv) -> Kind:
    k = Kind(sv, "道具", "data_fd2_battle_item_effect_table", "查過初始道具、商店、寶箱與埋藏物、掉落、事件給予、敵方裝備")
    base, size, names = sv.p.addr("data_fd2_battle_item_effect_table"), 23, _names(sv, "item_id")
    for i, r in enumerate(sv.item_rows):
        k.add(i, f"道具 {i:#04x} {names.get(i, '')}".strip(), f"{base + size * i:#x}",
              note=f"類型 {r[0]:#x}，AP {r[1]}，DP {r[3]}，效果 {r[9]:#x}，價格 {r[14]}")
    for i, why in sv.item_sources.items():
        for w in why:
            k.use([i], w)
    for i, why in sv.enemy_items.items():
        k.limit([i], f"只有出場單位帶著，玩家沒有取得途徑：{'、'.join(why[:3])}{' 等' if len(why) > 3 else ''}")
    keys = sv.p.table("data_fd2_ui_per_basic_form_class_change_key_item_id_table")
    for i in set(keys) - {NONE} - set(sv.item_sources):
        k.entries[i].note += "；轉職道具表有列"
    return k


def spells(sv) -> Kind:
    k = Kind(sv, "法術", "data_fd2_battle_spell_effect_table", "查過角色初始法術、升級習得表、由玩家操作的出場單位的法術與道具的使用效果")
    base, names = sv.p.addr("data_fd2_battle_spell_effect_table"), _names(sv, "spell_id")
    for s, r in enumerate(sv.p.table("data_fd2_battle_spell_effect_table", "<HBBBBB")):
        k.add(s, f"法術 {s:#04x} {names.get(s, '')}".strip(), f"{base + 7 * s:#x}", note=f"資料 {r}",
              empty=not any(r))
    for known in sv.u.player_spells.values():
        for s, why in known.items():
            k.use([s], why)
    for forms in sv.u.computer_spells.values():
        for form, known in forms.items():
            for s, why in known.items():
                k.limit([s], f"玩家不能使用，只有電腦操作的形態 {form:#04x} 使用（{why}）")
    for s, items in sv.item_spells.items():
        for i in items:
            if i in sv.party_items:
                k.use([s], f"道具 {i:#04x} 的使用效果")
    return k


def learning(sv) -> Kind:
    k = Kind(sv, "習得法術", "data_fd2_battle_spell_learning_table", "這一格的等級到達時不會觸發習得")
    name = k.data
    base = sv.p.addr(name)
    growth = [r[10] for r in sv.p.table("data_fd2_battle_character_growth_table", "<11B")]
    rows = sv.p.table(name, "<12B")
    for i, r in enumerate(rows):
        owners = [f for f, x in enumerate(growth) if x == i]
        for j in range(6):
            lv, sp = r[2 * j], r[2 * j + 1]
            k.add((i, j), f"第 {i} 列第 {j} 格", f"{base + 12 * i + 2 * j:#x}", empty=(lv, sp) == (NONE, NONE),
                  note=f"形態 {_hexes(owners) or '無'}：{lv} 級習得法術 {sp:#04x}")
    for f, known in (*sv.u.learned.items(), *sv.u.guests_learn.items()):
        i = growth[f]
        if i == NONE:
            continue
        for j in range(6):
            lv, sp = rows[i][2 * j], rows[i][2 * j + 1]
            if sp in known and known[sp].slot == j and known[sp].why.startswith(f"形態 {f:#04x}"):
                k.use([(i, j)], known[sp].why)
            elif sp in known and lv != NONE and known[sp].slot is None:
                k.entries[(i, j)].note += "；角色加入時就會這個法術"
            elif lv != NONE and any(rows[i][2 * o + 1] == sp and rows[i][2 * o] < lv for o in range(6)):
                k.entries[(i, j)].reason = "同一列較低的等級已經習得同一個法術"
    # Empty cells are the normal end of a row, not content that was planned.
    k.entries = {key: e for key, e in k.entries.items() if not e.empty}
    return k


def promotions(sv) -> Kind:
    name = "data_fd2_battle_class_promotion_data_table"
    k = Kind(sv, "轉職資料", name, "fd2_build_promotion_candidates_with_targets 不會選出這個形態")
    names, jobs = _names(sv, "char_id"), _names(sv, "job_id")
    for i, (job, mv) in enumerate(sv.p.table(name, "<2B")):
        f = 0x20 + i
        k.add(f, f"形態 {f:#04x} {names.get(f, '')}".strip(), f"{sv.p.addr(name) + 2 * i:#x}",
              note=f"職業 {jobs.get(job, job)}，移動力加 {mv}")
    for c, targets in sv.u.promotions.items():
        k.use(targets, f"角色 {c:#04x} 轉職")
    return k


def maps(sv) -> Kind:
    k = Kind(sv, "地圖", "FDFIELD.DAT 的地圖", "章節 id 不會是這個值")
    for c in range(sv.d.maps):
        w, h, _ = sv.d.tile_map(c)
        k.add(c, f"地圖 {c}", f"FDFIELD.DAT+{sv.d.entry('FDFIELD.DAT', 3 * c).start:#x}", note=f"{w}x{h}")
        if c < sv.s.chapters:
            k.use([c], f"章節 id {c} 的戰場")
    for f, loads in sv.s.loaded_maps.items():
        for at, m in loads:
            k.use([m], f"{f} {at:#x} 載入", live=f in sv.reach)
    return k


def events(sv) -> list[Kind]:
    turn = Kind(sv, "回合事件", "FDFIELD.DAT 的 turn_events", "")
    step = Kind(sv, "踩踏事件", "FDFIELD.DAT 的 step_events", "")
    pick = Kind(sv, "寶箱與埋藏物", "FDFIELD.DAT 的 pickups", "")
    marks = Kind(sv, "地圖事件標記", "FDFIELD.DAT 的地圖格事件編號", "這張地圖沒有對應的踩踏事件")
    for c in range(sv.d.maps):
        s = sv.d.setup(c)
        steps, pickups = sv.s.tile_events(c)
        battle = c < sv.s.chapters
        scene = "這張地圖只演過場，不進入戰鬥流程"
        for i, (t, h, phase) in enumerate(s.turn_events):
            turn.add((c, i), f"地圖 {c} 回合事件 {i}", f"FDFIELD.DAT+{s.offset('turn', i):#x}", empty=h == NONE,
                     group=(c, "none") if h == NONE else None, title=f"地圖 {c} 的空格",
                     note="" if h == NONE else f"第 {t} 回合、陣營階段 {phase}、處理函式 {h:#x}")
            if sv.s.turn_fires(c, i):
                turn.use([(c, i)], f"第 {t} 回合" if t != NONE else "回合由事件改寫")
            elif h != NONE:
                turn.entries[c, i].reason = scene if not battle else "回合是 0xFF，沒有事件改寫這一格"
        for i, (h, trigger) in enumerate(s.step_events):
            step.add((c, i), f"地圖 {c} 踩踏事件 {i}", f"FDFIELD.DAT+{s.offset('step', i):#x}", empty=h == NONE,
                     group=(c, "none") if h == NONE else None, title=f"地圖 {c} 的空格", note="" if h == NONE else f"處理函式 {h:#x}")
            if h != NONE:
                if battle and i in steps:
                    step.use([(c, i)], f"地圖格 FDFIELD.DAT+{steps[i]:#x}")
                else:
                    step.entries[c, i].reason = scene if not battle else "地圖上沒有這個事件編號的格子"
        for i, (kind, param) in enumerate(s.pickups):
            blank = i not in pickups and (kind, param) in ((0, 0), (NONE, 0xFFFF))
            pick.add((c, i), f"地圖 {c} 的寶箱或埋藏物 {i}", f"FDFIELD.DAT+{s.offset('pickup', i):#x}", empty=blank,
                     group=(c, "none") if blank else None, title=f"地圖 {c} 的空格", note="" if blank else f"種類 {kind}、參數 {param:#x}")
            if i in pickups and battle and i not in sv.s.walkable_pickups(c):
                pick.use([(c, i)], f"事件用這個編號換掉圖磚，單位走不上去（FDFIELD.DAT+{pickups[i]:#x}）")
            elif i in pickups and battle:
                pick.use([(c, i)], f"地圖格 FDFIELD.DAT+{pickups[i]:#x}")
            elif not blank:
                pick.entries[c, i].reason = scene if not battle else "地圖上沒有對應的寶箱或埋藏格"
        for i, at in steps.items():
            marks.add((c, i), f"地圖 {c} 事件標記 {i + 1}", f"FDFIELD.DAT+{at:#x}", group=c, title=f"地圖 {c} 的事件標記")
            if i < len(s.step_events) and s.step_events[i][0] != NONE:
                marks.use([(c, i)], f"踩踏事件 {i}")
    # Slots past the end of a list are how the format says "no more"; they are counted, not reported.
    for k in (turn, step, pick):
        k.silent = True
    return [turn, step, pick, marks]


def handlers(sv) -> Kind:
    name = "data_fd2_chapter_event_handler_table"
    k = Kind(sv, "事件處理函式", name, "沒有任何章節資料會觸發")
    base = sv.p.addr(name)
    for h, f in enumerate(sv.s.handler_names):
        k.add(h, f"{h:#04x} {f}", f"{base + 4 * h:#x}", group="handler", title="事件處理函式")
        for c in range(sv.s.chapters):
            for w in sv.s.handlers(c).get(h, ()):
                k.use([h], f"地圖 {c} {w}")
    return k


def scripts(sv) -> Kind:
    name = "data_fd2_chapter_cutscene_event_script_ptr_table_106"
    k = Kind(sv, "過場腳本", name, "查過 fd2_cutscene_event_trigger 的每一個呼叫點")
    for i, a in enumerate(sv.p.table(name, "<I")):
        k.add(i, f"腳本 {i:#04x}", f"{a:#x}")
    for a in sv.p.call_args("fd2_cutscene_event_trigger", 0):
        if a.value is None:
            raise LookupError(f"{a.func} {a.call:#x}：過場編號是算出來的，沒有規則")
        k.use([a.value], f"{a.func} {a.push:#x}", live=a.func in sv.reach)
    return k


def towns(sv) -> Kind:
    k = Kind(sv, "城鎮資料", TOWN, "data_fd2_chapter_no_town_flag_table 標示這一章沒有城鎮")
    base = sv.p.addr(TOWN)
    for i, r in enumerate(sv.p.table(TOWN, "<31B")):
        k.add(i + 1, f"章節 id {i + 1} 的城鎮", f"{base + 31 * i:#x}", empty=not any(r))
        if i + 1 in sv.towns:
            k.use([i + 1], f"章節 id {i + 1}")
    return k


# data_orphan_* items that are not of the game: one of the C library, and two bits of filler that pad the
# strings of AIL to the next multiple of four
NOT_GAME = {"data_orphan_52a4d_ptr_to_open_files_list_head",
            "data_orphan_string_51555_T_space_3b_final_unreachable_unknown",
            "data_orphan_string_515af_space_1b_final_unreachable_unknown"}
# Initial values copied to the stack and then overwritten before use: the copy, then the four stores.
OVERWRITTEN = {"data_fd2_ui_game_options_menu_slots_template": ("fd2_game_options_menu_loop", (
    r"^mov esi, data_fd2_ui_game_options_menu_slots_template",
    *[rf"^add eax, 0x[0-9a-f]+$ ; ^mov dword ptr \[esp \+ {at:#x}\], eax$" for at in (0x10, 0x14, 0x18, 0x1C)]))}


def _holder(starts: list[int], slot: int) -> int:
    """The data item a pointer lies in."""
    return starts[bisect_right(starts, slot) - 1]


def data_objects(sv) -> Kind:
    k = Kind(sv, "執行檔資料", "FD2.LE 的資料物件", "FD2.LE 的重定位沒有任何一筆指到它")
    starts = sorted(sv.p.ghidra.items)
    by_target: dict[int, list[int]] = {}
    for slot, target in sv.p.fix.items():
        by_target.setdefault(target, []).append(slot)
    targets = sorted(by_target)
    written: dict[int, list[str]] = {}
    for a in starts:
        name = sv.p.names.get(a, "")
        if not (name.startswith("data_fd2_") or "orphan" in name or not name) or sv.p.func_at(a):
            continue
        size = max(sv.p.ghidra.items[a][0], 1)
        if not name and not any(sv.p.img[a:a + size]) or name in NOT_GAME:
            continue
        k.add(a, name or f"沒有名稱的資料 {a:#x}", f"{a:#x}", note=f"{size} byte，內容 {bytes(sv.p.img[a:a + min(size, 32)])!r}")
        for t in targets[bisect_right(targets, a - 1):bisect_right(targets, a + size - 1)]:
            for slot in by_target[t]:
                f = sv.p.func_at(slot)
                if sv.p.stores(slot):
                    written.setdefault(a, []).append(f"{f} {slot:#x}")
                    continue
                k.use([a], f"{f or sv.p.symbol(slot)} {slot:#x}",
                      live=f in sv.reach if f else _holder(starts, slot) in sv.data_reached)
        if a in written and not k.entries[a].refs and not k.entries[a].dead:
            k.entries[a].unread = f"只有寫入，沒有讀取：{'、'.join(written[a][:3])}"
    for name, (func, patterns) in OVERWRITTEN.items():
        at = [sv.p.find(func, p) for p in patterns]
        e = k.entries[sv.p.addr(name)]
        if not all(r.startswith(func + " ") for r in e.refs):
            raise LookupError(f"{name} 另有使用者：{e.refs}")
        e.refs, e.unread = [], f"複製到堆疊後，每一格都在使用前被覆寫（{func} {at[0]:#x}～{at[-1]:#x}）"
    return k


def game_files(sv) -> Kind:
    k = Kind(sv, "遊戲檔案", "遊戲資料夾", "FD2.LE、SETSOUND.EXE、DOS4GW.EXE 與音效驅動程式的字串裡都沒有這個檔名")
    names = [n for n in sorted(sv.p.facts.game_files) if n not in NOT_SHIPPED]
    texts = {n: sv.p.facts.game_bytes(n).upper() for n in names
             if n.endswith((".EXE", ".MDI", ".DIG", ".LST", ".INI"))}
    texts["FD2.LE"] = sv.p.facts.game_bytes("FD2.LE").upper()
    drivers = {n: b for n, b in texts.items() if n.endswith((".MDI", ".DIG"))}
    for n in names:
        k.add(n, n, f"{n}+0x0", note=f"{len(sv.p.facts.game_bytes(n))} byte")
        if n in ("FD2.EXE", "SETSOUND.EXE", "DOS4GW.EXE"):
            k.use([n], "執行檔本身")
        for owner, b in texts.items():
            if owner != n and n.encode() in b:
                k.use([n], f"{owner} 的字串")
        stem, _, ext = n.partition(".")
        # The Miles library joins a name prefix with the extension the MDI driver names (0x4387A..0x438F4).
        if stem.encode() + b"\0" in texts["FD2.LE"]:
            for owner, b in drivers.items():
                if owner.endswith(".MDI") and b"\0" + ext.encode() + b"\0" in b:
                    k.use([n], f"FD2.LE 的 GTL 前綴 {stem} 加上 {owner} 的副檔名")
        pattern = f"*.{ext}".encode()
        if not k.entries[n].refs and pattern in texts["SETSOUND.EXE"]:
            k.unsure([n], f"SETSOUND.EXE 用萬用字元 {pattern.decode()} 找驅動程式，會不會列出這個檔給玩家選，沒有逆向 "
                     "SETSOUND.EXE 就不知道；AILDRVR.LST 沒有它")
    return k


# Made during this project, not part of the game: FD2.LE is cut out of FD2.EXE, the other two are logs.
NOT_SHIPPED = {"FD2.LE", "AUDDBG.TXT", "R.TXT"}


def survey(sv) -> list[Kind]:
    return [forms(sv), spawn_records(sv), items(sv), spells(sv), learning(sv), promotions(sv), maps(sv), *events(sv),
            handlers(sv), scripts(sv), towns(sv), data_objects(sv), game_files(sv)]

