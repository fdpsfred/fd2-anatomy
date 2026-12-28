# 金額增加動畫的逐次呼叫計數

`fd2_animate_money_increment(delta)`（`src/anim/aniui.c`，原版 0x2D3FF）是時序敏感的一般 C 函式：賣出道具時把 `delta` 加到隊伍金錢，再把畫面上的 8 位數字捲到新的金額。每一輪讓所有與目標不同的位數各前進 1，共 9 個畫格；每個畫格對每個變動中的位數呼叫 `fd2_blit_money_digit_sprite` 直接寫 VGA（0x2D4DC），之後只等 `delay(10)`（0x2D49C），所以本函式與它呼叫的函式執行的指令直接加進畫格長度。

驅動：從補拍快照 `snap/town_shop_menu.md`（武器店選單，金額已畫在畫面上、選單圖集已載入）直接呼叫，每次先以 `set` 寫入加總前的金額（`data_fd2_shared_party_total_gold`，0x2D40F 讀、0x2D43A 加上 `delta`、0x2D440 再讀）。唯一的呼叫者 `fd2_run_sell_item_menu` 傳的是道具的賣價（0x2F856），也就是道具表價格的四分之三、捨去小數（0x2F7BE-0x2F7D6）。

下表的前三個 `delta` 是遊戲中有道具的賣價；後兩個遊戲不會傳入（沒有道具的賣價是 6789，最高的賣價是 45000），用來走到位數繞回 0 之後繼續捲動與捲滿 9 輪的情形。

| 金額 | `delta` | 涵蓋的路徑 |
| --- | --- | --- |
| 1234 | 0 | 全部位數相同，不進畫格迴圈（0x2D490-0x2D492） |
| 1000 | 75 | 兩個位數變動，步數不同（7 與 5），先到的位數停下（0x2D485、0x2D4BD） |
| 99 | 1 | 兩個位數由 9 繞回 0（0x2D4FB-0x2D500），百位推進一次 |
| 12345 | 6789 | 進位跨越多個位數，加總後 19134，部分位數繞回 0 之後繼續捲動 |
| 0 | 90000 | 只有一個位數變動，由 0 推進到 9 |

替身與指紋：

| 函式 | 處理 | 理由 |
| --- | --- | --- |
| `delay` | `marker` | CRT 的 `delay` 反覆以 INT 21h 讀 DOS 時間忙等（0x3DCFB-0x3DD02），模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_animate_money_increment(delta)` | 指紋取 `delta` 的值與入口時的金額 | 兩者決定加總前後的 8 位數字（0x2D40F-0x2D464），本函式的分支除了固定次數的迴圈，都只看這些數字與由它們得出的捲動畫格和是否全部相同（0x2D485、0x2D492、0x2D4BD、0x2D4F0、0x2D4FE、0x2D509） |

`sprintf`、`fd2_blit_money_digit_sprite` 與其中的 `memmove` 照常執行並計入。

```timing
snapshot tests/timing/snap/town_shop_menu.md
marker delay
set data_fd2_shared_party_total_gold 0xD2 0x04 0x00 0x00    # 1234
call fd2_animate_money_increment 0
set data_fd2_shared_party_total_gold 0xE8 0x03 0x00 0x00    # 1000
call fd2_animate_money_increment 75
set data_fd2_shared_party_total_gold 0x63 0x00 0x00 0x00    # 99
call fd2_animate_money_increment 1
set data_fd2_shared_party_total_gold 0x39 0x30 0x00 0x00    # 12345
call fd2_animate_money_increment 6789
set data_fd2_shared_party_total_gold 0x00 0x00 0x00 0x00    # 0
call fd2_animate_money_increment 90000
track fd2_animate_money_increment arg0:v mem:data_fd2_shared_party_total_gold+0:4
```
