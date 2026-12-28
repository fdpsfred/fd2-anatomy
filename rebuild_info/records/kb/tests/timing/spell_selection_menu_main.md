# tests/timing/spell_selection_menu_main.md

判斷者：agent
commit：3a6760625

## L3-3 1:69684cc0c790

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的用途、所在檔案與位址；唯一的參數是施法者 | src src/spell/spellsel.c:332-496 fd2_spell_selection_menu_main；ghidra 0x1CFF0 fd2_spell_selection_menu_main | 保留 |  |
| 滑入與滑出各 12 格與兩段位址 | ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：畫格函式 24 次 | 保留 |  |
| 格與格之間沒有等待，長度取決於合成與複製的指令數 | ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame；ghidra 0x182AD-0x18311 fd2_paint_status_panel_layer_left；ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；ghidra 0x1839B-0x18408 fd2_slide_panel_up_partial_step | 保留 |  |

## L5-9 4:0ab59b9fea47

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照呼叫一次，施法者是 1 號單位，只會一個法術 | repo tests/timing/spell_selection_menu_main.md；run 讀快照的單位陣列：1 號的已學法術位元是 01 00 00 00 00，MP 是 16 | 保留 |  |
| 那個法術是火炎術，MP 消耗 2 | ghidra 0x4E523 fd2_get_spell_effect_entry；ghidra 0x619FD；src src/include/common.h:605-606 spell_id；repo assets/spells.md:13 | 修改 | 原來只寫「學會一個法術」，補上是哪一個與 MP，才看得出按 Enter 一定選得到 |
| 一般法術那一支與它的位址 | ghidra 0x1D287-0x1D2A6, 0x1D308, 0x1D334 fd2_spell_selection_menu_main；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：這一段全部執行到 | 保留 |  |
| `fd2_play_spell_cast_sequence` 那一支 | ghidra 0x1D414-0x1D417, 0x1D423-0x1D444 fd2_spell_selection_menu_main | 保留 |  |
| 死亡掉落的收尾，收集到 0 筆 | ghidra 0x1D488-0x1D4AE fd2_spell_selection_menu_main；ghidra 0x1B6B7-0x1B705 fd2_collect_pending_death_drops；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：記錄掉落的指令沒有執行到 | 修改 | 補上位址與收集到 0 筆 |
| 回傳 `SPELL_MENU_CAST` | ghidra 0x1D4BB fd2_spell_selection_menu_main；src src/include/spell.h:103-107 spell_menu_result；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：兩邊都回傳 1 | 保留 |  |

## L11-11 1:dc9489853fbb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲中呼叫時游標在施法者的格子 | ghidra 0x1316F, 0x13149 fd2_walk_step_left；ghidra 0x13455 fd2_walk_step_right；ghidra 0x18A1E-0x18A26, 0x18A82 fd2_player_action_menu_loop；ghidra 0x1900F fd2_player_inline_action_menu_dispatch | 修改 | 新增；移動時游標跟著單位一起走 |
| 快照的游標在 (21, 14)、施法者在 (23, 16)，範圍以游標為中心 | run 讀兩邊快照的游標全域與單位陣列；ghidra 0x1D2B3-0x1D2BF, 0x1D31E-0x1D32A fd2_spell_selection_menu_main | 修改 | 原來在替身表中寫「游標留在施法者的格子」，快照中不是 |
| 距離 5 之內沒有敵人，兩次收集都是 0 | ghidra 0x619FD；ghidra 0x149C0-0x149F0 fd2_compute_aoe_targets；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：0x149D8-0x149EB 沒有執行到；run 讀快照：最近的敵人在 (11, 19) | 修改 | 新增 |

## L13-13 1:9a850966732d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到的路徑與位址 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫並列出沒有執行到的指令；ghidra 0x1D149, 0x1D1B0-0x1D282, 0x1D339-0x1D364, 0x1D366-0x1D3B4, 0x1D3C9-0x1D3EE, 0x1D446-0x1D483 fd2_spell_selection_menu_main；ghidra 0x1D579-0x1D66C, 0x1D6B2-0x1D6C1 fd2_spell_select_input_loop；ghidra 0x149D8-0x149EB fd2_compute_aoe_targets | 修改 | 新增；規格沒有走到的路徑要寫明 |

## L15-21 6:3206987987fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 照常執行並計入的函式 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫並記錄進入的函式：列出的都執行到，兩邊相同 | 修改 | 改成分組；補上原來漏列的 `fd2_assemble_dialog_frame_layered`、`fd2_render_full_char_stat_panel`、`fd2_display_dialog_scene`，寫出「三個面板函式」的名稱，並說明它們呼叫的其他函式也計入 |

## L23-30 8:9fca11c7d2d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀肖像資源的替身 | ghidra 0x17F28, 0x17F30-0x17F38, 0x17F64 fd2_render_status_screen_static_layout；data DATO.DAT[0]+0x0 | 保留 |  |
| 讀鍵的替身回傳 Enter 的掃描碼，MP 足夠時選定 | ghidra 0x1D569, 0x1D671, 0x1D68A-0x1D6A8 fd2_spell_select_input_loop；ghidra 0x16DD0-0x16E1F fd2_wait_for_input_dialog_with_blink | 保留 |  |
| 選目標的替身回傳確認 | ghidra 0x1D2E3 fd2_spell_selection_menu_main；ghidra 0x117A9-0x117BE, 0x1170F fd2_wait_for_action_target_input；src src/include/input.h:55-58 target_select_result | 保留 |  |
| 範圍內沒有目標時，遊戲中按確認不會離開迴圈 | ghidra 0x1174C-0x11769, 0x11709 fd2_wait_for_action_target_input；ghidra 0x14811 fd2_scan_chars_within_manhattan_range | 修改 | 新增；這裡的回傳值在這個情境中遊戲不會出現，要說明為什麼仍這樣寫 |
| 四個選單關閉後才呼叫的函式，回傳值不讀 | ghidra 0x1D13C, 0x1D3FF-0x1D407, 0x1D43C-0x1D444, 0x1D497-0x1D49C, 0x1D4A9-0x1D4BB fd2_spell_selection_menu_main | 修改 | 原寫「屬於別的單位」，容易誤解成戰場單位，改寫它們做什麼，並補上死亡動畫 |
| 音效與清鍵盤緩衝區的替身沒有走到 | ghidra 0x1D58C, 0x1D5A9, 0x1D5D5, 0x1D5F6, 0x1D627, 0x1D65B fd2_spell_select_input_loop；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫並記錄替身的呼叫：兩個都是 0 次 | 修改 | 原寫「不影響路徑」；實際上這個驅動呼叫沒有呼叫它們 |
| 兩個繪圖函式只寫像素，只在畫格迴圈之外被呼叫 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x4E9BB-0x4E9E3；ghidra 0x18795-0x187D5 fd2_render_hp_or_mp_bar_proportional；ghidra 0x17D6F-0x17E0A fd2_render_horizontal_bar_segments；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫並記錄呼叫位址：都在靜態版面、能力值面板與法術清單的函式中 | 修改 | 只刪去「屬於別的單位」並調整語序 |

## L32-32 1:a5ad21088fd1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 套用的四筆紀錄 | ghidra 0x1C2D5 fd2_build_usable_spell_list；ghidra 0x149F3 fd2_compute_aoe_targets；ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x16900 fd2_assemble_dialog_frame_layered；repo tests/timing/shared_epilogue.tsv:8,20,21；repo tests/timing/register_move.tsv:3；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的驅動呼叫：原版 1663894 條、重建版 1663881 條，差 13 條等於四個函式的執行次數 5、2、5、1 之和 | 保留 |  |

## L34-36 3:bab998be04bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `caster_idx`，其他影響路徑的輸入兩邊相同 | ghidra 0x1D071, 0x1D088, 0x1D0C8, 0x1D158, 0x1D435, 0x1D4A2 fd2_spell_selection_menu_main；run 比對兩邊快照：21 個單位的資料、27×21 的地圖與游標位置完全相同 | 修改 | 原來只提單位資料；範圍計算也讀地圖與游標，補上 |

## L38-58 21:c6d8d20231ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、肖像資源與驅動呼叫（前三行） | repo tools/timing/spec.md；data DATO.DAT[0]；run `parse_spec` 解析通過，模擬時兩邊都返回 | 保留 |  |
| 各行 `stub` 與效果、`track`、`epilogue`、`allocation`，與正文逐項相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:8,20,21；repo tests/timing/register_move.tsv:3 | 保留 |  |
