# 畫面區塊還原的設定與複製迴圈

`fd2_restore_screen_block_from_buffer`（`src/gfx/blitspr.c`）把保存的區塊（`saved_screen_block_header` 加寬 × 高 byte 像素）的寬、高存進 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows`，再呼叫複製迴圈 `fd2_restore_block_loop`，把像素逐列寫回「目的基底 + 檔頭的位移」起、每列相隔列距的位置。輸入與 `tests/timing/screen_block_restore.md` 相同：取自 CH02 待命快照中的戰場畫面（`data_fd2_graphics_work_area_ptr`），區塊先以遊戲產生它的 `fd2_save_screen_block_to_buffer` 存下，尺寸照遊戲的三種（對話框精靈表的圖蓋住的 24 × 20、24 × 16，對話框開啟動畫的一層 0x136 × 0x56）：

- 緩衝區 1 是存下區塊的表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。只有 `fd2_save_screen_block_to_buffer` 讀它。
- 緩衝區 0 是保存的區塊，由 `fd2_save_screen_block_to_buffer` 寫入（`empty`），還原函式讀它。
- 緩衝區 2 是還原的目的，從快照複製另一塊真實畫面：區塊外的 byte 必須保持原有的內容，寫入的範圍不對就會與原版不同（目的若清零，寫錯位置的 0 分不出來）。
- 前三個案例以存下時的同一個列距還原，三種尺寸各一個（列距 0x1C8 與 0x140，位移是視窗中的一格或一列加 5）。
- 第四個案例的位移是 0xFFFF5598：存下時以「表面 + 0x10000」為基底，0x4E947 的 `ADD EDI,EAX` 是 32 位元加法，進位捨去後目的是緩衝區 2 + 0x5598；同時以與存下時不同的列距 0x140 還原，列距只在 0x4E968 加到 EDI。

`fd2_restore_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由還原函式的每個案例涵蓋：它寫的每個像素落在緩衝區 2，它讀的寬、高是還原函式剛寫入的全域。

兩個函式寫入的兩個全域由工具依名稱比對。還原函式以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`；`fd2_save_screen_block_to_buffer` 同樣以 PUSHAD／POPAD 包住本體、沒有回傳值。

```funcio
snapshot idle 2
returns fd2_save_screen_block_to_buffer void
returns fd2_restore_screen_block_from_buffer void
case view_sprite_24x20
buf 0 empty
buf 1 snap 0x7800 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0x7800 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 24 20 buf1 0x5598 0x1C8
call fd2_restore_screen_block_from_buffer buf0 buf2 0x1C8
case view_sprite_24x16
buf 0 empty
buf 1 snap 0x4600 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0x4600 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 24 16 buf1 0x2AF0 0x1C8
call fd2_restore_screen_block_from_buffer buf0 buf2 0x1C8
case dialog_band
buf 0 empty
buf 1 snap 0xA800 *data_fd2_graphics_work_area_ptr
buf 2 snap 0xA800 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 buf1 0x3C05 0x140
call fd2_restore_screen_block_from_buffer buf0 buf2 0x140
case offset_wrap_other_stride
buf 0 empty
buf 1 snap 0x7800 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0x7800 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 24 20 buf1+0x10000 0xFFFF5598 0x1C8
call fd2_restore_screen_block_from_buffer buf0 buf2+0x10000 0x140
```
