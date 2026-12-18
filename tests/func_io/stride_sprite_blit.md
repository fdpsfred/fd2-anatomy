# 透明原始像素精靈的設定與繪製迴圈

`fd2_blit_sprite_with_stride_setup`（`src/gfx/blitspr.c`）把列距的低 16 位元存進 `data_fd2_graphics_glyph_blit_state.pitch`，再呼叫繪製迴圈 `fd2_blit_sprite_with_stride_loop`，把一張 `image_header` 加寬 × 高 byte 原始像素的圖畫到目的緩衝區，值為 0 的像素不寫、保留目的原有的內容。輸入與 `tests/timing/stride_sprite_blit.md` 相同，取自 CH02 待命快照中的對話框精靈表（`data_fd2_menu_dialog_box_sprite_sheet_ptr`，FDOTHER.DAT 第 2 項），都是遊戲真正畫的圖：

- 緩衝區 0 是一張圖，從快照複製 0x1E4 bytes（最大的圖 4 + 24 × 20 = 0x1E4；高 16 的圖是 0x184 bytes，多複製的是表中下一張圖）。函式只讀它。
- 緩衝區 1 是目的。目的區是輸入：從快照複製真實的戰場畫面，跳過寫入的像素以原有的內容比對（目的若清零，全部為 0 的圖寫不寫都一樣，分不出跳過路徑）。工作區的案例複製戰場工作區視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）起的 0x2400 bytes（20 列 × 列距 0x1C8 = 0x23A0）；以 320 寬的列距 0x140 畫的案例複製工作區開頭起的 0x1900 bytes（20 列 × 0x140）。
- 一般的圖（第 0、1、2 張，各有 4 個像素為 0）同時走寫入與跳過兩條路徑；全部為 0 的圖（第 11、47、77 張）每個像素都跳過；高 16 的圖（第 48、49 張）沒有 0 的像素。
- 列距 0x101C8 的案例畫第 0 張到工作區：只有低 16 位元存進全域，列距實際是 0x1C8（0x4E9EE-0x4E9F1 只寫 AX；0x4EA0B-0x4EA0D 清 EBX 後讀回 BX）。

`fd2_blit_sprite_with_stride_loop` 以 EDI、ESI 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由設定函式的每個案例涵蓋：它畫的每個像素落在緩衝區 1，它讀的列距是設定函式寫入的全域。

設定函式寫入的 `data_fd2_graphics_glyph_blit_state` 由工具依名稱比對。設定函式以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`。

```funcio
snapshot idle 2
returns fd2_blit_sprite_with_stride_setup void
case work_sprite0
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x1C8
case work_sprite1
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x4]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x1C8
case work_sprite2
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x8]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x1C8
case work_sprite11
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x2c]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x1C8
case work_sprite47
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xbc]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x1C8
case work_sprite0_high_stride
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x101C8
case screen_sprite48
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc0]
buf 1 snap 0x1900 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x140
case screen_sprite49
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc4]
buf 1 snap 0x1900 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x140
case screen_sprite50
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc8]
buf 1 snap 0x1900 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x140
case screen_sprite77
buf 0 snap 0x1e4 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x134]
buf 1 snap 0x1900 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_with_stride_setup buf1 buf0 0x140
```
