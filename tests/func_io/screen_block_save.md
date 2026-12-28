# 畫面區塊保存的設定與複製迴圈

`fd2_save_screen_block_to_buffer`（`src/gfx/blitspr.c`，0x4E96F）把寬、高的低 16 位元寫進緩衝區開頭的 `saved_screen_block_header` 與 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`，位移寫進檔頭，再呼叫複製迴圈 `fd2_save_block_loop`（0x4E9A0），從「表面基底 + 位移」起、每列相隔列距，把寬 × 高 byte 像素連續寫在檔頭之後。

畫面取自 CH02 待命快照中的工作區（`data_fd2_graphics_work_area_ptr`）。前三個案例的來源、尺寸、位移與列距和 [`tests/timing/screen_block_save.md`](../timing/screen_block_save.md) 相同：0x136 × 0x56 是對話框開啟動畫存下的一層；24 × 20 與 24 × 16 是判斷者選的小尺寸，遊戲存下的區塊沒有這兩種（精靈蓋住的區塊以那張精靈的寬高為準，例如對話框標記是 24 × 24，在工作區中存下的有回合數橫幅 87 × 20、戰鬥面板 82 × 16）。函式只有一條路徑，寬、高只決定每列複製的 byte 數與列數，所以小尺寸仍然有效。

- 緩衝區 1 是保存的來源表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。函式只讀它。
- 緩衝區 0 是保存的結果，函式只寫不讀（`zero`）：8 byte 檔頭加寬 × 高 byte 像素。24 × 20 與 24 × 16 的區塊和它們右邊、後面緊接的像素都不是 0，所以少寫、多寫或寫錯位置都會讓緩衝區內容不同。`dialog_band` 的區塊有許多值為 0 的像素，結尾也是 0，寫在清零的底上看不出少寫或多寫了結尾的 0；這種錯誤由前兩種尺寸檢查。
- 前三個案例三種尺寸各一個。24 × 20 與 24 × 16 的列距是 0x1C8，位移是視窗中一格的左上角；0x136 × 0x56 的列距是 0x140，把工作區開頭當成 320 寬的表面，位移是第 48 列的第 5 個 byte（從 0 起算）。
- 第四個案例的寬、高高 16 位元不為 0（0x10018、0x20014）：0x4E979、0x4E984 與兩個 `STOSW` 只取低 16 位元，所以檔頭的寬高、兩個全域與複製的範圍都與 24 × 20 相同。位移是 0xFFFF5598、表面基底是「緩衝區 1 + 0x10000」：0x4E993 的 `ADD ESI,EAX` 是 32 位元加法，進位捨去後來源是緩衝區 1 + 0x5598；檔頭的位移欄存的是 0xFFFF5598 原值。

`fd2_save_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由設定函式的每個案例涵蓋：它寫的每個像素落在緩衝區 0，它讀的寬、高是設定函式剛寫入的全域。

設定函式寫入的兩個全域由工具依名稱比對，複製迴圈只讀它們。設定函式以 PUSHAD／POPAD 包住本體、沒有回傳值；原版會還原 EAX，C 版的原型允許改變它，不保證相同，所以 `returns void`。

寬或高為 0 的區塊沒有放進案例：遊戲存下的區塊沒有這種尺寸。

```funcio
snapshot idle 2
returns fd2_save_screen_block_to_buffer void
case view_sprite_24x20
buf 0 zero
buf 1 snap 0x7800 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 24 20 buf1 0x5598 0x1C8
case view_sprite_24x16
buf 0 zero
buf 1 snap 0x4600 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 24 16 buf1 0x2AF0 0x1C8
case dialog_band
buf 0 zero
buf 1 snap 0xA800 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 buf1 0x3C05 0x140
case high_bits_offset_wrap
buf 0 zero
buf 1 snap 0x7800 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 0x10018 0x20014 buf1+0x10000 0xFFFF5598 0x1C8
```
