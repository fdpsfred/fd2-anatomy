# tests/timing/raw_sprite_blit.md

判斷者：agent
commit：b0790f8ed

## L3-3 1:4ff90eed7a14

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址；把標頭加寬 × 高 byte 原始像素的圖逐列複製，值為 0 也照寫 | ghidra 0x4E9BB-0x4E9E3 fd2_blit_sprite_raw_with_header；src src/gfx/blitspr.c:1597-1619 fd2_blit_sprite_raw_with_header | 修改 | 只補上原版位址 |
| 高度決定列迴圈的次數，寬度決定每列 REP MOVSB 的重複次數 | ghidra 0x4E9C8-0x4E9DF fd2_blit_sprite_raw_with_header | 修改 | 意思不變；把讀出寬、高的指令與使用它們的指令分開標位址 |
| 像素的值、目的位址與列距不影響路徑 | ghidra 0x4E9BF, 0x4E9C5, 0x4E9D4-0x4E9DF fd2_blit_sprite_raw_with_header | 保留 | 唯一的分支 0x4E9DF 只看列數 |

## L5-18 13:56dd4350b4f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 介面精靈表是 FDOTHER.DAT 第 5 項，由 main 在啟動時載入，之後沒有程式改寫指標，任何快照都有 | ghidra 0x25CE5-0x25CFA main；ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；data FDOTHER.DAT[5]；run 自寫腳本比對原版 CH01、CH02、CH30 待命快照：指標指向的內容都與這一筆逐 byte 相同 | 修改 | 補上位址與理由：寫入這個指標的只有 0x25CFA 一處 |
| 唯一的呼叫者從表 +6 起的 dword 位移表取圖 | ghidra 0x16867-0x1687C fd2_blit_sheet_sprite_at_offset | 保留 | 對 0x4E9BB 的引用只有 0x1687C 一處 |
| 十張圖的編號與寬高 | data FDOTHER.DAT[5]；run 自寫腳本由規格的位移算出編號（位移 = 6 + 編號 × 4）並讀標頭，與表格相同 | 修改 | 原本列成一句話並說「涵蓋每一種寬高」；漏了 20 × 8 與 6 × 8 兩種，改成表格並在下一段寫明沒有涵蓋的 |
| 第 1、5、0xA、0xD 張是對話框的左上角、上緣第一格、左緣中間格與底 | ghidra 0x16906-0x16910, 0x1697E-0x1698B, 0x16AB4-0x16AD0, 0x16B02-0x16B25 fd2_assemble_dialog_frame_layered；src src/include/gfx.h:361-373 | 修改 | 原寫「框線與底」，改成寫出驅動實際取的是哪一格 |
| 第 0x12 張是等待按鍵的提示箭頭 | ghidra 0x16CD0-0x16CEB, 0x16D27-0x16D4E fd2_wait_for_input_dialog_with_blink | 保留 | |
| 第 0x17 張是 HP 條的左端 | ghidra 0x1E759-0x1E763 fd2_render_combat_hp_bar_segments；ghidra 0x18007-0x18015 fd2_render_full_char_stat_panel；ghidra 0x17D8F-0x17D9B fd2_render_horizontal_bar_segments | 修改 | 原寫「HP／MP 條的段」，改成這一張實際的用途 |
| 第 0x35 張是狀態面板上非敵方的陣營旗，第 0x37 張是中毒的狀態圖示 | ghidra 0x18244-0x18269, 0x1827F-0x182A3 fd2_render_full_char_stat_panel；src src/include/common.h:363 | 修改 | 補上是哪一種旗與哪一個狀態 |
| 第 0x3B 張是武器的道具框，第 0x40 張是攻擊力數值前的標籤 | ghidra 0x18747-0x18758, 0x18505-0x18536, 0x185C3-0x185E6 fd2_render_inventory_item_grid | 修改 | 補上是哪一種道具框與哪一個標籤；類型小於 0x15 的是武器 |

## L20-20 1:b1bc0532cb0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動沒有涵蓋的兩種寬高：法術清單的 MP 標籤 20 × 8、價格前的金幣 6 × 8 | ghidra 0x1CF52-0x1CF72 fd2_draw_spell_selection_list；ghidra 0x2DE89-0x2DEAF fd2_render_shop_item_grid；ghidra 0x30B1F-0x30B4A fd2_render_revive_members_grid；ghidra 0x54147 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr；ghidra 0x2E35C, 0x2E37E, 0x2E38E-0x2E3A7 fd2_run_town_shop_menu；ghidra 0x30756-0x3076B fd2_run_town_church_menu；data FDOTHER.DAT[5]；data FDOTHER.DAT[12]；data FDOTHER.DAT[14]；data FDOTHER.DAT[29]；data FDOTHER.DAT[63]；run 自寫腳本逐一列出 45 個呼叫點取的圖並讀標頭：只有這兩種寬高不在驅動中，商店與教會載入的四筆圖集第 0xF 張都是 6 × 8 | 修改 | 新增；原文說每一種寬高都涵蓋 |
| 它們走同一條路徑，只有重複次數不同 | ghidra 0x4E9BB-0x4E9E3 fd2_blit_sprite_raw_with_header | 修改 | 新增；說明為什麼沒有涵蓋也不影響路徑 |
| 遊戲畫的圖沒有寬或高為 0 的；寬為 0 時每列不複製，高為 0 時 65536 列 | ghidra 0x4E9D5-0x4E9DF fd2_blit_sprite_raw_with_header；data FDOTHER.DAT[5]；run 自寫腳本讀 45 個呼叫點取的每張圖的標頭：寬高都不是 0 | 修改 | 原寫「不在真實資料中」；查過的是遊戲以這個函式畫的圖，改成只說這個範圍 |

## L22-22 1:0340d0e4cd94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前五個呼叫畫到工作區的戰場視窗左上角、列距 0x1C8，後五個畫到測試緩衝區、列距 0x140 | repo tests/timing/raw_sprite_blit.md；repo tools/timing/spec.md；src src/include/gfx.h:15,47-49 | 修改 | 原文只列兩種列距，補上哪幾個呼叫用哪一種 |
| 遊戲畫到工作區的只有 HP／MP 條的段，其他圖都用 0x140 | ghidra 0x1E681-0x1E69F, 0x1E6BC, 0x1E710 fd2_render_combat_combatant_panels；ghidra 0x18C01-0x18C14 fd2_wait_input_with_status_panel_repaint；ghidra 0x18CC9-0x18CFA fd2_render_mini_char_status_panel；ghidra 0x16724, 0x1676A, 0x167B0, 0x167F6, 0x1683C fd2_play_dialog_open_animation；ghidra 0x17F42 fd2_render_status_screen_static_layout；ghidra 0x195E9 fd2_dialog_open_speaker_portrait；ghidra 0x2C7BE fd2_play_final_chapter_30_ending；ghidra 0x16CD8, 0x16D3B, 0x16DBA fd2_wait_for_input_dialog_with_blink；ghidra 0x1825D, 0x18292 fd2_render_full_char_stat_panel；ghidra 0x18516, 0x185D0, 0x1860A, 0x18635, 0x18666 fd2_render_inventory_item_grid；ghidra 0x1CF5A fd2_draw_spell_selection_list；ghidra 0x2DCB0, 0x2DD72, 0x2DDAC, 0x2DDD7, 0x2DE08, 0x2DE91 fd2_render_shop_item_grid；ghidra 0x30B27 fd2_render_revive_members_grid | 修改 | 原寫「目的照遊戲的兩種用法」，會讓人以為遊戲也把對話框框線與箭頭畫到工作區 |
| 函式不讀遊戲狀態，只用一張快照 | ghidra 0x4E9BB-0x4E9E3 fd2_blit_sprite_raw_with_header | 保留 | |

## L24-28 4:b032592bc047

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取標頭 4 bytes：兩個 LODSW 讀出寬與高，像素不影響指令與重複次數 | ghidra 0x4E9C8, 0x4E9CD, 0x4E9D8 fd2_blit_sprite_raw_with_header | 保留 | |
| 目的與列距只決定寫到哪裡，不列入 | ghidra 0x4E9BF, 0x4E9C5, 0x4E9DB fd2_blit_sprite_raw_with_header | 保留 | |

## L30-43 14:876514060282

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、十個呼叫、一行 track；參數順序是目的、圖、列距，指紋與正文相同 | ghidra 0x4E9BF-0x4E9C5 fd2_blit_sprite_raw_with_header；repo tools/timing/spec.md；data FDOTHER.DAT[5]；run `tools/timing/timing.py` 的 `parse_spec` 讀入成功，十個位移對應第 1、5、0xA、0xD、0x12、0x17、0x35、0x37、0x3B、0x40 張 | 保留 | |
