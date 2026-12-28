# tests/timing/screen_block_restore.md

判斷者：agent
commit：2fa59b897

## L3-3 1:f722b52b272a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的檔案與位址；把存下的區塊（檔頭加寬 × 高 byte 像素）放回原來的表面 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop；src src/gfx/blitspr.c:2683-2693 fd2_restore_screen_block_from_buffer；src src/gfx/blitspr.c:1412-1432 fd2_restore_block_loop；src src/include/gfx.h:604-608 | 修改 | 只補上兩個函式的原版位址 |
| 寬、高存進兩個全域，以 ESI、EDI、EBP 傳像素、目的與列距呼叫迴圈 | ghidra 0x4E930-0x4E94C fd2_restore_screen_block_from_buffer | 保留 | |
| 高是列計數，寬是每列 REP MOVSB 的重複次數 | ghidra 0x4E956-0x4E96C fd2_restore_block_loop | 保留 | |
| 位移、像素的值、目的位址與列距不影響路徑 | ghidra 0x4E947 fd2_restore_screen_block_from_buffer；ghidra 0x4E964-0x4E96C fd2_restore_block_loop | 保留 | 唯一的分支 0x4E96C 只看列數 |

## L5-11 6:c9725ad556dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動先存後還原，用相同的表面與列距；遊戲也是 | ghidra 0x15E7C-0x15E88 fd2_cleanup_dialog_sprite_buffer；ghidra 0x16657-0x1668E, 0x16700-0x16712 fd2_play_dialog_open_animation；ghidra 0x16B5F-0x16B95, 0x16C1A-0x16C45 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x1F449-0x1F4F9 fd2_render_phase_banner_frame；ghidra 0x104A5-0x104D6, 0x10536-0x105CA fd2_load_save_and_init_engine；ghidra 0x1A624-0x1A655, 0x1A6B5-0x1A749 fd2_run_full_turn_cycle；ghidra 0x1EA71-0x1EAA0 fd2_animate_attack_hit_sequence；ghidra 0x1EB74-0x1EBF8 fd2_animate_combat_panels_open | 修改 | 原寫「輸入是遊戲真正保存的區塊」；內容取自快照的工作區，但兩種小尺寸不是遊戲存下的 |
| 24 × 20 與 24 × 16 是判斷者選的小尺寸，遊戲沒有 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F2B-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x619A9 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本讀各還原點對應的精靈（第 5 項第 0、0x50-0x5B 張，第 6 項第 0-0x2F 張）的寬高，沒有這兩種 | 修改 | 原寫這兩種是遊戲中對話框精靈表的圖蓋住的，由 fd2_blit_indexed_sprite_with_alloc 在戰場視窗以列距 0x1C8 存下；該函式只有兩個呼叫者，都在畫面 0xA0000 以列距 0x140 存下 24 × 24 的第 0 張 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層，遊戲中的表面是 0xA0000、列距 0x140 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation；src src/include/gfx.h:148-149；src src/include/dialog.h:121 | 保留 | |

## L13-13 1:3f9ddcf1a0be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲還原的其他區塊以精靈的寬高為準：標記 24 × 24，階段橫幅 75 × 14、63 × 14、72 × 14，回合數橫幅 87 × 20 | ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x1F439-0x1F48F fd2_render_phase_banner_frame；ghidra 0x1A525-0x1A5E8, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；data FDOTHER.DAT[5]；run 自寫腳本讀第 0、0x50、0x51、0x52、0x5B 張的寬高 | 修改 | 新增；寫出遊戲實際還原的尺寸，取代原本不成立的說法 |
| 只有一條路徑，寬高只改變列數與重複次數 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop | 修改 | 補上驅動的尺寸與遊戲不同仍然有效的理由 |
| 不讀遊戲狀態，只用一張快照 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop | 保留 | |
| 保存函式不在這裡追蹤，它的計數規格是 screen_block_save.md | repo tests/timing/screen_block_save.md | 修改 | 原寫「屬於別的單位」；改成指出是哪一份規格 |

## L15-15 1:531e814855c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲還原的區塊沒有寬或高為 0 的 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：各還原點對應的精靈寬高都大於 0；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation | 修改 | 原寫「不在真實資料中」；改成只說查過的範圍 |
| 寬為 0 時每列不複製，高為 0 時跑 65536 列 | ghidra 0x4E954-0x4E96C fd2_restore_block_loop | 保留 | |

## L17-22 5:2585adbfbcf3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式的指紋取檔頭的寬、高；位移、目的與列距只決定寫到哪裡 | ghidra 0x4E930-0x4E949 fd2_restore_screen_block_from_buffer | 保留 | |
| 迴圈的指紋取兩個全域，都是呼叫者剛寫入的；暫存器只決定讀寫的位址 | ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer；ghidra 0x4E956-0x4E968 fd2_restore_block_loop | 保留 | |

## L24-34 11:859d2ab248b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（第 24-34 行）：CH02 待命、三組存下與還原、兩行 track；參數順序是區塊、寬、高、基底、位移、列距與區塊、基底、列距 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E949 fd2_restore_screen_block_from_buffer；ghidra 0x627B4 data_fd2_graphics_blit_width；ghidra 0x627B6 data_fd2_graphics_blit_row_count；repo tools/timing/spec.md；src src/include/gfx.h:47-49；run `tools/timing/timing.py` 的 `parse_spec` 讀入成功；run 計算：第三組最後讀到工作區 +0xA77A，在工作區 0x25680 bytes 之內 | 保留 | |
