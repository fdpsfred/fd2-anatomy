# 城鎮選單四個選項收回與展開的逐次呼叫計數

從補拍快照 `snap/town_shop_menu.md`（CH02 城鎮武器店，買、賣、裝備、贈送四個選項排成一列，遊戲在 `fd2_town_facility_menu_input_loop` 等鍵）先後呼叫 `fd2_animate_town_menu_options_spread(1)` 與 `(0)`（`src/anim/aniui.c`，0x2D669）。參數 1 是選單結束後 `fd2_run_town_shop_menu` 的下一步，把四個選項收回中央：`fd2_town_facility_menu_input_loop` 返回到 0x2E4CA 後，不論選了選項或取消，都執行 0x2E4DC 的 `PUSH 0x1`、0x2E4DE 的 `CALL 0x2D669`。參數 0 是原版進選單迴圈之前的呼叫（0x2E4BB 的 `PUSH 0x0`、0x2E4BD 的 `CALL 0x2D669`），把四個選項由中央向左右展開；它走另一條除數路徑（0x2D75F-0x2D76A），結束時不再拷一次畫面（0x2D791）。它的底圖取自目前的畫面，而畫面的內容不影響執行的指令，所以可以接在收回之後呼叫。兩次呼叫合起來，函式中取決於參數的兩個分支（0x2D75D、0x2D791）兩個方向都走到。

函式把目前的畫面存進一塊新配置的緩衝區，並在這份備份上把選項所在的長條（104 × 20）塗成單色，蓋掉畫面上原有的選項。接著畫 4 格，每一格從備份開始，從選單圖集（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）畫四個選項，再把整個畫面拷到 VGA；選項的水平位移取自 `data_fd2_ui_town_menu_option_x_offset_table_a`（-39、-13、13、39），展開時依序除以 4、3、2、1，收回時依序除以 1、2、3、4，垂直位置不變。收回時最後再把沒有選項的備份拷到畫面。格與格之間沒有任何等待，動畫的長度就是執行這些指令的時間；函式也沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_town_menu_options_spread(open_or_close)` | 參數值 | 參數決定每格水平位移的除數（0x2D758-0x2D76A、0x2D784-0x2D78A）與最後是否再拷一次畫面（0x2D78C-0x2D7A1）。畫選項的指令數取決於圖的尺寸與透明像素（0x4EA15-0x4EA27），兩邊的圖集都是 FDOTHER.DAT 第 12 筆。`malloc` 的路徑取決於堆積中的空閒區塊（0x3D291-0x3D2C0）；推論兩邊相同，因為兩邊以相同的按鍵走到這裡，配置與釋放的順序相同 |

```timing
snapshot tests/timing/snap/town_shop_menu.md
call fd2_animate_town_menu_options_spread 1
call fd2_animate_town_menu_options_spread 0
track fd2_animate_town_menu_options_spread arg0:v
```
