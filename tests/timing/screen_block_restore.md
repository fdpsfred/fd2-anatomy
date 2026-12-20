# 畫面區塊還原的設定與複製迴圈的逐次呼叫計數

`fd2_restore_screen_block_from_buffer` 與 `fd2_restore_block_loop`（`src/gfx/blitspr.c`）把 `fd2_save_screen_block_to_buffer` 存下的區塊（`saved_screen_block_header` 加寬 × 高 byte 像素）放回原來的表面。設定函式把檔頭的寬、高存進 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows`（0x4E935、0x4E93D），以 ESI、EDI、EBP 傳像素、目的與列距呼叫複製迴圈（0x4E94C）。執行的指令只取決於寬與高：高是列計數（0x4E956、0x4E96A），寬是每列 `REP MOVSB` 的重複次數（0x4E95D、0x4E965）；檔頭的位移、像素的值、目的位址與列距都不影響路徑（位移在 0x4E947、列距在 0x4E968 只加到 EDI）。

輸入是遊戲真正保存的區塊：每個驅動先以 `fd2_save_screen_block_to_buffer`（遊戲中產生這些區塊的函式，`src/gfx/blitspr.c`、`src/dialog/dialog.c`）把快照中真實的畫面存進測試緩衝區，再以同一個表面還原，與遊戲先存後還原的順序相同（`fd2_cleanup_dialog_sprite_buffer`）。尺寸照遊戲的三種：對話框精靈表的圖蓋住的 24 × 20 與 24 × 16（`fd2_blit_indexed_sprite_with_alloc` 在戰場視窗中、列距 `WORK_AREA_PITCH` = 0x1C8，位移是視窗中的一格），與對話框開啟動畫的一層 `WIDE_PANEL_WIDTH` × `DIALOG_BAND_HEIGHT` = 0x136 × 0x56（`fd2_play_dialog_open_animation` 在 320 寬的表面上、列距 `SCREEN_PITCH` = 0x140、位移是一列加上 `WIDE_PANEL_MARGIN`；這裡以工作區開頭當 320 寬的表面）。只有一條路徑（每列一次 `REP MOVSB`），三種尺寸涵蓋不同的列數與重複次數。函式不讀遊戲狀態，只用 CH02 待命一張快照。`fd2_save_screen_block_to_buffer` 不追蹤，它屬於別的單位。

寬或高為 0 的區塊（不複製、65536 列）不在真實資料中，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_restore_screen_block_from_buffer` | 區塊開頭 4 bytes（寬、高）的雜湊 | 路徑只取決於寬與高（檔頭 +0、+2，0x4E933-0x4E93D）；+4 的位移只加到目的位址；目的與列距不影響路徑 |
| `fd2_restore_block_loop` | 入口時兩個全域（寬、高）各 2 bytes | 迴圈次數取自 0x627B6（0x4E956）與每列的 0x627B4（0x4E95D），都是呼叫者剛寫入的；入口的 ESI、EDI、EBP 只決定讀寫的位址 |

```timing
snapshots idle 2
call fd2_save_screen_block_to_buffer buf0 24 20 *data_fd2_graphics_work_area_ptr+0x8088 0x5598 0x1C8
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr+0x8088 0x1C8
call fd2_save_screen_block_to_buffer buf0 24 16 *data_fd2_graphics_work_area_ptr+0x8088 0x2AF0 0x1C8
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr+0x8088 0x1C8
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 *data_fd2_graphics_work_area_ptr 0x3C05 0x140
call fd2_restore_screen_block_from_buffer buf0 *data_fd2_graphics_work_area_ptr 0x140
track fd2_restore_screen_block_from_buffer arg0:h4 arg1:x arg2:x
track fd2_restore_block_loop mem:data_fd2_graphics_rle_blit_cur_width+0:2 mem:data_fd2_graphics_rle_blit_remaining_rows+0:2
```
