# tests/func_io/screen_block_restore.md

判斷者：agent
commit：58bc314d8

## L3-3 1:f4cad64bf6bb

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 還原函式與複製迴圈的檔案、位址；寬高存進兩個全域，再逐列寫回目的基底加位移、每列相隔列距 | ghidra 0x4E92C-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E954-0x4E96E fd2_restore_block_loop；src src/gfx/blitspr.c:2683-2693 fd2_restore_screen_block_from_buffer；src src/gfx/blitspr.c:1412-1432 fd2_restore_block_loop | 修改 | 補上兩個函式的原版位址 |
| 保存的區塊是 saved_screen_block_header 加寬 × 高 byte 像素 | ghidra 0x4E979-0x4E998 fd2_save_screen_block_to_buffer；src src/include/gfx.h:604-608 | 保留 | |
| 畫面取自 CH02 待命快照的工作區 | repo tests/func_io/screen_block_restore.md；ghidra 0x53A49 data_fd2_graphics_work_area_ptr | 修改 | 原寫尺寸與計數規格相同；這份規格自己寫出尺寸的來源 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層 | ghidra 0x16705-0x16712, 0x1674B-0x16758, 0x16791-0x1679E, 0x167D7-0x167E4, 0x1681D-0x1682A fd2_play_dialog_open_animation | 保留 | |
| 87 × 20 是回合數橫幅，75 × 14 是我方階段橫幅的左半，都存自工作區再還原 | ghidra 0x1F439-0x1F4F9 fd2_render_phase_banner_frame；ghidra 0x1A6AD-0x1A749 fd2_run_full_turn_cycle；ghidra 0x1052E-0x105CA fd2_load_save_and_init_engine；src src/include/gfx.h:401-405；data FDOTHER.DAT[5]；run 自寫腳本讀第 0x50、0x5B 張的寬高：75 × 14、87 × 20 | 修改 | 原用判斷者自選的 24 × 20 與 24 × 16；改用遊戲實際存下再還原的尺寸 |
| 只有一條路徑，寬高只決定每列的 byte 數與列數 | ghidra 0x4E954-0x4E96E fd2_restore_block_loop | 保留 | |

## L5-6 2:b474c733eeff

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 1 是存下區塊的表面，起點與長度；只有保存函式讀它 | ghidra 0x4E98C-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；run 自寫腳本計算區塊的結尾：0xBF63 ≤ 0xC000、0xA9D8 ≤ 0xC000、0xA77B ≤ 0xA800 | 保留 | |
| 緩衝區 0 由保存函式寫入，還原函式讀它 | ghidra 0x4E973, 0x4E97F-0x4E992 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E946 fd2_restore_screen_block_from_buffer；repo tools/func_io/spec.md | 保留 | |

## L7-7 1:81a327befdee

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目的從快照複製工作區的另一處，區塊外的 byte 保持原有內容 | ghidra 0x4E964-0x4E96A fd2_restore_block_loop；repo tools/func_io/compare.md | 保留 | |
| dialog_band 的區塊有許多值為 0 的像素，目的是真實的戰場畫面 | run 自寫腳本讀原版 CH02 待命快照：26660 個像素中 19296 個是 0，目的區塊外 16348 bytes 中 11631 個不是 0 | 修改 | 原文籠統寫目的若清零就分不出寫錯位置的 0；這只適用於這個案例 |
| 其他案例的目的落在戰場視窗中的另一處，第四個案例有一部分像素落在視窗右邊的留白；區塊沒有值為 0 的像素 | src src/include/gfx.h:47-53；run 自寫腳本讀原版 CH02 待命快照：87 × 20 與 75 × 14 的區塊沒有值為 0 的像素，目的原有的內容與區塊有 1304 與 608 個像素不同，第四個案例以列距 0x140 還原，1740 個像素有 1191 個在 312 欄寬的視窗內 | 修改 | 原寫目的在視窗上方，幾乎都是 0；改用橫幅的位移之後，目的落在視窗中 |

## L8-9 2:bf86b694017e

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個案例的列距與存下時相同；兩種橫幅的位移是遊戲畫它們的位置，0x136 × 0x56 是第 48 列的第 5 個 byte | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1F43D-0x1F461 fd2_render_phase_banner_frame；ghidra 0x166E9-0x16712 fd2_play_dialog_open_animation；src src/anim/anicombt.c:1142-1146；run 計算：0x9D34 = 88 × 0x1C8 + 0x74、0x9265 = 0x52 × 0x1C8 + 0x55、0x3C05 = 48 × 0x140 + 5 | 修改 | 前兩個案例原是視窗中一格的左上角；改用遊戲畫橫幅的位置 |
| 第四個案例以加 0x10000 的基底使 32 位元加法進位，目的是緩衝區 2 + 0x9D34；列距只在 0x4E968 加到 EDI | ghidra 0x4E947 fd2_restore_screen_block_from_buffer；ghidra 0x4E968 fd2_restore_block_loop；run 計算：0x10000 + 0xFFFF9D34 的低 32 位元是 0x9D34，寫入的結尾是 0xB54B ≤ 0xC000 | 修改 | 區塊改成 87 × 20，位移跟著改 |

## L11-11 1:542f0cd822f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製迴圈以 ESI、EDI、EBP 收參數，C 版介面不同，由還原函式的案例涵蓋；讀的寬高是剛寫入的全域 | ghidra 0x4E930-0x4E94C fd2_restore_screen_block_from_buffer；ghidra 0x4E956-0x4E968 fd2_restore_block_loop；src src/gfx/blitspr.c:1412-1432 fd2_restore_block_loop | 保留 | |

## L13-16 3:11edee9e14fb

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式寫入的兩個全域依名稱比對案例結束時的值 | ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer；repo tools/func_io/FuncIo.java:267-340；repo tools/func_io/compare.md | 修改 | 原文的「兩個函式」指代不明，改成寫出名稱 |
| 兩個呼叫之間以 `set` 改成別的值，還原函式漏寫時複製的範圍與結束時的值不同；`dialog_band` 沒有改 | ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer；ghidra 0x4E956-0x4E95D fd2_restore_block_loop；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：還原之後兩個全域回到區塊的寬、高，緩衝區 2 只有區塊的範圍改變 | 修改 | 原寫案例看不出還原函式漏寫全域；加上 `set` 之後看得出來 |
| 寬 6、列數 0 是畫完回合數之後的值，1 以外的數字都寬 6 | ghidra 0x1A6CB-0x1A6FA fd2_run_full_turn_cycle；ghidra 0x4E648, 0x4E6ED fd2_rle_blit_sprite；src src/gfx/rndstat.c:576-580 fd2_render_decimal_number_to_buffer；data FDOTHER.DAT[5]；run 自寫的 Unicorn 腳本在原版快照上畫第 0x2A～0x33 張：結束時寬是 6（數字 1 是 5）、列數 0 | 修改 | 新增 |
| 寬 63、列數 14 是接著存下右半之後的值，遊戲先還原左半 | ghidra 0x1F461-0x1F48F, 0x1F4DF-0x1F4F9 fd2_render_phase_banner_frame；ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；data FDOTHER.DAT[5]；run 自寫腳本讀第 0x51 張的寬高：63 × 14 | 修改 | 新增；畫橫幅的函式不寫這兩個全域，所以留下的是右半的寬高 |

## L18-20 2:4efb11cc2c07

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體，沒有回傳值，returns void | ghidra 0x4E92F, 0x4E951-0x4E953 fd2_restore_screen_block_from_buffer；ghidra 0x4E972, 0x4E99D-0x4E99F fd2_save_screen_block_to_buffer；src src/include/gfx.h:713-714,738-740 | 修改 | 原寫 C 版留在 EAX 的值不同；改成原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |
| 寬或高為 0 的區塊沒有放進案例，遊戲沒有這種尺寸 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：各呼叫點選的精靈寬高都大於 0；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation | 修改 | 新增；說明沒走到的情形 |

## L22-56 35:926fc020ea62

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、回傳值不比、四個案例；參數順序是區塊、寬、高、基底、位移、列距與區塊、基底、列距；三個案例在兩個呼叫之間有 `set` | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；ghidra 0x4E930-0x4E949 fd2_restore_screen_block_from_buffer；repo tools/func_io/spec.md；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：四個案例都執行完，沒有讀到沒提供的 byte | 修改 | 改用遊戲的尺寸，並加上 `set` |
