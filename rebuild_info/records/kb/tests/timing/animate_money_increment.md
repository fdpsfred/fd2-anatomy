# tests/timing/animate_money_increment.md

判斷者：agent
commit：fa61ecce4

## L3-3 1:3b58de59401f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/anim/aniui.c`、原版 0x2D3FF，有一個參數 `delta`；是編譯器產生的時序敏感 C 函式 | src src/anim/aniui.c:160-220 fd2_animate_money_increment；ghidra 0x2D3FF-0x2D515 fd2_animate_money_increment | 保留 | |
| 賣出道具時把 `delta` 加到隊伍金錢，再捲動 8 位數字 | ghidra 0x2F851-0x2F86F fd2_run_sell_item_menu；ghidra 0x2D436-0x2D43A, 0x2D461 fd2_animate_money_increment | 修改 | 原寫「賣出道具後」；動畫播完才從身上移除道具（0x2F866），改成「時」 |
| 每一輪讓不同的位數各前進 1，共 9 個畫格 | ghidra 0x2D466-0x2D48E, 0x2D4A7, 0x2D4E4-0x2D500 fd2_animate_money_increment | 修改 | 原文沒有說明一輪有幾個畫格，下面表格的「步數」因此看不懂，補上 |
| 每個畫格對變動中的位數呼叫畫數字的函式直接寫 VGA，之後只等 `delay(10)`，指令直接加進畫格長度 | ghidra 0x2D4B6-0x2D4DC, 0x2D49C-0x2D49E fd2_animate_money_increment；ghidra 0x2D64D-0x2D662 fd2_blit_money_digit_sprite；ghidra 0x3DCD8-0x3DD02 | 修改 | 原寫只有「本函式自己的指令」加進畫格長度；畫數字的函式也一樣，它執行時沒有等待 |

## L5-7 2:2069b6dcf1da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照停在武器店選單，金額已畫在畫面上、選單圖集已載入 | ghidra 0x2E39A-0x2E3A7, 0x2E405-0x2E419, 0x2E4C5 fd2_run_town_shop_menu；repo tests/timing/snap/town_shop_menu.md；run 讀原版的這張快照：圖集指標是 0x26C018，數字條的寬高是 6 與 99 | 保留 | |
| 金額在 0x2D40F 讀、0x2D43A 加上 `delta`、0x2D440 再讀 | ghidra 0x2D40F, 0x2D43A, 0x2D440 fd2_animate_money_increment；ghidra 0x53BF3 data_fd2_shared_party_total_gold | 保留 | |
| 唯一的呼叫者傳道具的賣價，是價格的四分之三、捨去小數 | ghidra 0x2F7BE-0x2F7D6, 0x2F856-0x2F85C fd2_run_sell_item_menu；src src/ui_menu/shop.c:586-587,606 fd2_run_sell_item_menu | 修改 | 補上賣價的算法，下一句要用到；交叉引用只有這一個呼叫 |
| 前三個 `delta` 有道具的賣價相同；6789 沒有，最高的賣價是 45000 | data FD2.LE+0x517F5；data FD2.LE+0x5211B；run 自寫腳本對道具表 215 筆的價格乘 3 除以 4：0 有多筆（如 0x4C）、75 是 0x2C、0xCD、0xD0，1 是 0x0B、0x1D 等，沒有 6789，最大是 0x65 的 45000 | 修改 | 原文沒有寫明後兩個值是遊戲不會傳入的；`_index.md` 要求刻意取這種值時要寫明，補上 |
| 後兩個值走到繞回 0 之後繼續捲動與捲滿 9 輪的情形 | ghidra 0x2D4F2-0x2D500 fd2_animate_money_increment；run 以 Unicorn 對原版快照執行：6789 那次四個位數各 7、8、9、9 輪，90000 那次一個位數 9 輪 | 修改 | 新增的說明，與上一列同一個原因 |

## L9-15 7:86b71fe7b090

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1234 加 0：不進畫格迴圈 | ghidra 0x2D490-0x2D492 fd2_animate_money_increment；run 以 Unicorn 對原版快照執行規格的五個驅動呼叫：0 個畫格、沒有畫數字 | 修改 | 位址補上條件跳躍 0x2D492 |
| 1000 加 75：兩個位數，7 與 5 步，先到的停下 | ghidra 0x2D485, 0x2D4BD fd2_animate_money_increment；run 同上：十位 7 輪、個位 5 輪，共 63 個畫格 | 修改 | 補上讓位數停下的兩個跳躍的位址 |
| 99 加 1：兩個位數由 9 繞回 0，百位推進一次 | ghidra 0x2D4F2-0x2D500 fd2_animate_money_increment；run 同上：三個位數各 1 輪 | 保留 | |
| 12345 加 6789：加總後 19134，部分位數繞回 0 後繼續捲動 | ghidra 0x2D4F2-0x2D500 fd2_animate_money_increment；run 同上：加總後 19134，千、百、十、個位各 7、8、9、9 輪，後三個經過 0 | 保留 | |
| 0 加 90000：一個位數由 0 推進到 9 | run 同上：只有萬位，9 輪 | 保留 | |

## L17-24 6:acafd576670e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 讀 DOS 時間忙等，只等待，所以設成 `marker` | ghidra 0x375B2 delay；ghidra 0x3DCCD-0x3DD07；repo tools/timing/spec.md | 修改 | 補上「反覆」與位址；它呼叫 INT 21h 固定的次數，不寫任何全域 |
| 指紋取 `delta` 與入口時的金額，兩者決定 8 位數字 | ghidra 0x2D40F-0x2D464 fd2_animate_money_increment | 保留 | |
| 本函式的分支只看這些數字與由它們得出的值 | ghidra 0x2D485, 0x2D492, 0x2D4BD, 0x2D4F0, 0x2D4FE, 0x2D509 fd2_animate_money_increment | 修改 | 原來只列四處，漏了看「是否全部相同」的 0x2D492 與 0x2D509；其餘的條件跳躍都是固定次數的迴圈，一併寫明 |
| `sprintf`、畫數字的函式與 `memmove` 照常執行並計入 | ghidra 0x2D41F, 0x2D450, 0x2D4DC fd2_animate_money_increment；ghidra 0x2D651 fd2_blit_money_digit_sprite；run `tools/timing/timing.py` 的 `parse_spec`：替身只有 `delay` | 保留 | |

## L26-40 15:394333dfb080

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、`marker`、五組 `set` 與 `call`、`track` 與正文相同（L27～39） | repo tests/timing/snap/town_shop_menu.md；repo tools/timing/spec.md；run `parse_spec` 讀出 5 組寫入與呼叫，金額是 1234、1000、99、12345、0；run 以 Unicorn 對原版快照執行：本函式的每條指令都執行到，每個條件跳躍的兩個方向都走過 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：兩邊各 5 次呼叫、5 種共同指紋、計數全部相等，合計 210129 條指令、字串重複 13851 次 | repo tools/timing/output.md；run 以 Unicorn 對原版快照執行五個驅動呼叫：原版合計正是 210129 與 13851 | 刪除 | 數字沒有錯，但比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄 |
