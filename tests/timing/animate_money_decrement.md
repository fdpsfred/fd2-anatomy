# 金額減少動畫的逐次呼叫計數

`fd2_animate_money_decrement(delta)`（`src/anim/aniui.c`，原版 0x2D516）是時序敏感的一般 C 函式：購買道具或付復活費用後從隊伍金錢扣掉 `delta`，再把畫面上的 8 位數字捲到新的金額。每個畫格對每個變動中的位數呼叫 `fd2_blit_money_digit_sprite` 直接寫 VGA（0x2D605），之後只等 `delay(10)`（0x2D5C4），本函式自己的指令直接加進畫格長度。

驅動：從補拍快照 `snap/town_shop_menu.md`（武器店選單，金額已畫在畫面上、選單圖集已載入）直接呼叫，每次先以 `set` 寫入扣款前的金額（`data_fd2_shared_party_total_gold`，0x2D526 讀、0x2D551 減去 `delta`、0x2D557 再讀）。兩個呼叫者 `fd2_run_buy_item_menu`（0x2F4B1）與 `fd2_run_revive_menu_main`（0x30F94）傳的是價格，而且先比較過金額，所以 `delta` 不大於金額。

| 金額 | `delta` | 涵蓋的路徑 |
| --- | --- | --- |
| 1234 | 0 | 全部位數相同，不進畫格迴圈（0x2D5BE） |
| 1000 | 75 | 四個位數變動，步數不同（1、1、8、5），先到的位數停下 |
| 100 | 1 | 兩個位數由 0 繞回 9（0x2D5AE-0x2D5B5），百位後退一次 |
| 19134 | 6789 | 借位跨越多個位數，扣款後 12345，部分位數繞回 9 之後繼續捲動 |
| 90000 | 90000 | 金額扣到 0，一個位數後退 9 次，步數最多 |

替身與指紋：

| 函式 | 處理 | 理由 |
| --- | --- | --- |
| `delay` | `marker` | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_animate_money_decrement(delta)` | 指紋取 `delta` 的值與入口時的金額 | 兩者決定扣款前後的 8 位數字（0x2D526-0x2D57B），所有分支都只看這些數字與由它們得出的剩餘畫格數（0x2D59C、0x2D5B3、0x2D5E5） |

`sprintf`、`fd2_blit_money_digit_sprite` 與其中的 `memmove` 照常執行並計入。原版以 0x2D61B 的 `JMP` 共用 `fd2_animate_money_increment` 的結尾（0x2D50F）；兩個函式在 src/ 同一個檔，重建版由編譯器合併成同樣的形式。

```timing
snapshot tests/timing/snap/town_shop_menu.md
marker delay
set data_fd2_shared_party_total_gold 0xD2 0x04 0x00 0x00    # 1234
call fd2_animate_money_decrement 0
set data_fd2_shared_party_total_gold 0xE8 0x03 0x00 0x00    # 1000
call fd2_animate_money_decrement 75
set data_fd2_shared_party_total_gold 0x64 0x00 0x00 0x00    # 100
call fd2_animate_money_decrement 1
set data_fd2_shared_party_total_gold 0xBE 0x4A 0x00 0x00    # 19134
call fd2_animate_money_decrement 6789
set data_fd2_shared_party_total_gold 0x90 0x5F 0x01 0x00    # 90000
call fd2_animate_money_decrement 90000
track fd2_animate_money_decrement arg0:v mem:data_fd2_shared_party_total_gold+0:4
```

結果：兩邊各 5 次呼叫、5 種共同指紋，計數全部相等；五次呼叫合計 219957 條指令（含 `sprintf`、畫數字與其中的 `memmove`）、字串重複 14580 次。
