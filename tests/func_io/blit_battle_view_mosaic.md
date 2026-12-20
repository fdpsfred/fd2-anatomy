# 戰場視窗馬賽克

`fd2_blit_battle_view_mosaic`（`src/gfx/blitspr.c`）把 320 寬來源圖的戰場視窗（+0x504 起 0xC0 列 × 0x138 欄）畫到 320 寬的目的緩衝區，成為 block_size × block_size 的馬賽克：每個來源像素水平與垂直各重複 block_size 次，視窗以外不寫。輸入與 `tests/timing/blit_battle_view_mosaic.md` 相同：CH02 待命快照中的工作區（`data_fd2_graphics_work_area_ptr`）當來源，是遊戲中兩個呼叫者傳的那個緩衝區；block_size 是兩個呼叫者會傳的全部 17 個值（1～0x11）。

- 緩衝區 0 是來源，從快照的工作區開頭複製 0xFA00 bytes（`SCREEN_SIZE`，呼叫者把畫面複本放在工作區開頭的大小）。函式只讀它；讀到的最後一個 byte 在 block_size 1 時是 0x504 + 0xBF × 0x140 + 0x137 = 0xF4FB，在範圍內。
- 緩衝區 1 是目的，函式只寫、不讀（寫入只有 0x4E83D `STOSB`），所以清零；兩個呼叫者也是把清零的畫格交給它（`memset` 後呼叫）。視窗外的邊框必須維持 0。
- block_size 1 是逐像素複製；2～0x10 讓兩個 byte 計數器（0x4E83E `DEC DL`、0x4E84C `DEC DH`）在列中與列間都走歸 0 與不歸 0 兩條路徑；0x11 是最大的方塊，視窗寬高不被它整除，最後一塊不完整。

函式以 PUSHAD／POPAD 包住本體、沒有回傳值；C 版結束時留在 EAX 的值不同，所以 `returns void`。

```funcio
snapshot idle 2
returns fd2_blit_battle_view_mosaic void
case block_0x1
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x1 buf1 buf0
case block_0x2
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x2 buf1 buf0
case block_0x3
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x3 buf1 buf0
case block_0x4
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x4 buf1 buf0
case block_0x5
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x5 buf1 buf0
case block_0x6
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x6 buf1 buf0
case block_0x7
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x7 buf1 buf0
case block_0x8
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x8 buf1 buf0
case block_0x9
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x9 buf1 buf0
case block_0xa
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xa buf1 buf0
case block_0xb
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xb buf1 buf0
case block_0xc
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xc buf1 buf0
case block_0xd
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xd buf1 buf0
case block_0xe
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xe buf1 buf0
case block_0xf
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0xf buf1 buf0
case block_0x10
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x10 buf1 buf0
case block_0x11
buf 0 snap 0xFA00 *data_fd2_graphics_work_area_ptr
buf 1 zero
call fd2_blit_battle_view_mosaic 0x11 buf1 buf0
```
