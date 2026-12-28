# tests/func_io/screen_block_restore.md

判斷者：agent
commit：58bc314d8

## L3-3 1:d628301bdbb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 還原函式與複製迴圈的檔案、位址；寬高存進兩個全域，再逐列寫回目的基底加位移、每列相隔列距 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop；src src/gfx/blitspr.c:2683-2693 fd2_restore_screen_block_from_buffer；src src/gfx/blitspr.c:1412-1432 fd2_restore_block_loop | 修改 | 補上兩個函式的原版位址 |
| 保存的區塊是 saved_screen_block_header 加寬 × 高 byte 像素 | ghidra 0x4E979-0x4E998 fd2_save_screen_block_to_buffer；src src/include/gfx.h:604-608 | 保留 | |
| 畫面取自 CH02 待命快照的工作區；尺寸與計數規格相同 | repo tests/timing/screen_block_restore.md；run 對照兩份規格區塊：三種寬高、位移與列距相同 | 修改 | 原寫輸入相同；目的不同（計數規格還原到存下的同一個表面），只有尺寸相同。檔名改成連結 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層 | ghidra 0x16705-0x16712, 0x1674B-0x16758, 0x16791-0x1679E, 0x167D7-0x167E4, 0x1681D-0x1682A fd2_play_dialog_open_animation | 保留 | |
| 24 × 20 與 24 × 16 不是遊戲存下的尺寸；存下的區塊以精靈的寬高為準 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F2B-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x1EB64-0x1EBB4 fd2_animate_combat_panels_open；ghidra 0x1EA61-0x1EA81 fd2_animate_attack_hit_sequence；ghidra 0x619A9 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本列出各呼叫點選的精靈（第 5 項第 0、0x50-0x5B 張，第 6 項第 0-0x30 張）的寬高：都不是 24 × 20 或 24 × 16，第 6 項整張表也沒有 | 修改 | 原寫三種都是遊戲的尺寸，24 × 20 與 24 × 16 是對話框精靈表的圖蓋住的；對話框標記是 24 × 24，24 × 20 的圖（第 0x37-0x3F 張）不經這兩個存下區塊的函式畫 |
| 還原到工作區的是階段與回合數的橫幅，75 × 14、63 × 14、72 × 14、87 × 20 | ghidra 0x1F439-0x1F4F9 fd2_render_phase_banner_frame；ghidra 0x1A525-0x1A5E8, 0x1A6AD-0x1A749 fd2_run_full_turn_cycle；ghidra 0x1054C, 0x105CA fd2_load_save_and_init_engine；data FDOTHER.DAT[5]；run 自寫腳本讀第 0x50、0x51、0x52、0x5B 張的寬高 | 修改 | 新增；說明遊戲在列距 0x1C8 的表面上實際還原的尺寸 |
| 只有一條路徑，寬高只決定每列的 byte 數與列數 | ghidra 0x4E954-0x4E96E fd2_restore_block_loop | 修改 | 新增；說明不是遊戲尺寸的案例仍然有效的理由 |

## L5-6 2:b474c733eeff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 1 是存下區塊的表面，起點與長度；只有保存函式讀它 | ghidra 0x4E98C-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；run 自寫腳本計算最後讀到的位置：0x7788 ≤ 0x7800、0x45C0 ≤ 0x4600、0xA77B ≤ 0xA800 | 保留 | |
| 緩衝區 0 由保存函式寫入，還原函式讀它 | ghidra 0x4E973, 0x4E97F-0x4E992 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E946 fd2_restore_screen_block_from_buffer；repo tools/func_io/spec.md | 保留 | |

## L7-7 1:640c7806421c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目的從快照複製工作區的另一處，區塊外的 byte 保持原有內容 | ghidra 0x4E964-0x4E96A fd2_restore_block_loop；repo tools/func_io/compare.md | 保留 | |
| dialog_band 的區塊有許多值為 0 的像素，目的是真實的戰場畫面 | run 自寫腳本讀原版 CH02 待命快照：26660 個像素中 19296 個是 0，目的區塊外 16348 bytes 中 11631 個不是 0 | 修改 | 原文籠統寫目的若清零就分不出寫錯位置的 0；這只適用於這個案例 |
| 其他案例的目的在視窗上方，幾乎都是 0；區塊沒有值為 0 的像素，寫錯位置看得出來 | run 自寫腳本讀原版 CH02 待命快照：0x7800 bytes 中 520 個、0x4600 bytes 中 13 個不是 0，24 × 20 與 24 × 16 的區塊沒有值為 0 的像素；src src/include/gfx.h:47-53 | 修改 | 原寫目的都是另一塊真實畫面；戰場視窗從 +0x8088 才開始，工作區開頭這一段幾乎都是 0 |

## L8-9 2:31252bb25fca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個案例的列距與存下時相同；位移是一格或某一列的第 5 個 byte | run 計算：0x5598 = 48 × 0x1C8 + 24、0x2AF0 = 24 × 0x1C8 + 48、0x3C05 = 48 × 0x140 + 5；ghidra 0x166E9-0x16712 fd2_play_dialog_open_animation | 保留 | |
| 第四個案例以加 0x10000 的基底使 32 位元加法進位，目的是緩衝區 2 + 0x5598；列距只在 0x4E968 加到 EDI | ghidra 0x4E947 fd2_restore_screen_block_from_buffer；ghidra 0x4E968 fd2_restore_block_loop；run 計算：0x10000 + 0xFFFF5598 的低 32 位元是 0x5598，最後寫到 0x6D70 ≤ 0x7800 | 保留 | |

## L11-11 1:542f0cd822f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製迴圈以 ESI、EDI、EBP 收參數，C 版介面不同，由還原函式的案例涵蓋；讀的寬高是剛寫入的全域 | ghidra 0x4E930-0x4E94C fd2_restore_screen_block_from_buffer；ghidra 0x4E956-0x4E968 fd2_restore_block_loop；src src/gfx/blitspr.c:1412-1432 fd2_restore_block_loop | 保留 | |

## L13-13 1:fca80ea60ce5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式寫入的兩個全域依名稱比對案例結束時的值 | ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer；repo tools/func_io/FuncIo.java:267-340；repo tools/func_io/compare.md | 修改 | 原文的「兩個函式」指代不明，改成寫出名稱 |
| 案例看不出還原函式漏寫全域，依據是兩邊的程式 | ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer；src src/gfx/blitspr.c:2689-2690 fd2_restore_screen_block_from_buffer；repo tools/func_io/FuncIo.java:267-340 | 修改 | 新增；保存函式先寫入相同的值，寫入紀錄每個案例只輸出一次 |

## L15-17 2:4efb11cc2c07

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體，沒有回傳值，returns void | ghidra 0x4E92F, 0x4E951-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E972, 0x4E99D-0x4E99F fd2_save_screen_block_to_buffer；src src/include/gfx.h:713-714,738-740 | 修改 | 原寫 C 版留在 EAX 的值不同；改成原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |
| 寬或高為 0 的區塊沒有放進案例，遊戲沒有這種尺寸 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：各呼叫點選的精靈寬高都大於 0；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation | 修改 | 新增；說明沒走到的情形 |

## L19-47 29:58a3ef700785

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（第 19-47 行）：快照、回傳值不比、四個案例；參數順序是區塊、寬、高、基底、位移、列距與區塊、基底、列距 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E949 fd2_restore_screen_block_from_buffer；repo tools/func_io/spec.md；run 逐行對照正文與工具語法，相符 | 保留 | |
