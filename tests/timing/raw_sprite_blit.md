# 不透明原始像素精靈的逐次呼叫計數

`fd2_blit_sprite_raw_with_header`（`src/gfx/blitspr.c`）把一張 `image_header` 加寬 × 高 byte 原始像素的圖逐列複製到目的區，值為 0 的像素也照寫。執行的指令與字串重複次數只取決於圖的標頭：高度是 0x4E9DD-0x4E9DF 的列迴圈次數，寬度是每列 0x4E9D8 `REP MOVSB` 的重複次數（0x4E9C8-0x4E9D5）；像素的值不影響路徑（`REP MOVSB` 原樣搬移），目的位址與列距也不影響（0x4E9DB 只加到 EDI）。

輸入是介面精靈表（FDOTHER.DAT 第 5 項，`data_fd2_ui_anim_sprite_sheet_ptr`，遊戲啟動時由 `main` 載入，所以任何一張快照都有）中這個函式真正畫的圖：唯一的呼叫者 `fd2_blit_sheet_sprite_at_offset` 從表 +6 起的 dword 位移表取圖（0x16867-0x1686F），呼叫它的地方取的是對話框的框線與底（`UI_SPRITE_FRAME_*`，3 × 3、16 × 3、3 × 16、16 × 16）、提示箭頭（14 × 10）、HP／MP 條的段（1 × 5）、狀態面板的陣營旗（29 × 24）、狀態圖示與道具框（24 × 20）、數值標籤（21 × 8）。驅動各取一張：第 1、5、0xA、0xD、0x12、0x17、0x35、0x37、0x3B、0x40 張，涵蓋每一種寬高。目的照遊戲的兩種用法：工作區（列距 `WORK_AREA_PITCH` = 0x1C8）與 320 寬的緩衝區（列距 `SCREEN_PITCH` = 0x140）。函式不讀遊戲狀態，只用 CH02 待命一張快照。

寬為 0 的圖（每列不複製）與高為 0 的圖（65536 列）不在真實資料中，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_sprite_raw_with_header` | 圖起點的 4 bytes（標頭）的雜湊 | 路徑只取決於 0x4E9C8、0x4E9CD 兩個 `LODSW` 讀出的寬與高；像素由 `REP MOVSB` 原樣搬移，不影響指令與重複次數。目的（第 1 個參數）與列距（第 3 個參數）只決定寫到哪裡（0x4E9BF、0x4E9DB），不列入 |

```timing
snapshots idle 2
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xa] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x1a] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x2e] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x4e] 0x1C8
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x62] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xe2] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xf2] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x106] 0x140
track fd2_blit_sprite_raw_with_header arg0:x arg1:h4 arg2:x
```
