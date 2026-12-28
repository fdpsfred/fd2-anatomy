# 畫面區塊保存的設定與複製迴圈的逐次呼叫計數

`fd2_save_screen_block_to_buffer`（0x4E96F）與 `fd2_save_block_loop`（0x4E9A0）在 `src/gfx/blitspr.c`，把表面上一塊矩形區塊的像素存進緩衝區（`saved_screen_block_header` 加寬 × 高 byte 像素），供 `fd2_restore_screen_block_from_buffer` 放回。設定函式把寬、高的低 16 位元寫進檔頭與 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`（0x4E979-0x4E98A），以 ESI、EDI、EBP 傳來源、目的與列距呼叫複製迴圈（0x4E998）。執行的指令與字串重複次數只取決於寬與高：高是列計數（0x4E9A2、0x4E9B6），寬是每列 `REP MOVSB` 的重複次數（0x4E9A9、0x4E9B1）；緩衝區位址、表面基底、位移、列距與像素的值都不影響路徑（位移在 0x4E992 存進檔頭、在 0x4E993 加到 ESI，列距在 0x4E9B4 只加到 ESI）。

驅動保存的是快照中工作區的內容，三種尺寸如下：

| 寬 × 高 | 表面與列距 | 位移 | 來源 |
| --- | --- | --- | --- |
| 87 × 20 | 工作區的戰場視窗，`WORK_AREA_PITCH`（0x1C8） | 0x9614，視窗中的 (0x74, 0x54) | 回合數橫幅的尺寸與欄（0x1052E-0x1054C、0x1A6AD-0x1A6CB） |
| 75 × 14 | 工作區的戰場視窗，`WORK_AREA_PITCH`（0x1C8） | 0x9265，視窗中的 (0x55, 0x52) | 階段橫幅蓋住的範圍（0x1F439-0x1F461） |
| 0x136 × 0x56 | 工作區開頭當成 320 寬的表面，`SCREEN_PITCH`（0x140） | 0x3C05，48 × 0x140 加上 `WIDE_PANEL_MARGIN`（5） | 對話框開啟動畫存下的一層（`WIDE_PANEL_WIDTH` × `DIALOG_BAND_HEIGHT`，0x16705-0x16712）；遊戲中的表面是畫面 0xA0000 |

表中的位移只影響讀寫的位址，其中兩個的列與遊戲不同：遊戲在工作區存回合數橫幅的列是 0x58、0x5D、0x64、0xA5（0x54 加上 2、3、4、9 的平方，0x1A6A8-0x1A6B2），存對話框這一層的列是 2 或 0x70（0x16190、0x1627A、0x166AD、0x166C3）。

遊戲保存的區塊除了對話框的這一層，都是一張精靈蓋住的範圍，寬高以那張精靈為準。例如對話框開關時滑動的標記是 24 × 24（列距 0x140，在 0x16662、0x16C25 存下）；在工作區以列距 0x1C8 存下的有階段橫幅 75 × 14、63 × 14、72 × 14（0x1F461、0x1F48F）、回合數橫幅 87 × 20（0x1054C、0x1A6CB）與戰鬥面板 82 × 16（0x1E672、0x1E6F0）。追蹤的兩個函式都只有一條路徑（每列一次 `REP MOVSB`），寬與高只改變列數與重複次數，所以這三種尺寸就走完全部的路徑。函式不讀遊戲狀態，只用 CH02 待命一張快照。

遊戲保存的區塊沒有寬或高為 0 的，不放進規格；依 asm，寬為 0 時每列不複製，高為 0 時會跑 65536 列。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_save_screen_block_to_buffer` | 寬、高兩個參數的值；其餘參數不取 | 路徑只取決於寬與高的低 16 位元（0x4E976-0x4E98A 寫進兩個全域，迴圈以它們計數）；緩衝區位址（0x4E973）、表面基底（0x4E98C）、位移（0x4E98F）與列距（0x4E995）只決定讀寫的位址，位移另外存進檔頭（0x4E992） |
| `fd2_save_block_loop` | 入口時兩個全域（寬、高）各 2 bytes | 迴圈次數取自 0x627B6（0x4E9A2）與每列的 0x627B4（0x4E9A9），都是呼叫者剛寫入的；入口的 ESI、EDI、EBP 只決定讀寫的位址 |

```timing
snapshots idle 2
call fd2_save_screen_block_to_buffer buf0 87 20 *data_fd2_graphics_work_area_ptr+0x8088 0x9614 0x1C8
call fd2_save_screen_block_to_buffer buf0 75 14 *data_fd2_graphics_work_area_ptr+0x8088 0x9265 0x1C8
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 *data_fd2_graphics_work_area_ptr 0x3C05 0x140
track fd2_save_screen_block_to_buffer arg0:x arg1:v arg2:v arg3:x arg4:x arg5:x
track fd2_save_block_loop mem:data_fd2_graphics_blit_width+0:2 mem:data_fd2_graphics_blit_row_count+0:2
```
