# 畫面區塊還原的設定與複製迴圈

`fd2_restore_screen_block_from_buffer`（`src/gfx/blitspr.c`，0x4E92C）把保存的區塊（`saved_screen_block_header` 加寬 × 高 byte 像素）的寬、高存進 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`，再呼叫複製迴圈 `fd2_restore_block_loop`（0x4E954），把像素逐列寫回「目的基底 + 檔頭的位移」起、每列相隔列距的位置。畫面取自 CH02 待命快照中的工作區（`data_fd2_graphics_work_area_ptr`），區塊先以遊戲產生它的 `fd2_save_screen_block_to_buffer` 存下。三種尺寸都是遊戲會存下再還原的區塊：87 × 20 是回合數橫幅，75 × 14 是我方階段橫幅的左半，都在工作區；0x136 × 0x56 是對話框開啟動畫存下的一層。函式只有一條路徑，寬、高只決定每列複製的 byte 數與列數。

- 緩衝區 1 是存下區塊的表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。只有 `fd2_save_screen_block_to_buffer` 讀它。
- 緩衝區 0 是保存的區塊，由 `fd2_save_screen_block_to_buffer` 寫入（`empty`），還原函式讀它。
- 緩衝區 2 是還原的目的，從快照複製工作區的另一處：區塊外的 byte 必須保持原有的內容，寫入的範圍不對就會與原版不同。`dialog_band` 的區塊有許多值為 0 的像素，寫在清零的底上看不出位置，所以目的從戰場視窗左上角起，是真實的戰場畫面。其他案例的目的從工作區開頭起，同樣的位移落在戰場視窗中的另一處（第四個案例的列距不同，有一部分像素落在視窗右邊的留白）；它們的區塊沒有值為 0 的像素。
- 前三個案例以存下時的同一個列距還原，三種尺寸各一個。兩種橫幅的列距是 0x1C8，位移是遊戲畫它們的位置：回合數橫幅滑出的第一步在視窗的第 88 列、第 0x74 個 byte，階段橫幅停住時在第 0x52 列、第 0x55 個 byte。0x136 × 0x56 的列距是 0x140，位移是第 48 列的第 5 個 byte（都從 0 起算）。
- 第四個案例也是 87 × 20，位移是 0xFFFF9D34：存下與還原時都以「緩衝區 + 0x10000」為基底，0x4E947 的 `ADD EDI,EAX` 是 32 位元加法，進位捨去後目的是緩衝區 2 + 0x9D34；同時以與存下時不同的列距 0x140 還原，列距只在 0x4E968 加到 EDI。

`fd2_restore_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由還原函式的每個案例涵蓋：它寫的每個像素落在緩衝區 2，它讀的寬、高是還原函式剛寫入的全域。

`fd2_save_screen_block_to_buffer` 與還原函式都寫入這兩個全域，而且在同一案例中寫的值相同，所以 `dialog_band` 以外的案例在兩個呼叫之間以 `set` 把它們改成別的值；還原函式漏寫其中之一（0x4E935 的寬、0x4E93D 的列數）時，複製的範圍與案例結束時的值就不同；87 × 20 的案例兩個都驗得到，75 × 14 的案例只驗得到寬。改成的值是遊戲在那個時候留下的：

- 87 × 20 的案例是寬 6、列數 0：遊戲在存下回合數橫幅之後以 `fd2_rle_blit_sprite` 畫回合數，最後一個數字寬 6（1 以外的數字都是），畫完時列數已減到 0。
- 75 × 14 的案例是寬 63、列數 14：遊戲存下左半之後接著存下 63 × 14 的右半，再先還原左半。

兩個函式都以 PUSHAD／POPAD 包住本體、沒有回傳值；原版會還原 EAX，C 版的原型允許改變它，不保證相同，所以 `returns void`。

寬或高為 0 的區塊沒有放進案例：遊戲存下的區塊沒有這種尺寸。

```funcio
snapshot idle 2
returns fd2_save_screen_block_to_buffer void
returns fd2_restore_screen_block_from_buffer void
case turn_banner_87x20
buf 0 empty
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0xC000 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 87 20 buf1 0x9D34 0x1C8
set data_fd2_graphics_blit_width 0x06 0
set data_fd2_graphics_blit_row_count 0x00 0
call fd2_restore_screen_block_from_buffer buf0 buf2 0x1C8
case phase_banner_75x14
buf 0 empty
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0xC000 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 75 14 buf1 0x9265 0x1C8
set data_fd2_graphics_blit_width 0x3f 0
set data_fd2_graphics_blit_row_count 0x0e 0
call fd2_restore_screen_block_from_buffer buf0 buf2 0x1C8
case dialog_band
buf 0 empty
buf 1 snap 0xA800 *data_fd2_graphics_work_area_ptr
buf 2 snap 0xA800 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 buf1 0x3C05 0x140
call fd2_restore_screen_block_from_buffer buf0 buf2 0x140
case offset_wrap_other_stride
buf 0 empty
buf 1 snap 0xC000 *data_fd2_graphics_work_area_ptr+0x8088
buf 2 snap 0xC000 *data_fd2_graphics_work_area_ptr
call fd2_save_screen_block_to_buffer buf0 87 20 buf1+0x10000 0xFFFF9D34 0x1C8
set data_fd2_graphics_blit_width 0x06 0
set data_fd2_graphics_blit_row_count 0x00 0
call fd2_restore_screen_block_from_buffer buf0 buf2+0x10000 0x140
```
