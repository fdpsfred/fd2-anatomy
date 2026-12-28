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

## L5-11 6:6c961c89eb37

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動先存後還原，用相同的表面與列距；遊戲也是 | ghidra 0x15E7C-0x15E88 fd2_cleanup_dialog_sprite_buffer；ghidra 0x16657-0x1668E, 0x16700-0x16712 fd2_play_dialog_open_animation；ghidra 0x16B5F-0x16B95, 0x16C1A-0x16C45 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x1F449-0x1F4F9 fd2_render_phase_banner_frame；ghidra 0x104A5-0x104D6, 0x10536-0x105CA fd2_load_save_and_init_engine；ghidra 0x1A624-0x1A655, 0x1A6B5-0x1A749 fd2_run_full_turn_cycle；ghidra 0x1EA71-0x1EAA0 fd2_animate_attack_hit_sequence；ghidra 0x1EB74-0x1EBF8 fd2_animate_combat_panels_open | 修改 | 原寫「輸入是遊戲真正保存的區塊」；內容取自快照的工作區，但兩種小尺寸不是遊戲存下的 |
| 位移與保存的規格相同；87 × 20 是回合數橫幅的尺寸，欄 0x74 相同；75 × 14 是階段橫幅蓋住的範圍 | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1F439-0x1F461 fd2_render_phase_banner_frame；data FDOTHER.DAT[5]；run 自寫腳本：第 5 項第 0x5B 張是 87 × 20、第 0x50 張是 75 × 14；run 計算：0x9614 = 0x54 × 0x1C8 + 0x74、0x9265 = 0x52 × 0x1C8 + 0x55 | 修改 | 原是判斷者選的 24 × 20 與 24 × 16，遊戲沒有這兩種尺寸，換成遊戲的；回合數橫幅與對話框一層的列與遊戲不同（0x1A6A8-0x1A6B2、0x166A1-0x166C3），說明寫在 screen_block_save.md |
| 0x136 × 0x56 是對話框開啟動畫存下的一層，遊戲中的表面是 0xA0000、列距 0x140 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation；src src/include/gfx.h:148-149；src src/include/dialog.h:121 | 保留 | |

## L13-13 1:3fbb23ba6b3e

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲還原的其他區塊以精靈的寬高為準：標記 24 × 24，階段橫幅 75 × 14、63 × 14、72 × 14，回合數橫幅 87 × 20 | ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x1F439-0x1F48F fd2_render_phase_banner_frame；ghidra 0x1A525-0x1A5E8, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；data FDOTHER.DAT[5]；run 自寫腳本讀第 0、0x50、0x51、0x52、0x5B 張的寬高 | 修改 | 新增；寫出遊戲實際還原的尺寸，取代原本不成立的說法 |
| 只有一條路徑，寬高只改變列數與重複次數，三種尺寸走完全部的路徑 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 6 個驅動呼叫：兩個函式的每條指令與跳躍方向都走到 | 修改 | 原來要說明驅動的尺寸與遊戲不同為什麼仍有效；尺寸換成遊戲的之後不需要 |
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

## L24-34 11:8ffd7eaa314f

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、三種尺寸、兩行 track；參數順序與正文相同 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E949 fd2_restore_screen_block_from_buffer；repo tools/timing/spec.md；src src/include/gfx.h:41-53；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 6 個驅動呼叫：全部返回，沒有讀寫到緩衝區之外 | 修改 | 兩種尺寸與位移換成遊戲的 |
