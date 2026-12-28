# 狀態畫面下方面板步進的逐次呼叫計數

`fd2_slide_panel_up_partial_step(y_offset, dst_workspace, src_buffer)`（`src/anim/aniwalk.c`，原版 0x1839B）把狀態畫面的下方面板逐列複製進合成中的畫面，頂列放在第 `y_offset` 列，超出畫面底部的列不畫。它是時序敏感的一般 C 函式：`fd2_open_char_status_screen` 換下方面板的兩個迴圈（0x17B94、0x17CBF）每格都呼叫它，`fd2_render_status_screen_slide_frame`（0x184A2；狀態畫面、法術選單與出戰編成畫面的滑入、滑出）在畫格 0～5 呼叫它，格與格之間沒有等待。執行的指令取決於頂列 `y_offset`：它決定要不要裁切與複製的列數（0x183A8-0x183C0），每列固定以 `memmove` 複製 0x136 byte（0x183C6）。

從 CH01 待命快照直接呼叫，來源是快照中 0xA0000 的畫面，目的是測試緩衝區（都是列距 0x140）。`y_offset` 走遍呼叫者會傳的全部 7 個值：畫格乘 0x10 加 0x5E，`fd2_render_status_screen_slide_frame` 用到畫格 0～5（0x1848F-0x1849E），`fd2_open_char_status_screen` 的兩個迴圈是畫格 0～6（0x17B8B-0x17BB8、0x17C5E-0x17CE2）。0x5E 時 0x5E + 0x66 小於 0xC8，不裁切、複製 102 列；0x6E～0xBE 依序裁切成 90、74、58、42、26、10 列。函式的每一條指令都有走到。0xC8 以上的值一列都不複製，沒有呼叫者傳入，不放進規格。

`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD）。規格中來源的位址比目的低而且不重疊，每列都經 0x373D8-0x373DD 的三條判斷再往前複製。遊戲中來源與目的是 `malloc` 分開配置的緩衝區，也都是往前複製，但先後由 heap 決定；來源較高時由 0x373D6 直接跳過去，每列少這三條，這條路徑由 [`render_status_screen_slide_frame.md`](render_status_screen_slide_frame.md) 涵蓋。兩塊不會相同也不會重疊，所以不複製（0x373D4）與倒著複製（0x373DF-0x373FC）的路徑沒有走到。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_up_partial_step` | `y_offset` 的值 | 列數只由它算出（0x183A8-0x183C0）。兩個緩衝區位址只用來算複製的位址，會影響 `memmove` 選的路徑，但規格的每次呼叫、兩邊都用同樣的兩個位址，所以不列入；像素由 `REP MOVSD`、`REP MOVSB` 原樣搬移，不影響指令與重複次數 |

```timing
snapshots idle 1
call fd2_slide_panel_up_partial_step 0x5E buf1 0xA0000
call fd2_slide_panel_up_partial_step 0x6E buf1 0xA0000
call fd2_slide_panel_up_partial_step 0x7E buf1 0xA0000
call fd2_slide_panel_up_partial_step 0x8E buf1 0xA0000
call fd2_slide_panel_up_partial_step 0x9E buf1 0xA0000
call fd2_slide_panel_up_partial_step 0xAE buf1 0xA0000
call fd2_slide_panel_up_partial_step 0xBE buf1 0xA0000
track fd2_slide_panel_up_partial_step arg0:v arg1:x arg2:x
```
