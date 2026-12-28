# tests/timing/screen_block_save.md

判斷者：agent
commit：39b953171

## L3-3 1:116a2ebeca18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的檔案與位址；把矩形區塊存成檔頭加寬 × 高 byte 像素 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；src src/gfx/blitspr.c:2776-2790 fd2_save_screen_block_to_buffer；src src/gfx/blitspr.c:1507-1528 fd2_save_block_loop；src src/include/gfx.h:604-608 | 修改 | 補上兩個函式的原版位址 |
| 存下的區塊供還原函式放回 | ghidra 0x15E7C-0x15E88 fd2_cleanup_dialog_sprite_buffer；ghidra 0x1F290-0x1F291, 0x1F2B6-0x1F2B7 fd2_animate_phase_banner_slide_in | 修改 | 原寫「之後由還原函式放回」；有些呼叫者存下後直接釋放、不放回，改成說明用途 |
| 寬、高的低 16 位元寫進檔頭與兩個全域，以 ESI、EDI、EBP 傳來源、目的與列距呼叫迴圈 | ghidra 0x4E973-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x627B4 data_fd2_graphics_blit_width；ghidra 0x627B6 data_fd2_graphics_blit_row_count | 保留 | |
| 高是列計數，寬是每列 REP MOVSB 的重複次數 | ghidra 0x4E9A2-0x4E9B8 fd2_save_block_loop | 保留 | |
| 緩衝區位址、表面基底、位移、列距與像素的值不影響路徑 | ghidra 0x4E992-0x4E995 fd2_save_screen_block_to_buffer；ghidra 0x4E9B0-0x4E9B8 fd2_save_block_loop | 修改 | 原寫位移「只加到 ESI」；0x4E992 的 STOSD 也把它存進檔頭。唯一的分支 0x4E9B8 只看列數 |

## L5-11 6:5cb1d5a54fc8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容取自快照的工作區；24 × 20 與 24 × 16 是判斷者選的小尺寸，遊戲沒有 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F23-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x104BE-0x104D6, 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A525-0x1A53B, 0x1A5CF-0x1A5E8, 0x1A63D-0x1A655, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1E64D-0x1E672, 0x1E6CA-0x1E6F0 fd2_render_combat_combatant_panels；ghidra 0x1EA61-0x1EA81 fd2_animate_attack_hit_sequence；ghidra 0x1EB64-0x1EBB4 fd2_animate_combat_panels_open；ghidra 0x1F274-0x1F2AE fd2_animate_phase_banner_slide_in；ghidra 0x1F356-0x1F390 fd2_animate_phase_banner_slide_out；ghidra 0x1F439-0x1F48F fd2_render_phase_banner_frame；ghidra 0x25CE5-0x25CFA, 0x25D19-0x25D2E main；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本讀兩張精靈表每一張的寬高：第 5 項只有第 0x37-0x3F 張是 24 × 20，沒有任何呼叫點選它們，也沒有 24 × 16，第 6 項兩種都沒有 | 修改 | 原寫三種都是遊戲真正保存的區塊，這兩種是對話框精靈表的圖蓋住的，由 fd2_blit_indexed_sprite_with_alloc 在戰場視窗以列距 0x1C8 保存；該函式只有兩個呼叫者，都在畫面 0xA0000 以列距 0x140 存下 24 × 24 的第 0 張 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層，遊戲中的表面是 0xA0000、列距 0x140 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation；src src/include/gfx.h:147-150；src src/include/dialog.h:121 | 保留 | |
| 表面、列距與三個位移 | src src/include/gfx.h:41-53；run 計算：0x5598 = 48 × 0x1C8 + 24、0x2AF0 = 24 × 0x1C8 + 48、0x3C05 = 48 × 0x140 + 5 | 修改 | 原寫「視窗中的一格」與「一列加上 WIDE_PANEL_MARGIN」；改成表格並寫出數值 |

## L13-13 1:d1aa9b010548

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲保存的其他區塊以精靈的寬高為準；標記 24 × 24 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F2B-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；data FDOTHER.DAT[5]；run 查保存函式的 7 個呼叫位址：5 個在對話框開啟動畫，其餘是這兩個函式，自寫腳本讀第 0 張是 24 × 24 | 修改 | 新增；寫出遊戲實際保存的尺寸，取代原本不成立的說法 |
| 在工作區以列距 0x1C8 存下的階段橫幅、回合數橫幅與戰鬥面板的尺寸 | ghidra 0x1F439-0x1F48F fd2_render_phase_banner_frame；ghidra 0x1A525-0x1A53B, 0x1A5CF-0x1A5E8, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1E64D-0x1E672, 0x1E6CA-0x1E6F0 fd2_render_combat_combatant_panels；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：第 5 項第 0x50、0x51、0x52、0x5B 張是 75 × 14、63 × 14、72 × 14、87 × 20，第 6 項第 0x30 張是 82 × 16 | 修改 | 新增；舉出列距 0x1C8 的表面上實際保存的尺寸 |
| 只有一條路徑，寬高只改變列數與重複次數 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop | 修改 | 補上驅動的尺寸與遊戲不同仍然有效的理由 |
| 不讀遊戲狀態，只用一張快照 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop | 保留 | |

## L15-15 1:dfd3856dd38f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲保存的區塊沒有寬或高為 0 的 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：兩張精靈表每一張的寬高都大於 0；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation | 修改 | 原寫「不在真實資料中」；改成說明是哪些資料 |
| 寬為 0 時每列不複製，高為 0 時跑 65536 列 | ghidra 0x4E9A0-0x4E9B8 fd2_save_block_loop | 修改 | 原寫「不複製、65536 列」，看不出哪一個對應寬、哪一個對應高 |

## L17-22 5:5add8c3f3e60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式的指紋取寬、高；其餘參數只決定讀寫的位址，位移另外存進檔頭 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer | 修改 | 原寫位移也只決定讀寫的位址；0x4E992 把它存進檔頭，不影響路徑 |
| 迴圈的指紋取兩個全域，都是呼叫者剛寫入的；暫存器只決定讀寫的位址 | ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E9A2-0x4E9B4 fd2_save_block_loop | 保留 | |

## L24-31 8:027744f98ab4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（第 24-31 行）：CH02 待命、三次保存、兩行 track；參數順序是緩衝區、寬、高、基底、位移、列距 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；repo tools/timing/spec.md；src src/include/gfx.h:41-53；run `tools/timing/timing.py` 的 `parse_spec` 讀入成功；run 計算：三次最遠讀到工作區 +0xF810 之前，在工作區 0x25680 bytes 之內 | 保留 | |
