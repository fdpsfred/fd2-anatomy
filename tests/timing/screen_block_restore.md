# 畫面區塊還原的設定與複製迴圈的逐次呼叫計數

`fd2_restore_screen_block_from_buffer`（0x4E92C）與 `fd2_restore_block_loop`（0x4E954）在 `src/gfx/blitspr.c`，把 `fd2_save_screen_block_to_buffer` 存下的區塊（`saved_screen_block_header` 加寬 × 高 byte 像素）放回原來的表面。設定函式把檔頭的寬、高存進 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`（0x4E935、0x4E93D），以 ESI、EDI、EBP 傳像素、目的與列距呼叫複製迴圈（0x4E94C）。執行的指令與字串重複次數只取決於寬與高：高是列計數（0x4E956、0x4E96A），寬是每列 `REP MOVSB` 的重複次數（0x4E95D、0x4E965）。檔頭的位移、像素的值、目的位址與列距都不影響路徑：位移在 0x4E947、列距在 0x4E968，都只加到 EDI。

每次還原之前，驅動先以遊戲產生這種區塊的 `fd2_save_screen_block_to_buffer` 把快照中工作區的內容存進測試緩衝區，再以相同的表面與列距還原；遊戲還原時用的表面與列距也就是存下時的那一組。位移與 [`screen_block_save.md`](screen_block_save.md) 相同，其中兩個的列與遊戲不同，說明見該檔。三種尺寸如下：

| 寬 × 高 | 表面與列距 | 來源 |
| --- | --- | --- |
| 87 × 20 | 工作區的戰場視窗，`WORK_AREA_PITCH`（0x1C8） | 回合數橫幅的尺寸與欄（0x1052E-0x1054C、0x1A6AD-0x1A6CB） |
| 75 × 14 | 工作區的戰場視窗，`WORK_AREA_PITCH`（0x1C8） | 階段橫幅蓋住的範圍（0x1F439-0x1F461） |
| 0x136 × 0x56 | 工作區開頭當成 320 寬的表面，`SCREEN_PITCH`（0x140） | 對話框開啟動畫存下的一層（`WIDE_PANEL_WIDTH` × `DIALOG_BAND_HEIGHT`，0x16705-0x16712）；遊戲中的表面是畫面 0xA0000 |

遊戲還原的區塊除了對話框的這一層，都是一張精靈蓋住的範圍，寬高以那張精靈為準。例如對話框開關時滑動的標記是 24 × 24（列距 0x140，在 0x16662、0x16C25 存下），階段橫幅是 75 × 14、63 × 14、72 × 14，回合數橫幅是 87 × 20（列距 0x1C8，在 0x1F461、0x1F48F、0x1054C、0x1A6CB 存下）。追蹤的兩個函式都只有一條路徑（每列一次 `REP MOVSB`），寬與高只改變列數與重複次數，所以這三種尺寸就走完全部的路徑。函式不讀遊戲狀態，只用 CH02 待命一張快照。`fd2_save_screen_block_to_buffer` 在這裡不追蹤，它的計數規格是 [`screen_block_save.md`](screen_block_save.md)。

遊戲還原的區塊沒有寬或高為 0 的，不放進規格；依 asm，寬為 0 時每列不複製，高為 0 時會跑 65536 列。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_restore_screen_block_from_buffer` | 區塊開頭 4 bytes（寬、高）的雜湊 | 路徑只取決於寬與高（檔頭 +0、+2，0x4E933-0x4E93D）；+4 的位移只加到目的位址（0x4E947），目的（第 2 個參數）與列距（第 3 個參數）只決定寫到哪裡 |
| `fd2_restore_block_loop` | 入口時兩個全域（寬、高）各 2 bytes | 迴圈次數取自 0x627B6（0x4E956）與每列的 0x627B4（0x4E95D），都是呼叫者剛寫入的；入口的 ESI、EDI、EBP 只決定讀寫的位址 |

```timing
snapshots idle 2
call fd2_save_screen_block_to_buffer buf0 87 20 *data_fd2_graphics_work_area_ptr+0x8088 0x9614 0x1C8
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr+0x8088 0x1C8
call fd2_save_screen_block_to_buffer buf0 75 14 *data_fd2_graphics_work_area_ptr+0x8088 0x9265 0x1C8
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr+0x8088 0x1C8
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 *data_fd2_graphics_work_area_ptr 0x3C05 0x140
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr 0x140
track fd2_restore_screen_block_from_buffer arg0:h4 arg1:x arg2:x
track fd2_restore_block_loop mem:data_fd2_graphics_blit_width+0:2 mem:data_fd2_graphics_blit_row_count+0:2
```
