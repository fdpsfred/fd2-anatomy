# tests/timing/open_char_status_screen.md

判斷者：agent
commit：f4b156f1f

## L3-3 1:bea72c1dd0ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的用途、所在檔案、位址與唯一的參數 | src src/ui_menu/status.c:273-367 fd2_open_char_status_screen；ghidra 0x17AED fd2_open_char_status_screen | 保留 |  |
| 滑下與滑上各 7 格、滑出 12 格與三段位址 | ghidra 0x17B36-0x17BB8, 0x17C5E-0x17CE2, 0x17CEE-0x17D2E fd2_open_char_status_screen；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：畫格函式每次呼叫 24 次（滑入、滑出各 12），第 2 次呼叫另外直接執行 `fd2_slide_panel_up_partial_step` 14 次 | 保留 |  |
| 格與格之間沒有等待，長度取決於合成與複製的指令數 | ghidra 0x17B3A-0x17BB4, 0x17C65-0x17CDF, 0x17D05-0x17D2E fd2_open_char_status_screen；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame | 保留 |  |

## L5-5 1:3d3e95fae84b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照呼叫兩次，走遍 0x17B1C 的兩條路徑 | ghidra 0x17B14-0x17B1E fd2_open_char_status_screen；ghidra 0x1C29E-0x1C2D3 fd2_build_usable_spell_list；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：兩次都返回 | 保留 |  |

## L7-8 2:b3454aaa9168

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0 號單位沒有學會法術 | run 讀快照的單位陣列：0 號 +0x1A 起的 5 byte 全是 0；ghidra 0x17B1E fd2_open_char_status_screen | 保留 | 補上接著等一次按鍵後滑出 |
| 1 號單位只會火炎術，執行法術面板那一段，按鍵等兩次 | run 讀快照的單位陣列：1 號 +0x1A 起是 01 00 00 00 00；repo assets/proper_nouns.md:406；ghidra 0x17B24-0x17CEB fd2_open_char_status_screen | 修改 | 原寫「學會一個法術」，補上是哪一個，並補上滑上之後再等一次按鍵 |

## L10-10 1:f3b8cafaa73c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式自己的指令全部執行到；畫面內容中沒有走到的路徑 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並列出沒有執行到的指令；ghidra 0x18101, 0x1812E, 0x18178, 0x18251, 0x18288-0x182AB fd2_render_full_char_stat_panel；ghidra 0x18549, 0x1864D-0x186DC fd2_render_inventory_item_grid；ghidra 0x17E95 fd2_open_status_screen_with_slide_in；ghidra 0x17C3E fd2_open_char_status_screen；ghidra 0x1CFE6 fd2_draw_spell_selection_list；ghidra 0x187FF, 0x1880F-0x1882A, 0x18838-0x1883A fd2_render_decimal_number_to_buffer；ghidra 0x15FCD-0x1645A, 0x1648F, 0x164A2 fd2_display_dialog_scene；ghidra 0x10647 fd2_check_keyboard_buffer_nonempty；ghidra 0x4EA74-0x4EA94 fd2_blit_glyph_1bpp_with_outline；ghidra 0x4E67E-0x4E68A, 0x4E6FB-0x4E7F7 fd2_rle_blit_sprite；ghidra 0x1689D fd2_blit_indexed_sprite_rle | 修改 | 新增；規格沒有走到的路徑要寫明 |

## L12-18 6:6ae83ed0a49d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 照常執行並計入的函式 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並記錄進入的函式：列出的都執行到，兩邊的次數相同 | 修改 | 改成分組；補上原來漏列的 `fd2_assemble_dialog_frame_layered`、`fd2_dialog_sprite_blit_normal`、`fd2_render_full_char_stat_panel`、`fd2_display_dialog_scene`，把「三個面板函式」寫出名稱，並說明它們呼叫的其他函式也計入 |
| 滑入 12 格，有自己的規格 | ghidra 0x17EA3-0x17EC8 fd2_open_status_screen_with_slide_in；repo tests/timing/status_screens.md | 修改 | 新增 |

## L20-25 6:bded6d09ef0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀肖像資源的替身，0 號單位是第 0 筆、1 號單位是第 9 筆 | ghidra 0x17F17-0x17F38, 0x17F64 fd2_render_status_screen_static_layout；data DATO.DAT[0]+0x0；run 讀快照的單位陣列：0 號的 +7 是 0，1 號的 +7 是 9 | 修改 | 補上這一筆是誰的肖像；1 號單位畫的不是自己的肖像，原來看不出來 |
| 等待按鍵的兩個呼叫點，回傳的掃描碼不被讀取，1 是 Esc | ghidra 0x17B06-0x17B19, 0x17CE6-0x17CF0 fd2_open_char_status_screen；ghidra 0x16E18-0x16E1F fd2_wait_for_input_dialog_with_blink；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並記錄替身的呼叫：0 號 1 次、1 號 2 次 | 保留 |  |
| 音效與清鍵盤緩衝區的替身不影響路徑 | ghidra 0x17B2E-0x17B33, 0x17C56-0x17C5B, 0x17D26-0x17D2B fd2_open_char_status_screen；ghidra 0x17EDE-0x17EE3 fd2_open_status_screen_with_slide_in；ghidra 0x17EE8；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並記錄替身的呼叫：音效 4 次與 6 次，清鍵盤緩衝區各 1 次 | 修改 | 原寫「音效驅動與鍵盤緩衝區」，改寫它們在這裡做什麼與在哪裡呼叫 |
| 兩個繪圖函式只寫像素，只在畫格迴圈之外被呼叫 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x18795-0x187D5 fd2_render_hp_or_mp_bar_proportional；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並記錄呼叫位址：都在外框、能力值面板、道具格與法術清單的函式中 | 修改 | 只刪去「屬於別的單位」並調整語序 |

## L27-27 1:26230affbc61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 套用的四筆紀錄 | ghidra 0x17D6A fd2_open_char_status_screen；ghidra 0x1C2D5 fd2_build_usable_spell_list；ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x16900 fd2_assemble_dialog_frame_layered；repo tests/timing/shared_epilogue.tsv:8,19,20；repo tests/timing/register_move.tsv:3；run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：0 號單位原版 1648333 條、重建版 1648324 條，差 9＝1＋1＋6＋1，1 號單位 2697331 條與 2697319 條，差 12＝1＋2＋8＋1，等於四個函式的執行次數 | 保留 |  |

## L29-31 3:07d398ab6d60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `char_idx`，兩邊的單位資料相同，畫格數固定 | ghidra 0x17AF8, 0x17B10, 0x17C40 fd2_open_char_status_screen；run 比對兩邊快照：21 個單位的資料完全相同 | 保留 |  |

## L33-49 17:446493362244

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、肖像資源與兩個驅動呼叫 | repo tools/timing/spec.md；data DATO.DAT[0]；run `parse_spec` 解析通過，模擬時兩邊都返回 | 保留 |  |
| 各行 `stub` 與效果、`track`、`epilogue`、`allocation`，與正文逐項相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:8,19,20；repo tests/timing/register_move.tsv:3 | 保留 |  |
