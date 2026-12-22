# 金額數字捲動格的逐次呼叫計數

`fd2_blit_money_digit_sprite(dst_buf, dst_stride, sprite_idx)`（`src/gfx/blitspr.c`，原版 0x2D620）是時序敏感的一般 C 函式：`fd2_animate_money_increment` 與 `fd2_animate_money_decrement` 在金額變動動畫的每個畫格，對每個變動中的位數呼叫一次，之後才 `delay(10)`，畫格長度含這次複製。

驅動：從補拍快照 `snap/town_shop_menu.md`（商店選單，選單圖集已載入，函式讀的 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 不是 0）直接呼叫。目的位址是測試緩衝區，列距 320（兩個呼叫者傳的 `SCREEN_PITCH`）；`sprite_idx` 取數字條的第一列（0）、數字 0 捲動中的一列（1）、中段（數字 4 的最後一格 44）與兩個呼叫者會傳的最大值（`fd2_animate_money_decrement` 是 9 × 9 + 9 − 1 = 89，0x2D5E7-0x2D5F5；`fd2_animate_money_increment` 是 9 × 9 + 9 = 90，0x2D4BF-0x2D4CB，複製數字條的第 90～98 列；數字條共 99 列）。另以列距 1 呼叫一次。

函式呼叫的 `memmove`（C 程式庫）照常執行並計入：每次呼叫複製 9 列、每列 6 bytes，來源在圖集、目的在測試緩衝區，兩邊的 `memmove` 是同一份程式庫的程式碼。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst_buf` | 不列入 | 只當 `memmove` 的目的位址（0x2D650）並逐列加上列距（0x2D659），本函式沒有分支看它；`memmove` 依來源與目的的先後選方向，見下 |
| `dst_stride` | 值 | 每列加到目的位址（0x2D659），沒有分支看它 |
| `sprite_idx` | 值 | 乘以 6 加到來源位址（0x2D642-0x2D647），沒有分支看它 |

不列入的輸入：

- 圖集的位址與其中數字條的位移（0x2D636-0x2D63F）：只算進來源位址。本函式唯一的分支是列數迴圈（0x2D65F 的 `CMP ESI,9`），固定 9 次。
- `memmove` 的方向：測試緩衝區在 RAM 之後，位址高於兩邊的圖集，來源與目的相距遠大於 6 bytes，兩邊走同一條路徑。

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshot tests/timing/snap/town_shop_menu.md
call fd2_blit_money_digit_sprite buf0 320 0
call fd2_blit_money_digit_sprite buf0 320 1
call fd2_blit_money_digit_sprite buf0 320 44
call fd2_blit_money_digit_sprite buf0 320 89
call fd2_blit_money_digit_sprite buf0 320 90
call fd2_blit_money_digit_sprite buf0 1 0
track fd2_blit_money_digit_sprite arg0:x arg1:v arg2:v
```

結果：兩邊各 6 次呼叫、6 種共同指紋，計數全部相等；每次呼叫 375 條指令（含 `__CHK` 與 9 次 `memmove`）、字串重複 27 次。
