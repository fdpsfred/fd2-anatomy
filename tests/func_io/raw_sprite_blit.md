# 不透明原始像素精靈

`fd2_blit_sprite_raw_with_header`（`src/gfx/blitspr.c`，0x4E9BB）把一張 `image_header` 加寬 × 高 byte 原始像素的圖逐列複製到目的區，值為 0 的像素也照寫，目的區每列寫入範圍之外的 byte 保留原有的內容。輸入的圖與 [`tests/timing/raw_sprite_blit.md`](../timing/raw_sprite_blit.md) 相同，取自 CH02 待命快照中的介面精靈表（`data_fd2_ui_anim_sprite_sheet_ptr`，FDOTHER.DAT 第 5 項），都是遊戲經 `fd2_blit_sheet_sprite_at_offset` 真正畫的圖：

- 緩衝區 0 是一張圖，從快照複製正好 4 + 寬 × 高 bytes（第 1 張 3 × 3 是 0xD、第 5 張 16 × 3 與第 0xA 張 3 × 16 是 0x34、第 0xD 張 16 × 16 是 0x104、第 0x12 張 14 × 10 是 0x90、第 0x17 張 1 × 5 是 0x9、第 0x35 張 29 × 24 是 0x2BC、第 0x37 與 0x3B 張 24 × 20 是 0x1E4、第 0x40 張 21 × 8 是 0xAC）。函式只讀它，讀的範圍不超過標頭加像素。
- 緩衝區 1 是目的。目的區是輸入：從快照複製工作區的內容，每列寫入範圍之外的 byte 以原有的內容比對，看得出列距與每列寬度是否正確。列距 0x1C8 的案例（最高 16 列）複製戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）起的 0x2400 bytes，是真實的戰場畫面；列距 0x140 的案例（最高 24 列，24 × 0x140 = 0x1E00）複製工作區開頭起的 0x1E00 bytes，這一段在視窗上方，除了 9 個 byte 以外都是 0。這些圖沒有值為 0 的像素，所以寫到底為 0 的地方也看得出來。

函式只有一條路徑：每列一次 `REP MOVSB`，寬高決定複製的次數與範圍（0x4E9D4-0x4E9DF）。案例的寬有 1、3、14、16、21、24、29，高有 3、5、8、10、16、20、24。

沒有放進案例的情形：

- 遊戲還會畫兩種寬高的圖：法術清單的 MP 標籤（介面精靈表第 0x5C 張，20 × 8，0x1CF72）與價格前的金幣（選單畫面圖集第 0xF 張，6 × 8，0x2DEAF、0x30B4A）。
- 遊戲經這個函式畫的圖都沒有值為 0 的像素，所以案例看不出「值為 0 的像素也照寫」；依據是原版的 `REP MOVSB` 與 C 版的逐 byte 複製都不檢查像素的值。

函式以 PUSHAD／POPAD 包住本體、沒有回傳值；原版會還原 EAX，C 版的原型允許改變它，不保證相同，所以 `returns void`。函式不寫任何遊戲全域。

```funcio
snapshot idle 2
returns fd2_blit_sprite_raw_with_header void
case work_frame_corner
buf 0 snap 0xd *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xa]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_raw_with_header buf1 buf0 0x1C8
case work_frame_top_first
buf 0 snap 0x34 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x1a]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_raw_with_header buf1 buf0 0x1C8
case work_frame_left
buf 0 snap 0x34 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x2e]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_raw_with_header buf1 buf0 0x1C8
case work_frame_fill
buf 0 snap 0x104 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_raw_with_header buf1 buf0 0x1C8
case work_prompt_arrow
buf 0 snap 0x90 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x4e]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_raw_with_header buf1 buf0 0x1C8
case screen_hp_bar_start
buf 0 snap 0x9 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x62]
buf 1 snap 0x1e00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_raw_with_header buf1 buf0 0x140
case screen_team_flag_ally
buf 0 snap 0x2bc *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda]
buf 1 snap 0x1e00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_raw_with_header buf1 buf0 0x140
case screen_status_icon
buf 0 snap 0x1e4 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xe2]
buf 1 snap 0x1e00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_raw_with_header buf1 buf0 0x140
case screen_item_box_weapon
buf 0 snap 0x1e4 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xf2]
buf 1 snap 0x1e00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_raw_with_header buf1 buf0 0x140
case screen_icon_ap
buf 0 snap 0xac *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x106]
buf 1 snap 0x1e00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_raw_with_header buf1 buf0 0x140
```
