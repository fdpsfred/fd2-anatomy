# 透明原始像素精靈的設定與繪製迴圈

`fd2_blit_sprite_with_stride_setup`（0x4E9E4，`src/gfx/blitspr.c`）的參數是目的位址、圖與列距。它把列距的低 16 位元存進 `data_fd2_graphics_glyph_blit_state.pitch`，再呼叫繪製迴圈 `fd2_blit_sprite_with_stride_loop`（0x4E9FF），把一張 `image_header` 加寬 × 高 byte 原始像素的圖畫到目的緩衝區，值為 0 的像素不寫、保留目的原有的內容。

圖取自 CH02 待命快照中的對話框精靈表（`data_fd2_menu_dialog_box_sprite_sheet_ptr`，內容就是 FDOTHER.DAT 第 2 項，共 78 張圖）。每三張是一個選項框的一組：第一、二張輪流顯示成閃爍，第三張是選項停用時的圖。案例依圖的內容選，涵蓋兩條路徑與兩種高度：

- 一般的圖（第 0、1、2 張，寬 24、高 20，各有 4 個像素為 0）同時走寫入與跳過兩條路徑。它們是行動選單「攻擊」選項的三張圖，遊戲都會畫。
- 高 16 的圖（第 48、49 張，寬 24）沒有 0 的像素，每個像素都寫入。它們是是否確認框左邊的「YES」，遊戲會畫。
- 全部為 0 的圖（第 11、47、50、77 張，寬 24、高 20）每個像素都跳過。它們是各組的第三張，屬於不會停用的選項或沒有停用狀態的是否確認框，遊戲不會選到；放進來是為了單獨檢查跳過路徑。

緩衝區與列距：

- 緩衝區 0 是圖，從快照複製 0x1E4 bytes（最大的圖 4 + 24 × 20 = 0x1E4；高 16 的圖是 0x184 bytes，多複製的是表中下一張圖的開頭）。函式只讀它。
- 緩衝區 1 是目的。函式只寫不讀，但跳過的像素要留下原有的內容，所以從快照複製而不清零：目的若清零，把 0 寫進去與跳過的結果相同，分不出來。
- `work_` 開頭的案例用遊戲畫這張表的列距 `WORK_AREA_PITCH`（0x1C8），目的複製戰場工作區視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）起的 0x2400 bytes（20 列 × 0x1C8 = 0x23A0），內容是戰場畫面；這些案例跳過的像素，目的原值都不是 0。
- `screen_` 開頭的案例用列距 `SCREEN_PITCH`（0x140）。遊戲以這個列距畫的是城鎮設施選單的選項與對話開啟、關閉動畫的精靈，不是這張表的圖。目的複製工作區開頭起的 0x1900 bytes（20 列 × 0x140）；那裡是視窗外的留白，幾乎都是 0，第 50、77 張涵蓋的 480 個目的像素只有 6 個不是 0，所以跳過路徑主要由 `work_` 案例檢查。
- `work_sprite0_high_stride` 的列距是 0x101C8：只有低 16 位元存進全域，實際的列距是 0x1C8（0x4E9EE-0x4E9F1 只寫 AX；0x4EA0B-0x4EA0D 清 EBX 後讀回 BX）。遊戲的呼叫者只傳 0x1C8 與 0x140，這個案例只檢查截斷。

寬或高為 0 的圖不在這張表中，沒有案例。

`fd2_blit_sprite_with_stride_loop` 以 EDI、ESI 收參數，C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由設定函式的每個案例涵蓋：它畫的每個像素落在緩衝區 1，它讀的列距是設定函式寫入的全域。

設定函式寫入的 `data_fd2_graphics_glyph_blit_state` 由工具依名稱比對。原版的設定函式以 PUSHAD／POPAD 包住本體，EAX 維持呼叫前的值，沒有回傳值；C 版結束時留在 EAX 的值可能不同，所以宣告 `void`、不比對 EAX。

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
