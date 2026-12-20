# 縮放並跳過透明像素的原始像素圖

`fd2_blit_sprite_scaled_with_skip`（`src/gfx/blitspr.c`）把一張 `image_header` 加寬 × 高 byte 原始像素的圖，以最近鄰取樣縮放成 scale_num × scale_den 像素畫進目的區：取到的像素為 0 就不寫（透明），其他值照寫；五個參數與標頭的寬、高先寫進 `data_fd2_graphics_sprite_blit_scaler_loop_state`、`data_fd2_graphics_sprite_blit_scale_num`、`_scale_den`、`_src_width`、`_src_height`。原版沒有任何地方呼叫它（入口 0x4EAE6 沒有參考），所以沒有遊戲傳入的參數可取，也不寫計數規格：圖取自 CH02 待命快照中已載入的兩張精靈表，縮放後的寬高由判斷者選，涵蓋放大、縮小、原尺寸與兩軸比例不同、不是整數倍的組合。介面精靈表（`data_fd2_ui_anim_sprite_sheet_ptr`，FDOTHER.DAT 第 5 項）取遊戲真正以原始像素畫的圖（與 `raw_sprite_blit.md` 相同），它們沒有值為 0 的像素；透明的跳過由 `data_fd2_resource_portrait_sheet_ptr`（FDOTHER.DAT 第 6 項）的第 0x7D 張涵蓋：3 × 13 的原始像素圖（資源中佔正好 4 + 39 bytes），四個角是 0。

- 緩衝區 0 是一張圖，從快照複製正好 4 + 寬 × 高 bytes（介面精靈表第 0xD 張 16 × 16 是 0x104、第 0x35 張 29 × 24 是 0x2BC、第 0x37 與 0x3B 張 24 × 20 是 0x1E4、第 0x40 張 21 × 8 是 0xAC、第 0x12 張 14 × 10 是 0x90、第 0x17 張 1 × 5 是 0x9、第 0xA 張 3 × 16 是 0x34；第 6 項第 0x7D 張 3 × 13 是 0x2B）。函式只讀它：兩軸的取樣都在累加器不小於來源大小時才停止前進（0x4EB35-0x4EB47、0x4EB61-0x4EB6A），每列與每欄的最後一次取樣正好落在最後一個來源列與來源欄，所以讀的範圍不超過標頭加像素；長度是上限，讀過結尾時案例會失敗。
- 緩衝區 1 是目的。目的區是輸入：從快照複製真實的戰場畫面，透明像素與每列寫入範圍之外的 byte 以原有的內容比對，看得出透明的跳過、列距與每列寬度是否正確。列距 0x140 的案例（最多 48 列，48 × 0x140 = 0x3C00）複製工作區開頭起的 0x3C00 bytes；列距 0x1C8 的案例（8 列）複製戰場工作區視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）起的 0x2400 bytes。
- 每列的欄數是 `LOOP` 的計數（0x4EB78）、列數是 `rows_remaining` 的倒數（0x4EB84），兩者都不為 0；計數為 0 會跑 2^32 欄或 65536 列，不放進規格。

函式以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`。寫入的五個全域由工具依名稱比對。

```funcio
snapshot idle 2
returns fd2_blit_sprite_scaled_with_skip void
case sheet0d_same_size
buf 0 snap 0x104 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 16 16
case sheet0d_double
buf 0 snap 0x104 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 32 32
case sheet0d_half
buf 0 snap 0x104 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 8 8
case sheet35_double
buf 0 snap 0x2bc *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 58 48
case sheet35_shrink
buf 0 snap 0x2bc *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 15 12
case sheet35_wide_short
buf 0 snap 0x2bc *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 40 17
case sheet37_narrow_tall
buf 0 snap 0x1e4 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xe2]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 10 30
case sheet3b_same_size
buf 0 snap 0x1e4 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xf2]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 24 20
case sheet40_triple
buf 0 snap 0xac *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x106]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 63 24
case sheet12_shrink
buf 0 snap 0x90 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x4e]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 9 7
case sheet17_one_column
buf 0 snap 0x9 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x62]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 4 10
case sheet0a_pitch_0x1c8
buf 0 snap 0x34 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x2e]
buf 1 snap 0x2400 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x1C8 12 8
case portrait7d_double
buf 0 snap 0x2b *data_fd2_resource_portrait_sheet_ptr+[*data_fd2_resource_portrait_sheet_ptr+0x1fa]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 12 26
case portrait7d_shrink
buf 0 snap 0x2b *data_fd2_resource_portrait_sheet_ptr+[*data_fd2_resource_portrait_sheet_ptr+0x1fa]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 2 6
case portrait7d_wide
buf 0 snap 0x2b *data_fd2_resource_portrait_sheet_ptr+[*data_fd2_resource_portrait_sheet_ptr+0x1fa]
buf 1 snap 0x3C00 *data_fd2_graphics_work_area_ptr
call fd2_blit_sprite_scaled_with_skip buf0 buf1 0x140 7 20
```
