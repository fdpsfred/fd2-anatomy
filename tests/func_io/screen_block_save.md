# 畫面區塊保存的設定與複製迴圈

`fd2_save_screen_block_to_buffer`（`src/gfx/blitspr.c`，0x4E96F）把寬、高的低 16 位元寫進緩衝區開頭的 `saved_screen_block_header` 與 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`，位移寫進檔頭，再呼叫複製迴圈 `fd2_save_block_loop`（0x4E9A0），從「表面基底 + 位移」起、每列相隔列距，把寬 × 高 byte 像素連續寫在檔頭之後。

畫面取自 CH02 待命快照中的工作區（`data_fd2_graphics_work_area_ptr`）。前三個案例的尺寸都是遊戲會存下的區塊：87 × 20 是回合數橫幅，75 × 14 是我方階段橫幅的左半，都在工作區；0x136 × 0x56 是對話框開啟動畫存下的一層。函式只有一條路徑，寬、高只決定每列複製的 byte 數與列數。

- 緩衝區 1 是保存的來源表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。函式只讀它。
- 緩衝區 0 是保存的結果，函式只寫不讀（`zero`）：8 byte 檔頭加寬 × 高 byte 像素。87 × 20 與 75 × 14 的區塊和它們右邊、後面緊接的像素都不是 0，所以少寫、多寫或寫錯位置都會讓緩衝區內容不同。`dialog_band` 的區塊有許多值為 0 的像素，結尾也是 0，寫在清零的底上看不出少寫或多寫了結尾的 0；這種錯誤由前兩種尺寸檢查。
- 前三個案例三種尺寸各一個。87 × 20 與 75 × 14 的列距是 0x1C8，位移是遊戲畫這兩張橫幅的位置：回合數橫幅滑出的第一步在視窗的第 88 列、第 0x74 個 byte，階段橫幅停住時在第 0x52 列、第 0x55 個 byte；0x136 × 0x56 的列距是 0x140，把工作區開頭當成 320 寬的表面，位移是第 48 列的第 5 個 byte（從 0 起算）。
- 第四個案例的寬、高高 16 位元不為 0（0x10057、0x20014）：0x4E979、0x4E984 與兩個 `STOSW` 只取低 16 位元，所以檔頭的寬高、兩個全域與複製的範圍都與 87 × 20 相同。位移是 0xFFFF9D34、表面基底是「緩衝區 1 + 0x10000」：0x4E993 的 `ADD ESI,EAX` 是 32 位元加法，進位捨去後來源是緩衝區 1 + 0x9D34；檔頭的位移欄存的是 0xFFFF9D34 原值。

`fd2_save_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由設定函式的每個案例涵蓋：它寫的每個像素落在緩衝區 0，它讀的寬、高是設定函式剛寫入的全域。

設定函式寫入的兩個全域由工具依名稱比對，複製迴圈只讀它們。設定函式以 PUSHAD／POPAD 包住本體、沒有回傳值；原版會還原 EAX，C 版的原型允許改變它，不保證相同，所以 `returns void`。

寬或高為 0 的區塊沒有放進案例：遊戲存下的區塊沒有這種尺寸。

```funcio
snapshot idle 2
returns fd2_save_screen_block_to_buffer void
case turn_banner_87x20
buf 0 zero
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 87 20 buf1 0x9D34 0x1C8
case phase_banner_75x14
buf 0 zero
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 75 14 buf1 0x9265 0x1C8
case dialog_band
buf 0 zero
buf 1 snap 0xA800 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 buf1 0x3C05 0x140
case high_bits_offset_wrap
buf 0 zero
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 0x10057 0x20014 buf1+0x10000 0xFFFF9D34 0x1C8
```
