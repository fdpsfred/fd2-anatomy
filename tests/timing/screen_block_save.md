# 畫面區塊保存的設定與複製迴圈的逐次呼叫計數

`fd2_save_screen_block_to_buffer` 與 `fd2_save_block_loop`（`src/gfx/blitspr.c`）把表面上一塊矩形區塊的像素存進緩衝區（`saved_screen_block_header` 加寬 × 高 byte 像素），之後由 `fd2_restore_screen_block_from_buffer` 放回。設定函式把寬、高的低 16 位元寫進檔頭與 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows`（0x4E979-0x4E98A），以 ESI、EDI、EBP 傳來源、目的與列距呼叫複製迴圈（0x4E998）。執行的指令只取決於寬與高：高是列計數（0x4E9A2、0x4E9B6），寬是每列 `REP MOVSB` 的重複次數（0x4E9A9、0x4E9B1）；緩衝區位址、表面基底、位移、列距與像素的值都不影響路徑（位移在 0x4E993 只加到 ESI、列距在 0x4E9B4 只加到 ESI）。

輸入是遊戲真正保存的區塊：快照中真實的畫面，尺寸照遊戲的三種。對話框精靈表的圖蓋住的 24 × 20 與 24 × 16（`fd2_blit_indexed_sprite_with_alloc` 在戰場視窗中保存，列距 `WORK_AREA_PITCH` = 0x1C8，位移是視窗中的一格），與對話框開啟動畫的一層 `WIDE_PANEL_WIDTH` × `DIALOG_BAND_HEIGHT` = 0x136 × 0x56（`fd2_play_dialog_open_animation` 在 320 寬的表面上保存，列距 `SCREEN_PITCH` = 0x140，位移是一列加上 `WIDE_PANEL_MARGIN`；這裡以工作區開頭當 320 寬的表面）。只有一條路徑（每列一次 `REP MOVSB`），三種尺寸涵蓋不同的列數與重複次數。函式不讀遊戲狀態，只用 CH02 待命一張快照。

寬或高為 0 的區塊（不複製、65536 列）不在真實資料中，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_save_screen_block_to_buffer` | 寬、高兩個參數的值；其餘參數不取 | 路徑只取決於寬與高的低 16 位元（0x4E976-0x4E98A 寫進兩個全域，迴圈以它們計數）；緩衝區位址（0x4E973）、表面基底（0x4E98C）、位移（0x4E98F）與列距（0x4E995）只決定讀寫的位址 |
| `fd2_save_block_loop` | 入口時兩個全域（寬、高）各 2 bytes | 迴圈次數取自 0x627B6（0x4E9A2）與每列的 0x627B4（0x4E9A9），都是呼叫者剛寫入的；入口的 ESI、EDI、EBP 只決定讀寫的位址 |

```timing
snapshots idle 2
call fd2_save_screen_block_to_buffer buf0 24 20 *data_fd2_graphics_work_area_ptr+0x8088 0x5598 0x1C8
call fd2_save_screen_block_to_buffer buf0 24 16 *data_fd2_graphics_work_area_ptr+0x8088 0x2AF0 0x1C8
call fd2_save_screen_block_to_buffer buf0 0x136 0x56 *data_fd2_graphics_work_area_ptr 0x3C05 0x140
track fd2_save_screen_block_to_buffer arg0:x arg1:v arg2:v arg3:x arg4:x arg5:x
track fd2_save_block_loop mem:data_fd2_graphics_rle_blit_cur_width+0:2 mem:data_fd2_graphics_rle_blit_remaining_rows+0:2
```
