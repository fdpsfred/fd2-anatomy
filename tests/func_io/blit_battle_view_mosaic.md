# 戰場視窗馬賽克

`fd2_blit_battle_view_mosaic(block_size, dst_buf, src_buf)`（0x4E809，`src/gfx/blitspr.c`）把 320 寬來源圖的戰場視窗（+0x504 起 0xC0 列 × 0x138 欄）畫到 320 寬的目的緩衝區，成為 block_size × block_size 的馬賽克：視窗從左上角起每 block_size × block_size 個像素一塊，整塊都填來源中該塊左上角的像素，視窗以外不寫。

輸入與 [`tests/timing/blit_battle_view_mosaic.md`](../timing/blit_battle_view_mosaic.md) 相同。block_size 是兩個呼叫者會傳的全部 17 個值：`fd2_animate_phase_banner_slide_in`（呼叫點 0x1F26C）傳 1～0x10，`fd2_animate_phase_banner_slide_out`（呼叫點 0x1F34E）傳 0x11～1。來源取 CH02 待命快照的工作區（`data_fd2_graphics_work_area_ptr`），就是兩個呼叫者傳的那個緩衝區。遊戲呼叫時，工作區開頭放的是 320 寬的畫面複本；待命快照中則是列距 0x1C8 的戰場畫面，當成 320 寬的圖讀時圖案是錯開的。像素值只被搬移、不影響路徑，所以不影響比對。

- 緩衝區 0 是來源，從快照的工作區開頭複製 0xFA00 bytes（`SCREEN_SIZE`，呼叫者放在工作區開頭的畫面複本的大小）。函式只讀它；讀得最遠的是 block_size 1，最後一個 byte 在 0x504 + 0xBF × 0x140 + 0x137 = 0xF4FB，在範圍內。
- 緩衝區 1 是目的，函式只寫、不讀（寫入只有 0x4E83D `STOSB`），所以清零。呼叫者也是先把畫格清零（0x1F255、0x1F334 呼叫 `memset`）再畫第一格，之後各格重複使用同一個畫格。視窗外的邊框必須維持 0。
- block_size 1 是逐像素複製。2 以上，兩個 byte 計數器（0x4E83E `DEC DL`、0x4E84C `DEC DH`）在列中與列間都走歸 0 與不歸 0 兩條路徑。視窗的寬或高不被 block_size 整除時，最右一欄或最下一列的方塊不完整；最大的 0x11 在兩個方向都是這種情形。
- 畫出來的視窗中約六到七成的像素值是 0，與清零的底相同，漏寫這些像素看不出來；每個案例都有約三成以上的像素不是 0，最右一欄與最下一列也都有不是 0 的像素。

函式沒有回傳值，所以寫 `returns void`：原版以 PUSHAD／POPAD 包住本體，EAX 保留呼叫前的值；C 版結束時 EAX 留下什麼由編譯器決定。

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
