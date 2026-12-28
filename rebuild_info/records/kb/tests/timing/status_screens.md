# tests/timing/status_screens.md

判斷者：agent
commit：9101ac46b

## L3-7 4:4fd3f9a8b440

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫 `src/ui_menu/status.c` 的三個入口 | src src/ui_menu/status.c:936 fd2_equip_unequip_inventory_menu；src src/ui_menu/status.c:444 fd2_open_party_status_overview_screen；src src/ui_menu/status.c:565 fd2_inventory_selection_modal_dispatch；repo tests/timing/status_screens.md | 保留 | |
| 裝備選單先開狀態畫面：三塊 64000 byte 緩衝區、靜態版面、12 格滑入 | ghidra 0x1C010 fd2_equip_unequip_inventory_menu；ghidra 0x17E16-0x17E47, 0x17E87-0x17EA3, 0x17EC8 fd2_open_status_screen_with_slide_in；ghidra 0x17FB6 fd2_render_status_screen_static_layout | 保留 | 0xFA00 = 64000；畫格編號 11 到 0 |
| `malloc` 在快照的 heap 中配置得出來 | run 以 x86 模擬器從原版與重建版的 CH02 待命快照執行規格的 4 個呼叫：全部返回，`malloc` 的 11 次呼叫都成功，沒有走到擴大 heap 的路徑 | 保留 | |
| 讀到 Esc 後 12 格滑出、釋放三塊緩衝區 | ghidra 0x1C044, 0x1C0F9-0x1C13D fd2_equip_unequip_inventory_menu | 保留 | |
| 部隊總覽 12 格滑入，等待迴圈執行一次，12 格滑出 | ghidra 0x1B2E9, 0x1B2EE-0x1B383, 0x1B38E-0x1B3EC fd2_open_party_status_overview_screen；run 模擬：滑入與滑出的四個步驟函式各 12 次，等待迴圈 1 次 | 修改 | 原寫「滑入、有鍵時滑出」，補上格數與等待迴圈的次數 |
| 背包選取畫面按 Esc 取消，先開狀態畫面，12 格滑出、釋放三塊緩衝區 | ghidra 0x1B948, 0x1B96A-0x1B98D, 0x1B9A7-0x1B9C9 fd2_inventory_selection_modal_dispatch | 保留 | |

## L9-9 1:ab64fe6914d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個畫格迴圈的位址，格與格之間都沒有等待 | ghidra 0x17EBD, 0x17EC8 fd2_open_status_screen_with_slide_in；ghidra 0x1C0DD-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1B96E-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1B294-0x1B2EC, 0x1B395-0x1B3EC fd2_open_party_status_overview_screen；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame | 修改 | 原來只說其中兩個迴圈沒有等待，看起來像其他的有；五個都沒有。部隊總覽的兩段原來沒有寫位址 |

## L11-11 1:3fdf26ac48ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 照常執行並計入的函式 | run 模擬 4 個呼叫並記錄進入的函式：列出的函式都執行到；ghidra 0x1C047-0x1C04E fd2_equip_unequip_inventory_menu | 修改 | 刪掉 `fd2_count_occupied_inventory_slots`：讀到 Esc 時 0x1C047 就跳到滑出，不會呼叫它。補上漏列的 `fd2_decode_dialog_pixel_byte` |
| `fd2_display_dialog_scene` 畫名稱與勝敗條件 | src src/gfx/rndstat.c:232-242 fd2_render_full_char_stat_panel；src src/gfx/rndstat.c:412 fd2_render_inventory_item_grid；src src/gfx/rndstat.c:905-919 fd2_render_party_status_overview_content；ghidra 0x1B578-0x1B5E5 fd2_render_party_status_overview_content | 修改 | 原來只寫「畫名稱」；部隊總覽用它畫這一章的勝利與失敗條件 |
| 0x1C03A 取得道具編號在判斷 Esc 之前，取消時回傳值不被使用 | ghidra 0x1C03A-0x1C047, 0x1C05E fd2_equip_unequip_inventory_menu | 保留 | |
| 文字與道具資料的函式照常執行，組語版的指令數等於原版 | src src/gfx/blitspr.c:1976 fd2_blit_glyph_1bpp_with_outline；src src/table/table.c:59 fd2_get_item_effect_entry；run 模擬兩邊：這 4 個呼叫的條數差正好等於套用的紀錄 | 修改 | 只搬位置：原來寫在「不執行的函式」表格中，容易誤讀成不執行 |
| 道具格的分支依真實的道具決定 | ghidra 0x1873C-0x18747, 0x185C3, 0x185FD, 0x18622 fd2_render_inventory_item_grid | 保留 | |

## L13-13 1:0afcbca13f44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到的路徑 | run 模擬並列出沒有執行到的指令；ghidra 0x1C04D-0x1C0D4 fd2_equip_unequip_inventory_menu；ghidra 0x18101, 0x1812E, 0x18178, 0x18251, 0x18288-0x182AB fd2_render_full_char_stat_panel；ghidra 0x1864D-0x186DC fd2_render_inventory_item_grid；ghidra 0x1B5B5-0x1B5C3 fd2_render_party_status_overview_content | 修改 | 新增；規格沒有走到的路徑要寫明 |
| 方向鍵、確認鍵與再讀一次鍵的路徑沒有走到 | ghidra 0x1BA3D, 0x1BA86, 0x1BAD2, 0x1BB03, 0x1BB3F, 0x1BB44, 0x1BB78-0x1BB85 fd2_inventory_grid_input_step；ghidra 0x1C02F-0x1C031 fd2_equip_unequip_inventory_menu；ghidra 0x1B966-0x1B968 fd2_inventory_selection_modal_dispatch | 修改 | 新增；讀鍵的替身固定回傳 1，前面的比較都不相等，直接回傳 -1 |
| 文字控制碼的處理沒有走到，畫的文字都沒有控制碼 | ghidra 0x1630D-0x1631C, 0x15FC4-0x163E6, 0x1645F fd2_display_dialog_scene；run 讀原版 CH02 待命快照的文字表：0 號單位的名稱、種族、職業、三件道具與 CH02 的勝敗條件，除了結尾的 -1 都沒有負值 | 修改 | 新增 |

## L15-25 11:68130a38beed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待函式，驅動呼叫沒有走到 | run 模擬並記錄替身的呼叫位址：三個 `marker` 都是 0 次 | 修改 | 補上沒有走到 |
| 讀肖像資源的替身，第 0 筆就是 0 號單位的肖像 | ghidra 0x17F17-0x17F38, 0x17F64 fd2_render_status_screen_static_layout；ghidra 0x1129F fd2_load_dat_resource；data DATO.DAT[0]+0x0；run 讀快照的單位陣列：0 號的 +7 是 0 | 修改 | 補上為什麼選第 0 筆 |
| 讀鍵的替身回傳 Esc 的掃描碼 | ghidra 0x1BA32, 0x1BB78-0x1BB85 fd2_inventory_grid_input_step；ghidra 0x16E18 fd2_wait_for_input_dialog_with_blink | 保留 | |
| 等待迴圈從 0x1B2EE 起，有鍵就離開，原函式有鍵時回傳 1 | ghidra 0x1B2EE, 0x1B37D-0x1B383 fd2_open_party_status_overview_screen；ghidra 0x10642-0x1064C fd2_check_keyboard_buffer_nonempty | 修改 | 原寫 0x1B2F3，那是呼叫之後存回傳值的指令；迴圈從 0x1B2EE 的 `CALL` 開始 |
| `fd2_display_dialog_scene` 每畫一個字也呼叫它，不影響結果 | ghidra 0x16486-0x1649C fd2_display_dialog_scene；ghidra 0x181B5, 0x1854E, 0x1B586, 0x1B5C6；run 模擬：90 次由這裡呼叫 | 修改 | 新增；替身的效果也作用在這裡 |
| 三個人數只交給不執行的繪圖函式 | ghidra 0x1B512-0x1B575 fd2_render_party_status_overview_content | 修改 | 只刪去「屬於別的單位」 |
| 每一格搬像素的函式有自己的規格 | repo tests/timing/render_status_screen_slide_frame.md；repo tests/timing/slide_panel_step_left_main.md；repo tests/timing/slide_panel_step_right_main.md；repo tests/timing/slide_panel_step_top_small.md；repo tests/timing/slide_panel_step_bottom_main.md；repo tests/timing/slide_panel_step_bottom_small.md；ghidra 0x18409 fd2_render_status_screen_slide_frame | 保留 | |
| 重畫戰場與動畫的函式，工作量隨 BIOS tick 與動畫相位改變 | ghidra 0x11EFF, 0x121CF fd2_composite_battle_tile_map；ghidra 0x127F1, 0x128FC fd2_paint_char_sprite_at_world_pos；ghidra 0x12987-0x129EB fd2_tick_map_anim_phases；ghidra 0x4DFCE-0x4DFDE fd2_update_palette_cycle_anim；run 讀快照的 tick：原版 0x233，重建版 0x29B | 修改 | 原來只寫動畫相位；這些函式也直接讀 BIOS tick |
| 五個繪圖函式只寫像素 | src src/gfx/rndstat.c:475-590 fd2_render_number_white_when_full；src src/gfx/blitspr.c:245-300 fd2_blit_sheet_sprite_at_offset；ghidra 0x187D6-0x1888F fd2_render_decimal_number_to_buffer | 修改 | 只刪去「屬於別的單位」 |
| 清鍵盤緩衝區與音效不影響路徑 | ghidra 0x17EDE-0x17EEE fd2_open_status_screen_with_slide_in；ghidra 0x1B389, 0x1B413 fd2_open_party_status_overview_screen | 修改 | 原來的理由是「屬於別的單位」，改寫它們做什麼 |

## L27-27 1:6dc44b989247

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式套用的紀錄 | ghidra 0x1B418 fd2_open_party_status_overview_screen；ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x16900 fd2_assemble_dialog_frame_layered；repo tests/timing/shared_epilogue.tsv:6,8；repo tests/timing/register_move.tsv:3；run 模擬兩邊：裝備選單與背包選取各差 10 條（9 次 `fd2_display_dialog_scene`、1 次外框），部隊總覽差 5 條（4 次加自己的結尾） | 保留 | |
| 裝備選單的結尾不套用，兩邊都是一條 `JMP` | ghidra 0x1C13D fd2_equip_unequip_inventory_menu；run 反組譯重建版快照的這個函式：最後一條是 `JMP`，目標是 `fd2_open_party_status_overview_screen` 結尾的 `ADD ESP,4` | 修改 | 只補上結尾的位址 0x1C13D |

## L29-34 6:20a633e0ca19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開狀態畫面的指紋：參數與驅動呼叫序號 | ghidra 0x17E83, 0x17E97, 0x17EA3 fd2_open_status_screen_with_slide_in；run 模擬：第一次 `malloc` 在第 1 個驅動呼叫是 208 條，在第 3、4 個是 234 條，兩邊相同 | 修改 | 補上為什麼參數相同還要用驅動呼叫的序號 |
| 裝備選單的指紋 | ghidra 0x1C00B-0x1C010, 0x1C0F9 fd2_equip_unequip_inventory_menu | 修改 | 原寫「同上」，改成完整句子 |
| 部隊總覽沒有參數；重畫與否看 tick 與 `EBP` | ghidra 0x1B2F6-0x1B300 fd2_open_party_status_overview_screen；repo tools/timing/spec.md；run 模擬兩邊：重畫都執行 1 次 | 修改 | 補上 tick 的影響；路徑取決於它，不能只說沒有參數 |
| 背包選取的指紋，第 2 個參數原樣傳下去，呼叫者傳 0 或 1 | ghidra 0x1B95A, 0x1B98A fd2_inventory_selection_modal_dispatch；ghidra 0x1BB49 fd2_inventory_grid_input_step；ghidra 0x19301, 0x1AAE3, 0x1BCDE, 0x1BE9D, 0x1BF57, 0x1BFCD | 修改 | 補上第 2 個參數只在按確認時才被看 |

## L36-74 39:bcfec7008225

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、肖像資源與 4 個驅動呼叫 | repo tools/timing/spec.md；data DATO.DAT[0]；run `parse_spec` 解析通過，模擬 4 個呼叫都返回 | 保留 | |
| `marker`、`stub` 與效果、`track` 的指紋項、`epilogue`、`allocation`，與正文的兩張表逐項相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv；repo tests/timing/register_move.tsv | 保留 | |
