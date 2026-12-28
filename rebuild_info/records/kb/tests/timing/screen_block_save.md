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

## L5-11 6:331822620100

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 87 × 20 是回合數橫幅的尺寸，欄 0x74 相同；75 × 14 是階段橫幅蓋住的範圍 | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1F439-0x1F461 fd2_render_phase_banner_frame；data FDOTHER.DAT[5]；run 自寫腳本：第 5 項第 0x5B 張是 87 × 20、第 0x50 張是 75 × 14；run 計算：0x9614 = 0x54 × 0x1C8 + 0x74、0x9265 = 0x52 × 0x1C8 + 0x55 | 修改 | 原是判斷者選的 24 × 20 與 24 × 16，遊戲沒有這兩種尺寸，換成遊戲的 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層，遊戲中的表面是 0xA0000、列距 0x140 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation；src src/include/gfx.h:147-150；src src/include/dialog.h:121 | 保留 | |
| 表面、列距與三個位移 | src src/include/gfx.h:41-53；run 計算：0x9614 = 0x54 × 0x1C8 + 0x74、0x9265 = 0x52 × 0x1C8 + 0x55、0x3C05 = 48 × 0x140 + 5 | 修改 | 階段橫幅的位移是遊戲中的位置；另外兩個的列與遊戲不同，正文另外說明 |

## L13-13 1:c0b921b7bdd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲在工作區存回合數橫幅的列是 0x58、0x5D、0x64、0xA5 | ghidra 0x1051F-0x10533, 0x105D2-0x105E6 fd2_load_save_and_init_engine；ghidra 0x1A69E-0x1A6B2, 0x1A751-0x1A765 fd2_run_full_turn_cycle | 修改 | 新增；原來把規格的列 0x54 當成遊戲的位置 |
| 遊戲存對話框一層的列是 2 或 0x70 | ghidra 0x16190, 0x1627A, 0x163BB, 0x16437 fd2_display_dialog_scene；ghidra 0x166A1-0x166C3, 0x166E9-0x166FF fd2_play_dialog_open_animation | 修改 | 新增；規格的列是 48，遊戲沒有 |
| 位移只影響讀寫的位址 | ghidra 0x4E992-0x4E993 fd2_save_screen_block_to_buffer | 保留 |  |

## L15-15 1:83c4ffbebcc4

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲保存的其他區塊以精靈的寬高為準；標記 24 × 24 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F2B-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；data FDOTHER.DAT[5]；run 查保存函式的 7 個呼叫位址：5 個在對話框開啟動畫，其餘是這兩個函式，自寫腳本讀第 0 張是 24 × 24 | 修改 | 新增；寫出遊戲實際保存的尺寸，取代原本不成立的說法 |
| 在工作區以列距 0x1C8 存下的階段橫幅、回合數橫幅與戰鬥面板的尺寸 | ghidra 0x1F439-0x1F48F fd2_render_phase_banner_frame；ghidra 0x1A525-0x1A53B, 0x1A5CF-0x1A5E8, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1E64D-0x1E672, 0x1E6CA-0x1E6F0 fd2_render_combat_combatant_panels；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：第 5 項第 0x50、0x51、0x52、0x5B 張是 75 × 14、63 × 14、72 × 14、87 × 20，第 6 項第 0x30 張是 82 × 16 | 修改 | 新增；舉出列距 0x1C8 的表面上實際保存的尺寸 |
| 只有一條路徑，寬高只改變列數與重複次數，三種尺寸走完全部的路徑 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 3 個驅動呼叫：兩個函式的每條指令與跳躍方向都走到 | 修改 | 原來要說明驅動的尺寸與遊戲不同為什麼仍有效；尺寸換成遊戲的之後不需要 |
| 不讀遊戲狀態，只用一張快照 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop | 保留 | |

## L17-17 1:dfd3856dd38f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲保存的區塊沒有寬或高為 0 的 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：兩張精靈表每一張的寬高都大於 0；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation | 修改 | 原寫「不在真實資料中」；改成說明是哪些資料 |
| 寬為 0 時每列不複製，高為 0 時跑 65536 列 | ghidra 0x4E9A0-0x4E9B8 fd2_save_block_loop | 修改 | 原寫「不複製、65536 列」，看不出哪一個對應寬、哪一個對應高 |

## L19-24 5:5add8c3f3e60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式的指紋取寬、高；其餘參數只決定讀寫的位址，位移另外存進檔頭 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer | 修改 | 原寫位移也只決定讀寫的位址；0x4E992 把它存進檔頭，不影響路徑 |
| 迴圈的指紋取兩個全域，都是呼叫者剛寫入的；暫存器只決定讀寫的位址 | ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E9A2-0x4E9B4 fd2_save_block_loop | 保留 | |

## L26-33 8:b568fb881931

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、三種尺寸、兩行 track；參數順序與正文相同 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；repo tools/timing/spec.md；src src/include/gfx.h:41-53；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 3 個驅動呼叫：全部返回，沒有讀寫到緩衝區之外 | 修改 | 兩種尺寸與位移換成遊戲的 |
