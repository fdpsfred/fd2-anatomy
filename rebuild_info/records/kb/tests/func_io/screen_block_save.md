# tests/func_io/screen_block_save.md

判斷者：agent
commit：a93069d22

## L3-3 1:e0282c023757

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式與複製迴圈的檔案、位址；寬高低 16 位元寫進檔頭與兩個全域，位移寫進檔頭，像素連續寫在檔頭之後 | ghidra 0x4E96F-0x4E99F fd2_save_screen_block_to_buffer；ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop；src src/gfx/blitspr.c:2776-2790 fd2_save_screen_block_to_buffer；src src/gfx/blitspr.c:1507-1527 fd2_save_block_loop；src src/include/gfx.h:604-608 | 修改 | 補上兩個函式的原版位址，其餘不變 |

## L5-5 1:1ba01c7bbe29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫面取自 CH02 待命快照的工作區；前三個案例的來源、尺寸、位移、列距與計數規格相同 | repo tests/timing/screen_block_save.md；run 逐一對照兩份規格區塊的呼叫，前三個相同 | 修改 | 原寫輸入相同；第四個案例是這份規格才有的。檔名改成連結 |
| 0x136 × 0x56 是對話框開啟動畫存下的一層 | ghidra 0x166E9-0x16712, 0x16740-0x16758, 0x16786-0x1679E, 0x167CC-0x167E4, 0x16812-0x1682A fd2_play_dialog_open_animation | 保留 | |
| 24 × 20 與 24 × 16 不是遊戲存下的尺寸；存下的區塊以精靈的寬高為準，對話框標記是 24 × 24 | ghidra 0x15EB3-0x15EED fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F23-0x15F65 fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x16649-0x16662 fd2_play_dialog_open_animation；ghidra 0x16C0C-0x16C25 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x104BE-0x104D6, 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A63D-0x1A655, 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1F274-0x1F2AE fd2_animate_phase_banner_slide_in；ghidra 0x1F356-0x1F390 fd2_animate_phase_banner_slide_out；ghidra 0x1F437-0x1F48F fd2_render_phase_banner_frame；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 逐一看過兩個存下區塊的函式的 17 個呼叫點，自寫腳本讀精靈的寬高：用第 5 項的只選第 0、0x50-0x5B 張，24 × 20 只有第 0x37-0x3F 張，用第 6 項的，整張表沒有 24 × 20 或 24 × 16 | 修改 | 原寫三種都是遊戲的尺寸，24 × 20 與 24 × 16 是對話框精靈表的圖蓋住的；遊戲不會存下這兩種尺寸 |
| 在工作區中存下的有回合數橫幅 87 × 20、戰鬥面板 82 × 16 | ghidra 0x1052E-0x1054C fd2_load_save_and_init_engine；ghidra 0x1A6AD-0x1A6CB fd2_run_full_turn_cycle；ghidra 0x1E64D-0x1E672, 0x1E6CA-0x1E6F0 fd2_render_combat_combatant_panels；data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本：第 5 項第 0x5B 張是 87 × 20，第 6 項第 0x30 張是 82 × 16，原版快照中 0x53A81、0x53AD1 指向的內容就是這兩項 | 修改 | 新增；舉出遊戲在列距 0x1C8 的表面上實際存下的尺寸 |
| 只有一條路徑，寬高只決定每列的 byte 數與列數 | ghidra 0x4E9A0-0x4E9BA fd2_save_block_loop | 修改 | 新增；說明不是遊戲尺寸的案例仍然有效的理由 |

## L7-8 2:caba016c5a24

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 1 是來源表面，起點與長度；函式只讀它 | ghidra 0x4E98C-0x4E998 fd2_save_screen_block_to_buffer；ghidra 0x4E9B1 fd2_save_block_loop；run 自寫腳本計算最後讀到的位置：0x7788 ≤ 0x7800、0x45C0 ≤ 0x4600、0xA77B ≤ 0xA800 | 保留 | |
| 緩衝區 0 只寫，8 byte 檔頭加寬 × 高 byte | ghidra 0x4E973, 0x4E97F-0x4E992 fd2_save_screen_block_to_buffer；ghidra 0x4E9B1 fd2_save_block_loop；src src/include/gfx.h:604-613 | 保留 | |
| 前兩種尺寸看得出少寫、多寫與寫錯位置；dialog_band 看不出少寫或多寫結尾的 0 | repo tools/func_io/compare.md；repo tools/func_io/func_io.py；run 自寫腳本讀原版 CH02 待命快照：24 × 20 與 24 × 16 的區塊沒有值為 0 的像素，每列右邊的一個像素與區塊之後的 8 bytes 也都不是 0，dialog_band 的 26660 個像素中 19296 個是 0，最後 8 個像素與之後的 8 bytes 都是 0 | 修改 | 原寫任何少寫或多寫都會讓緩衝區不同；寫在清零的底上，dialog_band 結尾的 0 有沒有寫看不出來 |

## L9-10 2:6ae51efd93a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個案例三種尺寸各一個，列距與位移的意義 | run 計算：0x5598 = 48 × 0x1C8 + 24、0x2AF0 = 24 × 0x1C8 + 48、0x3C05 = 48 × 0x140 + 5；src src/include/gfx.h:41-53；ghidra 0x166E9-0x16712 fd2_play_dialog_open_animation | 修改 | 原寫「一格或一列加 5」，看不出哪個案例是哪一種；改成逐一寫明 |
| 第四個案例：只取寬高的低 16 位元；位移加法進位捨去，檔頭存位移原值 | ghidra 0x4E979-0x4E993 fd2_save_screen_block_to_buffer；run 計算：0x10000 + 0xFFFF5598 的低 32 位元是 0x5598 | 修改 | 原寫整個檔頭與 24 × 20 相同，但位移欄不同；改成「檔頭的寬高」 |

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

## L18-37 20:c016edff7f92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（第 18-37 行）：快照、回傳值不比、四個案例；參數順序是緩衝區、寬、高、基底、位移、列距 | ghidra 0x4E973-0x4E995 fd2_save_screen_block_to_buffer；repo tools/func_io/spec.md；run 逐行對照正文與工具語法，相符 | 保留 | |
