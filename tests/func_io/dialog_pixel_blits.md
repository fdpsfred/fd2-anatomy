# 對話像素串流的三個繪製函式

`fd2_blit_sprite_with_decoded_pixels`（0x4E85B）、`fd2_dialog_sprite_blit_normal`（0x4E8AF）、`fd2_dialog_sprite_blit_mirrored`（0x4E8E1）都在 `src/gfx/blitspr.c`，參數是目的位址、圖與列距，各自把一張 `image_header` 加編碼像素串流的圖畫到目的緩衝區：透明版略過值為 0 的像素，不透明版每個像素都寫，鏡像版也每個像素都寫，但每列由右往左。圖與 [`tests/timing/dialog_pixel_blits.md`](../timing/dialog_pixel_blits.md) 相同，取自補拍快照 [`tests/timing/snap/battle_march_prompt.md`](../timing/snap/battle_march_prompt.md)（CH02 戰場的「出擊」確認框，說話者的肖像已載入），都是遊戲以同一個函式畫的圖：

- 透明版：死亡動畫的 12 格（`data_fd2_ui_anim_sprite_sheet_ptr` 的第 0x44～0x4F 張），每張複製 0xA00 bytes（最長的一張是 2502 bytes）。目的是戰場工作區視窗左上角起的 0x8000 bytes（最高的幾格是 71 列，71 × 列距 0x1C8 = 0x7E78），從快照複製，所以透明像素底下是真實的戰場畫面，那些位置的值都不是 0，多寫了 0 看得出來。遊戲中這些圖畫在死亡單位的位置，不是視窗左上角；目的位址不影響函式的路徑。
- 不透明版：迷你狀態面板的底圖（第 0x16 張，959 bytes，畫在緩衝區開頭）、狀態畫面的面板（第 0x14 張，2602 bytes，畫在第 7 列第 0x5C 欄 = 0x91C），以及已載入的肖像（DATO.DAT 的第 0 項，整項 0x394E bytes 複製進緩衝區 0）的四格，畫在上方對白位置（0x728）。目的是清零的緩衝區，列距 0x140。
- 鏡像版：同一張肖像的四格，目的是下方對白位置的最右像素（0x9017），也是清零的緩衝區與列距 0x140。

肖像四格在資源中的位移是資源開頭的四個 dword：0x10、0xE56、0x1CA4、0x2B0A（最後一格到 0x394E 結束）。複製的長度不夠時，函式會讀到案例沒有提供的 byte，案例就失敗。

這些圖涵蓋解碼的每一條路徑：單一像素的 byte、連續段的開頭與連續段的中間；死亡動畫的圖還有跨到下一列的連續段，以及值為 0xC0 的 byte（單一像素的最大值）。沒有涵蓋的是不透明版與鏡像版寫入值為 0 的像素：這兩個函式的案例用的圖都沒有這種像素，而且目的是清零的，寫了 0 也看不出來。

`fd2_decode_dialog_pixel_byte`（0x4E916）的可攜 C 版與原版的介面不同（原版以 AX、ESI 傳遞狀態，C 版以參數與回傳值），不能以同一組輸入單獨呼叫，由這三個呼叫者的每個案例涵蓋：解出的每個像素都寫進目的緩衝區，或決定寫不寫。

三個函式都以 PUSHAD／POPAD 包住本體、沒有回傳值，原版結束時 EAX 還是呼叫前的值；C 版結束時 EAX 留下什麼由編譯器決定，所以寫 `returns void`，不比 EAX。

```funcio
snapshot tests/timing/snap/battle_march_prompt.md
returns fd2_blit_sprite_with_decoded_pixels void
returns fd2_dialog_sprite_blit_normal void
returns fd2_dialog_sprite_blit_mirrored void
case death0
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x116]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death1
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x11a]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death2
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x11e]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death3
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x122]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death4
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x126]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death5
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x12a]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death6
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x12e]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death7
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x132]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death8
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x136]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death9
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x13a]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death10
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x13e]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case death11
buf 0 snap 0xA00 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x142]
buf 1 snap 0x8000 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_with_decoded_pixels buf1 buf0 0x1C8
case mini_status_bg
buf 0 snap 0x3bf *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x5e]
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1 buf0 0x140
case status_panel
buf 0 snap 0xa2a *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x56]
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1+0x91c buf0 0x140
case normal_portrait_frame0
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1+0x728 buf0+0x10 0x140
case normal_portrait_frame1
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1+0x728 buf0+0xe56 0x140
case normal_portrait_frame2
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1+0x728 buf0+0x1ca4 0x140
case normal_portrait_frame3
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_normal buf1+0x728 buf0+0x2b0a 0x140
case mirrored_portrait_frame0
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_mirrored buf1+0x9017 buf0+0x10 0x140
case mirrored_portrait_frame1
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_mirrored buf1+0x9017 buf0+0xe56 0x140
case mirrored_portrait_frame2
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_mirrored buf1+0x9017 buf0+0x1ca4 0x140
case mirrored_portrait_frame3
buf 0 snap 0x394e *data_fd2_portrait_sprite_buf_ptr
buf 1 zero
call fd2_dialog_sprite_blit_mirrored buf1+0x9017 buf0+0x2b0a 0x140
```
