# 狀態畫面下方面板步進的逐次呼叫計數

`fd2_slide_panel_up_partial_step(y_offset, dst_workspace, src_buffer)`（`src/anim/aniwalk.c`，原版 0x1839B）把狀態畫面下方面板逐列複製進合成中的畫面，是時序敏感的一般 C 函式：狀態畫面的滑動每一格呼叫一次（0x17B94、0x17CBF、0x184A2），格與格之間沒有等待。執行的指令只取決於頂列 `y_offset`：它決定要不要裁切（0x183B1-0x183C0）與複製的列數（0x18401-0x18403），每列固定以 `memmove` 複製 0x136 byte（0x183C6）。

從 CH01 待命快照直接呼叫，來源是快照中 0xA0000 的畫面，目的是測試緩衝區（都是列距 0x140）。`y_offset` 走遍呼叫者會傳的全部 7 個值：畫格 0～6 乘 0x10 加 0x5E（0x1849B-0x1849E 是畫格 0～5，`fd2_open_char_status_screen` 的兩個迴圈是 0～6）。0x5E 時 0x5E + 0x66 小於 0xC8，不裁切、102 列；0x6E～0xBE 裁切成 90、74、58、42、26、10 列。超出畫面（0 列）的值沒有呼叫者傳入，不放進規格。

`memmove` 在來源等於目的時不複製、來源在目的之前而且區段重疊時改由尾端往前複製（0x373D2-0x373DD）。遊戲中來源與目的是兩塊分開配置的緩衝區，每列都走往前複製的路徑；這裡的兩個位址也不重疊，路徑相同。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_up_partial_step` | `y_offset` 的值 | 列數只由它算出（0x183A8-0x183C0）；兩個緩衝區位址只當成複製的位址，像素由 `REP MOVSD`、`REP MOVSB` 原樣搬移，不影響指令與重複次數，不列入 |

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
