# 狀態畫面左上面板的逐次呼叫計數

`fd2_paint_status_panel_layer_left(x_offset, dst_workspace, src_buffer)`（`src/gfx/rndstat.c`，原版 0x182AD）把狀態畫面左上面板從來源畫面逐列以 `memmove` 複製到工作緩衝區，左緣放在第 `x_offset` 欄，超出畫面左邊的部分不畫。它是時序敏感的一般 C 函式：`fd2_open_char_status_screen` 換下方面板的兩個迴圈（0x17B61、0x17C8C）與 `fd2_render_status_screen_slide_frame`（0x18452；狀態畫面、法術選單與出戰編成畫面的滑入、滑出）每個畫格都呼叫它。畫格之間沒有等待，動畫長度由每格的繪製耗時決定，這個函式的複製是其中一部分。

驅動：從 CH01 的待命計時快照直接呼叫。函式本身不讀任何全域（`__CHK` 只讀堆疊檢查用的兩個），輸入只有 3 個堆疊參數，所以一張快照就夠；來源與目的放在測試緩衝區，各當成一塊列距 320 的畫面。呼叫的位移：

- 呼叫者實際傳的六種：停住的 5（0x17B5F、0x17BDF、0x17C8A、0x18450，以及畫格 6 算出的 5），與畫格 7～11 的 -11、-27、-43、-59、-75（0x18439-0x18448：5 - (畫格 × 0x10 - 0x60)）。
- 0x182C8 `JGE` 的兩側：0 與 -1。
- -86：每列長度正好是 0。呼叫者不會傳這個值，這裡用來涵蓋邊界。更小的值讓長度繞成很大的無號數，也沒有呼叫者會傳，不列入。
- 來源的位址比目的低（緩衝區對調）的 5 與 -11：`memmove` 每列多走判斷是否重疊的三條指令（0x373D8-0x373DD）。遊戲中兩塊都是 `malloc` 配置的，先後由 heap 決定。

函式呼叫的 `memmove`（C 程式庫，原版 0x373C4）照常執行並計入，兩邊的程式碼逐 byte 相同。遊戲中來源與目的是兩塊各自配置的緩衝區，不會相同也不會重疊，所以 `memmove` 不複製（0x373D4）與倒著複製（0x373DF-0x373FC）的路徑沒有走到；本函式的每一條指令都有走到。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `x_offset` | 值 | 0x182C6-0x182C8 的分支看它的正負，負值另外決定每列的長度（0x182CA），也就是 `memmove` 的 `MOVSD` 與 `MOVSB` 次數（0x37406-0x3740F） |
| `dst_workspace`、`src_buffer` | 位址記號 | 本函式沒有分支看它們；`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD） |

列數固定 86（0x18308），不需要列入。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1
call fd2_paint_status_panel_layer_left 5 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFF5 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFE5 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFD5 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFC5 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFB5 buf0 buf1
call fd2_paint_status_panel_layer_left 0 buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFFF buf0 buf1
call fd2_paint_status_panel_layer_left 0xFFFFFFAA buf0 buf1
call fd2_paint_status_panel_layer_left 5 buf1 buf0
call fd2_paint_status_panel_layer_left 0xFFFFFFF5 buf1 buf0
track fd2_paint_status_panel_layer_left arg0:v arg1:a arg2:a
```

結果：兩邊各 11 次呼叫、11 種共同指紋，計數全部相等（合計 43459 條指令，含 `memmove`；字串重複 15222 次）。
