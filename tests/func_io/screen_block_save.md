# 畫面區塊保存的設定與複製迴圈

`fd2_save_screen_block_to_buffer`（`src/gfx/blitspr.c`）把寬、高的低 16 位元寫進緩衝區開頭的 `saved_screen_block_header` 與 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows`，位移寫進檔頭，再呼叫複製迴圈 `fd2_save_block_loop`，從「表面基底 + 位移」起、每列相隔列距，把寬 × 高 byte 像素連續寫在檔頭之後。輸入與 `tests/timing/screen_block_save.md` 相同：取自 CH02 待命快照中的戰場畫面（`data_fd2_graphics_work_area_ptr`），尺寸照遊戲的三種（對話框精靈表的圖蓋住的 24 × 20、24 × 16，對話框開啟動畫的一層 0x136 × 0x56）：

- 緩衝區 1 是保存的來源表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。函式只讀它。
- 緩衝區 0 是保存的結果，只寫（`zero`）：8 byte 檔頭加寬 × 高 byte 像素。寫入的範圍或順序不對、或少寫多寫，比對的緩衝區內容就會不同。
- 前三個案例三種尺寸各一個（列距 0x1C8 與 0x140，位移是視窗中的一格或一列加 5）。
- 第四個案例的寬、高高 16 位元不為 0（0x10018、0x20014）：0x4E979、0x4E984 與兩個 `STOSW` 只取低 16 位元，所以檔頭、兩個全域與複製的範圍都與 24 × 20 相同。位移是 0xFFFF5598、表面基底是「緩衝區 1 + 0x10000」：0x4E993 的 `ADD ESI,EAX` 是 32 位元加法，進位捨去後來源是緩衝區 1 + 0x5598；檔頭的位移欄存的是 0xFFFF5598 原值。

`fd2_save_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由設定函式的每個案例涵蓋：它寫的每個像素落在緩衝區 0，它讀的寬、高是設定函式剛寫入的全域。

兩個函式寫入的兩個全域由工具依名稱比對。設定函式以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`。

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
