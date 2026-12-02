# 對話像素串流三個繪製函式與解碼函式的逐次呼叫計數

`fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`（`src/gfx/blitspr.c`）各自把一張 `image_header` 加編碼像素串流的圖畫到目的緩衝區，每個像素呼叫一次 `fd2_decode_dialog_pixel_byte`（以 AX 與 ESI 傳遞狀態）。四個函式執行的指令只取決於標頭的寬高與串流內容：目的位址、列距與目的原有的內容都不影響（透明版只依解出的像素值是否為 0 決定寫不寫）。

戰場的兩種計時快照呼叫不到透明版與鏡像版，所以從補拍快照 `snap/battle_march_prompt.md`（CH02 戰場，「出擊」確認框開著，說話者的肖像已載入 `data_fd2_portrait_sprite_buf_ptr`）直接呼叫三個繪製函式，輸入都是遊戲真正畫的圖：

- 透明版：死亡動畫的 12 格（`src/anim/anicombt.c`：`data_fd2_ui_anim_sprite_sheet_ptr` 的第 0x44～0x4F 張，位移表在 sheet + 6 + 編號 × 4），畫到戰場工作區的視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`），列距 0x1C8。
- 不透明版：`fd2_render_mini_char_status_panel` 的底圖（同一張 sheet 的第 0x16 張，位移表 +0x5E）與狀態畫面的面板（`src/gfx/rndstat.c`，第 0x14 張，位移表 +0x56，畫在第 7 列第 0x5C 欄 = 0x91C），以及已載入的肖像的四格（肖像資源開頭四個 dword 是各格的位移），畫在上方對白位置（`DIALOG_PORTRAIT_POS_TOP` = 0x728）；目的是清零的測試緩衝區 1，列距 0x140。
- 鏡像版：同一張肖像的四格，目的就是這個確認框自己畫肖像的位置（`fd2_text_dialog_typewriter_loop`：`data_fd2_ui_slide_composed_target_buf_ptr + data_fd2_dialog_active_portrait_blit_offset`，快照中是下方對白位置 0x9017 的最右像素），列距 0x140。

這張快照的檢查點不穩定（確認框等待時抽亂數），但圖資料來自 FDOTHER.DAT 與 DATO.DAT，與亂數和 tick 無關。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_sprite_with_decoded_pixels` | 圖資料開頭 0xA00 bytes 的雜湊 | 12 格中最長的一張（標頭加串流）是 2502 bytes，0xA00 全部涵蓋，而且還在 sheet 之內；目的與列距不影響路徑 |
| `fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored` | 圖資料開頭 0xE44 bytes 的雜湊 | 兩張面板分別是 959 與 2602 bytes，全部涵蓋。肖像四格依序是 3654、3662、3686、3652 bytes，最後一格緊貼資源緩衝區的結尾（0x2B0A + 0xE44 = 0x394E），雜湊不能讀過結尾（之後是兩邊內容不同的 heap），所以取最後一格的長度 0xE44：最後一格全部涵蓋，前三格只有結尾的 2～34 bytes 不在雜湊內。四格只有嘴形附近不同，雜湊必須長到涵蓋那一段才分得開（取 0xA00 時前三格的雜湊相同）；兩邊的圖都來自同一份 DATO.DAT，沒涵蓋的結尾由 `tests/func_io/dialog_pixel_blits.md` 以整份資源的內容比對 |
| `fd2_decode_dialog_pixel_byte` | 入口的 EAX 與 ESI 所指的 2 bytes | AH 是剩餘重複次數、AL 是上次的像素（呼叫者的 EAX 高半在 0x4E872 之前就由驅動清為 0，`LODSW` 與 `XOR AX,AX` 不改高半）；ESI 所指的是命令 byte 與連續段的像素 byte，路徑只看這些 |

```timing
snapshot tests/timing/snap/battle_march_prompt.md
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x116] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x11a] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x11e] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x122] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x126] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x12a] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x12e] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x132] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x136] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x13a] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x13e] 0x1C8
call fd2_blit_sprite_with_decoded_pixels *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x142] 0x1C8
call fd2_dialog_sprite_blit_normal buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x5e] 0x140
call fd2_dialog_sprite_blit_normal buf1+0x91c *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x56] 0x140
call fd2_dialog_sprite_blit_normal buf1+0x728 *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr] 0x140
call fd2_dialog_sprite_blit_normal buf1+0x728 *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0x4] 0x140
call fd2_dialog_sprite_blit_normal buf1+0x728 *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0x8] 0x140
call fd2_dialog_sprite_blit_normal buf1+0x728 *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0xc] 0x140
call fd2_dialog_sprite_blit_mirrored *data_fd2_ui_slide_composed_target_buf_ptr+*data_fd2_dialog_active_portrait_blit_offset *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr] 0x140
call fd2_dialog_sprite_blit_mirrored *data_fd2_ui_slide_composed_target_buf_ptr+*data_fd2_dialog_active_portrait_blit_offset *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0x4] 0x140
call fd2_dialog_sprite_blit_mirrored *data_fd2_ui_slide_composed_target_buf_ptr+*data_fd2_dialog_active_portrait_blit_offset *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0x8] 0x140
call fd2_dialog_sprite_blit_mirrored *data_fd2_ui_slide_composed_target_buf_ptr+*data_fd2_dialog_active_portrait_blit_offset *data_fd2_portrait_sprite_buf_ptr+[*data_fd2_portrait_sprite_buf_ptr+0xc] 0x140
track fd2_blit_sprite_with_decoded_pixels arg0:x arg1:h0xA00 arg2:x
track fd2_dialog_sprite_blit_normal arg0:x arg1:h0xE44 arg2:x
track fd2_dialog_sprite_blit_mirrored arg0:x arg1:h0xE44 arg2:x
track fd2_decode_dialog_pixel_byte reg:EAX:v reg:ESI:h2
```
