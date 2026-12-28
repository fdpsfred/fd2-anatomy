# 金額數字捲動格的逐次呼叫計數

`fd2_blit_money_digit_sprite(dst_buf, dst_stride, sprite_idx)`（`src/gfx/blitspr.c`，原版 0x2D620）從選單圖集的數字條複製一格數字，寬 6 byte、高 9 列；`sprite_idx` 是數字條中開始複製的那一列。它是時序敏感的一般 C 函式：`fd2_animate_money_increment` 與 `fd2_animate_money_decrement` 在金額變動動畫的每個畫格，對每個變動中的位數呼叫它一次（0x2D4DC、0x2D605），全部畫完才呼叫 `delay(10)`，所以畫格長度包含這些複製。

驅動：從補拍快照 `snap/town_shop_menu.md`（武器店選單，選單圖集已載入，函式讀的 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 不是 0）直接呼叫七次。前六次的目的位址是測試緩衝區 0，最後一次是 VGA 畫面的 0xA7A90，也就是遊戲畫金額的起點（0x2D4D6、0x2D5FF）。列距除了第六次都是 320，與兩個呼叫者傳的 `SCREEN_PITCH` 相同；第六次的列距是 1，遊戲不會傳這個值，用來確認列距不影響指令數。

數字條共 99 列，由上而下是數字 0～9 與再一個 0，各 9 列。`sprite_idx` 取下列各值：

- 0：數字條的第一列，也是 `fd2_animate_money_decrement` 會傳的最小值。
- 1：數字 0 開始往 1 捲動的第一格，是 `fd2_animate_money_increment` 會傳的最小值。
- 44：數字條的中段，從數字 4 的最後一列開始。
- 89：`fd2_animate_money_decrement` 會傳的最大值，9 × 9 + 9 − 1（0x2D5E7-0x2D5F5）。
- 90：`fd2_animate_money_increment` 會傳的最大值，9 × 9 + 9（0x2D4BF-0x2D4CB），複製數字條的最後 9 列（從 0 起算的第 90～98 列）。

沒有不執行的函式：它只呼叫 `__CHK` 與 C 程式庫的 `memmove`（原版 0x373C4），都照常執行並計入。每次呼叫以 `memmove` 逐列複製 9 列、每列 6 byte；兩邊連結的 `memmove` 是同一份程式碼。目的是測試緩衝區的六次都是 375 條指令，目的是 VGA 畫面的一次是 348 條；字串重複都是 27 次（每列 1 次 `MOVSD` 與 2 次 `MOVSB`）。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst_buf` | 與佈局無關的位址 | 只當 `memmove` 的目的位址（0x2D650）並逐列加上列距（0x2D659），本函式沒有分支看它；`memmove` 依來源與目的的先後選路徑（見下），所以要分辨測試緩衝區與 VGA 畫面 |
| `dst_stride` | 值 | 每列加到目的位址（0x2D659），沒有分支看它；列入是為了分辨各個驅動呼叫 |
| `sprite_idx` | 值 | 乘以 6 加到來源位址（0x2D642-0x2D647），沒有分支看它；列入是為了分辨各個驅動呼叫 |

不列入的輸入：

- 圖集的位址與其中數字條的位移（0x2D636-0x2D63F）：只算進來源位址。本函式唯一的條件跳躍是列數迴圈（0x2D65F-0x2D662），固定 9 次。
- `memmove` 的路徑：來源是圖集，位址兩邊不同，但先後關係相同。測試緩衝區在 RAM 之後，位址高於兩邊的圖集，而且相距遠大於 6 byte，所以每列都先經過判斷是否重疊的三條指令（0x373D8-0x373DD），再往前複製；VGA 畫面的位址低於兩邊的圖集，`memmove` 跳過那三條指令（0x373D6），一次呼叫少 27 條。

這份規格沒有走到 `memmove` 不複製（0x373D4）與倒著複製（0x373DF-0x373FC）的路徑，本函式的來源與目的不會重疊。

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshot tests/timing/snap/town_shop_menu.md
call fd2_blit_money_digit_sprite buf0 320 0
call fd2_blit_money_digit_sprite buf0 320 1
call fd2_blit_money_digit_sprite buf0 320 44
call fd2_blit_money_digit_sprite buf0 320 89
call fd2_blit_money_digit_sprite buf0 320 90
call fd2_blit_money_digit_sprite buf0 1 0
call fd2_blit_money_digit_sprite 0xA7A90 320 44
track fd2_blit_money_digit_sprite arg0:a arg1:v arg2:v
```
