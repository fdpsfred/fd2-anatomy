# 部隊總覽下方窄條步進的逐次呼叫計數

`fd2_slide_panel_step_bottom_small(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B14B）把部隊總覽下方窄條逐列複製到工作區，是時序敏感的一般 C 函式：滑入與滑出的每一格各呼叫一次（0x1B2C8、0x1B3C9），格與格之間沒有等待。執行的指令只取決於畫格索引 `frame_idx`：它決定畫不畫（0x1B166-0x1B169）、目的列（0x1B16F-0x1B18A）、要不要改列數（0x1B190-0x1B19E）；每列固定以 `memmove` 複製 0x3F byte（0x1B1BE）。

從 CH01 待命快照直接呼叫，來源是測試緩衝區（列距 0x140），目的是遊戲的工作區 `data_fd2_graphics_work_area_ptr`（0x1B1C1）。`frame_idx` 走遍呼叫者會傳的全部 12 個值（0～0xB，0x1B2E9、0x1B3EA）：0～7 不畫；8 的目的列 0xBC 超出下緣，列數成為負值，一列也不複製；9～0xB 各複製 15 列。另加呼叫者不會傳的 0xC 與 0xD，走到位移為 0 與大於 0xC 的分支（0x1B174）。

`memmove` 在來源等於目的時不複製、來源在目的之前而且區段重疊時改由尾端往前複製（0x373D2-0x373DD）。遊戲中來源是另外配置的面板緩衝區，與工作區不重疊；這裡的兩塊也不重疊，路徑相同。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_bottom_small` | `frame_idx` 的值 | 分支與列數只由它算出（0x1B166-0x1B19E、0x1B1DE）；來源位址只當成複製的位址，像素由 `REP MOVSD`、`REP MOVSB` 原樣搬移，不影響指令與重複次數，不列入 |

```timing
snapshots idle 1
call fd2_slide_panel_step_bottom_small buf1 0
call fd2_slide_panel_step_bottom_small buf1 1
call fd2_slide_panel_step_bottom_small buf1 2
call fd2_slide_panel_step_bottom_small buf1 3
call fd2_slide_panel_step_bottom_small buf1 4
call fd2_slide_panel_step_bottom_small buf1 5
call fd2_slide_panel_step_bottom_small buf1 6
call fd2_slide_panel_step_bottom_small buf1 7
call fd2_slide_panel_step_bottom_small buf1 8
call fd2_slide_panel_step_bottom_small buf1 9
call fd2_slide_panel_step_bottom_small buf1 0xA
call fd2_slide_panel_step_bottom_small buf1 0xB
call fd2_slide_panel_step_bottom_small buf1 0xC
call fd2_slide_panel_step_bottom_small buf1 0xD
track fd2_slide_panel_step_bottom_small arg0:x arg1:v
```
