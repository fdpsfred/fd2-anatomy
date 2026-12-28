# tests/func_io/screen_block_save.md

判斷者：agent
commit：a93069d22

## L3-3 1:e0282c023757

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式與複製迴圈的檔案、位址；寬高低 16 位元寫進檔頭與兩個全域，位移寫進檔頭，像素連續寫在檔頭之後 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；src src/gfx/blitspr.c:2776-2790 fd2_save_screen_block_to_buffer；src src/gfx/blitspr.c:1507-1527 fd2_save_block_loop；src src/include/gfx.h:604-608 | 修改 | 補上兩個函式的原版位址，其餘不變 |

## L5-5 1:bd279e77c1d4

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫面取自 CH02 待命快照的工作區 | repo tests/func_io/screen_block_save.md；ghidra 0x53A49 data_fd2_graphics_work_area_ptr | 修改 | 原寫輸入與計數規格相同；這份規格自己寫出尺寸的來源 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation | 保留 | |
| 87 × 20 是回合數橫幅，75 × 14 是我方階段橫幅的左半，都在工作區存下 | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1F439-0x1F461 fd2_render_phase_banner_frame；src src/include/gfx.h:401-405；data FDOTHER.DAT[5]；run 自寫腳本讀第 0x50、0x5B 張的寬高：75 × 14、87 × 20 | 修改 | 原用判斷者自選的 24 × 20 與 24 × 16；改用遊戲實際存下的尺寸 |
| 只有一條路徑，寬高只決定每列的 byte 數與列數 | ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop | 保留 | |

## L7-8 2:6473088e82d1

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 1 是來源表面，起點與長度；函式只讀它 | ghidra 0x4E98C-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x4E9B1 fd2_save_block_loop；run 自寫腳本計算區塊的結尾：0xBF63 ≤ 0xC000、0xA9D8 ≤ 0xC000、0xA77B ≤ 0xA800 | 保留 | |
| 緩衝區 0 只寫，8 byte 檔頭加寬 × 高 byte | ghidra 0x4E973, 0x4E97F-0x4E992 fd2_save_screen_block_to_buffer；ghidra 0x4E9B1 fd2_save_block_loop；src src/include/gfx.h:604-613 | 保留 | |
| 前兩種尺寸看得出少寫、多寫與寫錯位置；dialog_band 看不出少寫或多寫結尾的 0 | repo tools/func_io/compare.md；repo tools/func_io/func_io.py；run 自寫腳本讀原版 CH02 待命快照：87 × 20 與 75 × 14 的區塊沒有值為 0 的像素，每列左右兩邊的一個像素、下一列與區塊之後的 8 bytes 也都不是 0，dialog_band 的 26660 個像素中 19296 個是 0，最後 8 個像素與之後的 8 bytes 都是 0 | 修改 | 原寫任何少寫或多寫都會讓緩衝區不同；寫在清零的底上，dialog_band 結尾的 0 有沒有寫看不出來 |

## L9-10 2:3cc8fd3361f3

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個案例三種尺寸各一個，列距與位移的意義；兩種橫幅的位移是遊戲畫它們的位置 | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1F43D-0x1F461 fd2_render_phase_banner_frame；ghidra 0x166E9-0x16712 fd2_play_dialog_open_animation；src src/anim/anicombt.c:1142-1146；src src/include/gfx.h:41-53；run 計算：0x9D34 = 88 × 0x1C8 + 0x74、0x9265 = 0x52 × 0x1C8 + 0x55、0x3C05 = 48 × 0x140 + 5 | 修改 | 前兩個案例原是視窗中一格的左上角；改用遊戲畫橫幅的位置 |
| 第四個案例：只取寬高的低 16 位元；位移加法進位捨去，檔頭存位移原值 | ghidra 0x4E979-0x4E993 fd2_save_screen_block_to_buffer；run 計算：0x10000 + 0xFFFF9D34 的低 32 位元是 0x9D34；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：兩個全域是 87 與 20 | 修改 | 原寫整個檔頭與第一個案例相同，但位移欄不同；改成「檔頭的寬高」。區塊改成 87 × 20 |

## L12-12 1:776fa7899d9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製迴圈以 ESI、EDI、EBP 收參數，C 版介面不同，由設定函式的案例涵蓋；讀的寬高是剛寫入的全域 | ghidra 0x4E973-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x4E9A2-0x4E9B4 fd2_save_block_loop；src src/gfx/blitspr.c:1507-1527 fd2_save_block_loop | 保留 | |

## L14-16 2:ba378d3760f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個全域由設定函式寫入、依名稱比對，複製迴圈只讀 | ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E9A2, 0x4E9A9 fd2_save_block_loop；repo tools/func_io/compare.md | 修改 | 原寫兩個函式都寫入全域；複製迴圈只讀它們 |
| PUSHAD／POPAD 包住本體，沒有回傳值，returns void | ghidra 0x4E972, 0x4E99D-0x4E99F fd2_save_screen_block_to_buffer；src src/include/gfx.h:738-740 | 修改 | 原寫 C 版留在 EAX 的值不同；改成原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |
| 寬或高為 0 的區塊沒有放進案例，遊戲沒有這種尺寸 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；ghidra 0x16705-0x16707 fd2_play_dialog_open_animation；ghidra 0x1EA63-0x1EA81 fd2_animate_attack_hit_sequence；run 自寫腳本：各呼叫點選的精靈寬高都大於 0 | 修改 | 新增；說明沒走到的情形 |

## L18-37 20:280ced10a0a6

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、回傳值不比、四個案例；參數順序是緩衝區、寬、高、基底、位移、列距 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；repo tools/func_io/spec.md；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：四個案例都執行完，沒有讀到沒提供的 byte | 修改 | 改用遊戲的尺寸 |
