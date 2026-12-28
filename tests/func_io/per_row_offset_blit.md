# 動畫背景逐列位移複製

`fd2_blit_buffer_with_per_row_offset`（`src/gfx/blitspr.c`，原版 0x4EB90）把章節靜態背景的戰場視窗範圍（0xC0 列、每列 0x138 bytes）複製到列距 0x140 的動畫背景緩衝區。第 r 列（從 0 起算）的來源起點，是標頭之後第 r 列的開頭再加上位移表 `data_fd2_graphics_shimmer_offset_table_16b` 中第（起始索引 + r）mod 16 項的值（0～4）。輸入取自 CH10 待命快照，都是遊戲的真實資料：唯一的呼叫者 `fd2_composite_battle_tile_map` 在這一章傳入的來源（0x11F70）與目的（0x11F6A）兩個緩衝區。

- 緩衝區 0 是來源：從快照複製 `data_fd2_graphics_map_bg_buffer_ptr` 指向的 0xFA04 bytes，即整個 FDOTHER.DAT 背景資源（4 byte 標頭加 0x140 × 0xC8 像素）。函式只讀它，最後一列最多讀到起點後 4 + 0xBF × 0x140 + 4 + 0x138 = 0xF000 bytes，不超過資源。
- 緩衝區 1 是目的：從快照複製 `data_fd2_graphics_animated_bg_buffer_ptr` 指向的 0xF000 bytes（0xC0 列 × 0x140）。函式只寫它，每列最後 8 bytes 不寫；底是快照原有的內容：每列前 0x138 bytes 是遊戲先前以這個函式畫好的背景，最後 8 bytes 遊戲從不寫入，內容與背景像素不同，所以多寫了這 8 bytes 或列距不對都看得出來。
- 起始索引取 0、1、7、15。函式只有一條路徑（每列一次 `REP MOVSD`，索引加到 16 就歸 0），起始索引只決定每列用哪一項位移、在哪一列之後歸 0：0 從頭走完整段循環，15 在第一列之後就歸 0，1 與 7 從中間開始。起始索引 16 以上不在遊戲中出現（呼叫者在 0x11F91-0x11F9A 讓它保持在 0～15），不放進規格。

函式沒有回傳值，所以寫 `returns void`：原版結束時留在 EAX 的是位移表的位址（0x4EBA8 載入），C 版的原型允許改變 EAX，不保證相同。函式不寫任何遊戲全域。

```funcio
snapshot idle 10
returns fd2_blit_buffer_with_per_row_offset void
case start_0
buf 0 snap 0xfa04 *data_fd2_graphics_map_bg_buffer_ptr
buf 1 snap 0xf000 *data_fd2_graphics_animated_bg_buffer_ptr
call fd2_blit_buffer_with_per_row_offset buf0 buf1 0
case start_1
buf 0 snap 0xfa04 *data_fd2_graphics_map_bg_buffer_ptr
buf 1 snap 0xf000 *data_fd2_graphics_animated_bg_buffer_ptr
call fd2_blit_buffer_with_per_row_offset buf0 buf1 1
case start_7
buf 0 snap 0xfa04 *data_fd2_graphics_map_bg_buffer_ptr
buf 1 snap 0xf000 *data_fd2_graphics_animated_bg_buffer_ptr
call fd2_blit_buffer_with_per_row_offset buf0 buf1 7
case start_15
buf 0 snap 0xfa04 *data_fd2_graphics_map_bg_buffer_ptr
buf 1 snap 0xf000 *data_fd2_graphics_animated_bg_buffer_ptr
call fd2_blit_buffer_with_per_row_offset buf0 buf1 15
```
