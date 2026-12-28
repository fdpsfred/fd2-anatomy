# 畫面區塊還原的設定與複製迴圈

`fd2_restore_screen_block_from_buffer`（`src/gfx/blitspr.c`，0x4E92C）把保存的區塊（`saved_screen_block_header` 加寬 × 高 byte 像素）的寬、高存進 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`，再呼叫複製迴圈 `fd2_restore_block_loop`（0x4E954），把像素逐列寫回「目的基底 + 檔頭的位移」起、每列相隔列距的位置。畫面取自 CH02 待命快照中的工作區（`data_fd2_graphics_work_area_ptr`），區塊先以遊戲產生它的 `fd2_save_screen_block_to_buffer` 存下。尺寸與 [`tests/timing/screen_block_restore.md`](../timing/screen_block_restore.md) 相同：0x136 × 0x56 是對話框開啟動畫存下的一層；24 × 20 與 24 × 16 是判斷者選的小尺寸，遊戲存下的區塊沒有這兩種（精靈蓋住的區塊以那張精靈的寬高為準，還原到工作區的是階段與回合數的橫幅，75 × 14、63 × 14、72 × 14、87 × 20）。函式只有一條路徑，寬、高只決定每列複製的 byte 數與列數，所以小尺寸仍然有效。

- 緩衝區 1 是存下區塊的表面，從快照複製：戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）或工作區開頭起，長度涵蓋「位移 + (高 − 1) × 列距 + 寬」。只有 `fd2_save_screen_block_to_buffer` 讀它。
- 緩衝區 0 是保存的區塊，由 `fd2_save_screen_block_to_buffer` 寫入（`empty`），還原函式讀它。
- 緩衝區 2 是還原的目的，從快照複製工作區的另一處：區塊外的 byte 必須保持原有的內容，寫入的範圍不對就會與原版不同。`dialog_band` 的區塊有許多值為 0 的像素，寫在清零的底上看不出位置，所以目的從戰場視窗左上角起，是真實的戰場畫面。其他案例的目的從工作區開頭起，在視窗上方，幾乎都是 0；它們的區塊沒有值為 0 的像素，寫錯位置同樣看得出來。
- 前三個案例以存下時的同一個列距還原，三種尺寸各一個（列距 0x1C8 與 0x140，位移是視窗中的一格，或 320 寬的表面上某一列的第 5 個 byte）。
- 第四個案例的位移是 0xFFFF5598：存下與還原時都以「緩衝區 + 0x10000」為基底，0x4E947 的 `ADD EDI,EAX` 是 32 位元加法，進位捨去後目的是緩衝區 2 + 0x5598；同時以與存下時不同的列距 0x140 還原，列距只在 0x4E968 加到 EDI。

`fd2_restore_block_loop` 以 ESI、EDI、EBP 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由還原函式的每個案例涵蓋：它寫的每個像素落在緩衝區 2，它讀的寬、高是還原函式剛寫入的全域。

`fd2_save_screen_block_to_buffer` 與還原函式都寫入這兩個全域，工具依名稱比對案例結束時的值。同一案例中兩者寫的值相同，所以案例看不出還原函式漏寫全域；依據是原版的 0x4E935、0x4E93D 與 C 版的程式都寫入檔頭的寬、高。

兩個函式都以 PUSHAD／POPAD 包住本體、沒有回傳值；原版會還原 EAX，C 版的原型允許改變它，不保證相同，所以 `returns void`。

寬或高為 0 的區塊沒有放進案例：遊戲存下的區塊沒有這種尺寸。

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
