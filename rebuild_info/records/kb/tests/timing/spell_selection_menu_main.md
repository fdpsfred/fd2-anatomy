# tests/timing/spell_selection_menu_main.md

判斷者：agent
commit：3a6760625

## L3-3 1:69684cc0c790

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的用途、所在檔案與位址；唯一的參數是施法者 | src src/spell/spellsel.c:332-496 fd2_spell_selection_menu_main；ghidra 0x1CFF0 fd2_spell_selection_menu_main | 保留 |  |
| 滑入與滑出各 12 格與兩段位址 | ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：畫格函式 24 次 | 保留 |  |
| 格與格之間沒有等待，長度取決於合成與複製的指令數 | ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame；ghidra 0x182AD-0x18311 fd2_paint_status_panel_layer_left；ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；ghidra 0x1839B-0x18408 fd2_slide_panel_up_partial_step | 保留 |  |

## L5-9 4:586581c2d211

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH20 待命快照呼叫一次，施法者是 10 號單位索菲亞，會 9 種法術，MP 773 | repo tests/timing/spell_selection_menu_main.md；run 讀快照的單位陣列：10 號的 `char_id` 是 0x0B，已學法術位元是 00 C1 69 0A 00，MP 是 773；src src/include/common.h:412-445 char_id | 修改 | 原從 CH02 出發，施法者的距離內沒有敵人，卻讓替身回傳確認，遊戲中不會發生 |
| 清單的第一個是聖光彈，MP 消耗 24 | ghidra 0x1C29E-0x1C2D1 fd2_build_usable_spell_list；ghidra 0x4E523 fd2_get_spell_effect_entry；ghidra 0x619FD；src src/include/common.h:614 | 修改 | 換快照後的施法者與法術不同 |
| 一般法術那一支與它的位址 | ghidra 0x1D287-0x1D2A6, 0x1D308, 0x1D334 fd2_spell_selection_menu_main；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：這一段全部執行到 | 保留 |  |
| `fd2_play_spell_cast_sequence` 那一支 | ghidra 0x1D414-0x1D417, 0x1D423-0x1D444 fd2_spell_selection_menu_main | 保留 |  |
| 死亡掉落的收尾，收集到 0 筆 | ghidra 0x1D488-0x1D4AE fd2_spell_selection_menu_main；ghidra 0x1B6B7-0x1B705 fd2_collect_pending_death_drops；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：傳給 `fd2_process_battle_drop_entries` 的筆數是 0 | 保留 |  |
| 回傳 `SPELL_MENU_CAST` | ghidra 0x1D4BB fd2_spell_selection_menu_main；src src/include/spell.h:103-107 spell_menu_result；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：走到施放之後的結尾並返回 | 保留 |  |

## L11-11 1:e3b9c6799d49

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲中呼叫時游標在施法者的格子 | ghidra 0x1316F, 0x13149 fd2_walk_step_left；ghidra 0x13455 fd2_walk_step_right；ghidra 0x18A1E-0x18A26, 0x18A82 fd2_player_action_menu_loop；ghidra 0x1900F fd2_player_inline_action_menu_dispatch | 修改 | 新增；移動時游標跟著單位一起走 |
| 呼叫之前以 `set` 把游標寫成施法者的位置 (29, 36) | run 讀快照的單位陣列：10 號單位在 (29, 36)；ghidra 0x1D2B3-0x1D2BF, 0x1D31E-0x1D32A fd2_spell_selection_menu_main | 修改 | 原來用快照的游標，不在施法者的格子 |
| 聖光彈的距離 8、目標是敵人、作用範圍一格；距離 8 之內的敵人只有 27 號單位在 (29, 28)，兩次收集都找到它 | ghidra 0x619FD；ghidra 0x149D8-0x149EB fd2_compute_aoe_targets；run 讀快照的單位陣列與法術表；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：0x149D8-0x149EB 執行 2 次，傳給施法演出的目標數是 1 | 修改 | 原來兩次都收集不到目標 |
| 用 CH20 的理由：第一個法術的距離內有目標，而且 heap 放得下三塊 64000 bytes | ghidra 0x1D004-0x1D035 fd2_spell_selection_menu_main；ghidra 0x3D465；run 以自寫的 Unicorn 腳本逐章查原版待命快照，22 章有第一個法術在距離內有目標的玩家單位，每章取一個執行：15 章的 `malloc` 走到 INT 31h 而停住，CH20 是能返回的 7 章之一 | 修改 | 新增；說明快照的選擇 |

## L13-15 2:1b3a3e81a3ee

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到的路徑與位址 | ghidra 0x1D149, 0x1D1B0-0x1D282, 0x1D339-0x1D364, 0x1D366-0x1D3B4, 0x1D3C9-0x1D3EE, 0x1D414-0x1D421, 0x1D446-0x1D483, 0x1D0D9-0x1D0DB fd2_spell_selection_menu_main；ghidra 0x1D579-0x1D66C, 0x1D6A4-0x1D6A6, 0x1D6B2-0x1D6C1 fd2_spell_select_input_loop；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：這些範圍沒有執行到 | 修改 | 記下目標（0x149D8-0x149EB）已經走到，從清單刪去；處理函式表那一支也施放咒殺術、治療術等，不只狀態法術；補上重新讀鍵、MP 不足與編號 0x18、大於 0x1B 的判斷 |

## L17-23 6:3206987987fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 照常執行並計入的函式 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫並記錄進入的函式：列出的都執行到，兩邊相同 | 修改 | 改成分組；補上原來漏列的 `fd2_assemble_dialog_frame_layered`、`fd2_render_full_char_stat_panel`、`fd2_display_dialog_scene`，寫出「三個面板函式」的名稱，並說明它們呼叫的其他函式也計入 |

## L25-31 7:6cd4f73934e4

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀肖像資源的替身 | ghidra 0x17F28, 0x17F30-0x17F38, 0x17F64 fd2_render_status_screen_static_layout；data DATO.DAT[0]+0x0 | 保留 |  |
| 讀鍵的替身回傳 Enter 的掃描碼，MP 足夠時選定 | ghidra 0x1D569, 0x1D671, 0x1D68A-0x1D6A8 fd2_spell_select_input_loop；ghidra 0x16DD0-0x16E1F fd2_wait_for_input_dialog_with_blink | 保留 |  |
| 選目標的替身回傳確認，並把游標寫到目標的格子 | ghidra 0x1D2E3 fd2_spell_selection_menu_main；ghidra 0x117A9-0x117BE, 0x1170F fd2_wait_for_action_target_input；src src/include/input.h:55-58 target_select_result；repo tools/timing/spec.md | 修改 | 原來游標留在原位 |
| 遊戲中範圍內有目標時按確認才會離開迴圈 | ghidra 0x1174C-0x11769, 0x11709 fd2_wait_for_action_target_input；ghidra 0x14811 fd2_scan_chars_within_manhattan_range | 修改 | 現在的情境有目標，不必再說明為什麼直接回傳 |
| 四個選單關閉後才呼叫的函式，回傳值不讀 | ghidra 0x1D13C, 0x1D3FF-0x1D407, 0x1D43C-0x1D444, 0x1D497-0x1D49C, 0x1D4A9-0x1D4BB fd2_spell_selection_menu_main | 修改 | 原寫「屬於別的單位」，容易誤解成戰場單位，改寫它們做什麼，並補上死亡動畫 |
| 兩個繪圖函式只寫像素，只在畫格迴圈之外被呼叫 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x4E9BB-0x4E9E3；ghidra 0x18795-0x187D5 fd2_render_hp_or_mp_bar_proportional；ghidra 0x17D6F-0x17E0A fd2_render_horizontal_bar_segments | 保留 |  |

## L33-33 1:a5ad21088fd1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 套用的四筆紀錄 | ghidra 0x1C2D5 fd2_build_usable_spell_list；ghidra 0x149F3 fd2_compute_aoe_targets；ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x16900 fd2_assemble_dialog_frame_layered；repo tests/timing/shared_epilogue.tsv:8,20,21；repo tests/timing/register_move.tsv:3；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：原版 1663894 條、重建版 1663881 條，差 13 條等於四個函式的執行次數 5、2、5、1 之和 | 保留 |  |

## L35-37 3:bab998be04bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `caster_idx`，其他影響路徑的輸入兩邊相同 | ghidra 0x1D071, 0x1D088, 0x1D0C8, 0x1D158, 0x1D435, 0x1D4A2 fd2_spell_selection_menu_main；run 比對兩邊快照：21 個單位的資料、27×21 的地圖與游標位置完全相同 | 修改 | 原來只提單位資料；範圍計算也讀地圖與游標，補上 |

## L39-60 22:274beb119820

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、肖像資源、游標的寫入與驅動呼叫 | repo tools/timing/spec.md；data DATO.DAT[0]；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：返回 | 修改 | 快照、施法者與游標都改了 |
| 各行 `stub` 與效果、`track`、`epilogue`、`allocation`，與正文逐項相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:8,20,21；repo tests/timing/register_move.tsv:3；run 以自寫的 Unicorn 腳本從原版 CH20 待命快照執行規格的 1 個驅動呼叫：沒有列出的 `fd2_play_sfx_with_handle` 與 `fd2_clear_keyboard_buffer` 都沒有被呼叫 | 修改 | 刪去兩個沒有作用的 `stub` |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_play_sfx_with_handle`、`fd2_clear_keyboard_buffer` 設為替身 | ghidra 0x1D58C, 0x1D5A9, 0x1D5D5, 0x1D5F6, 0x1D627, 0x1D65B fd2_spell_select_input_loop | 刪除 | 這個驅動呼叫沒有走到它們，替身沒有作用 |
