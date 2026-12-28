# 狀態畫面滑動一格的逐次呼叫計數

`fd2_render_status_screen_slide_frame(frame_idx, workspace, src_buffer, bg_snapshot)`（`src/anim/aniwalk.c`，原版 0x18409）畫出狀態畫面滑入或滑出的一格：把背景複製到工作緩衝區，畫上三個面板在這一格的位置，再把整個畫面複製到 VGA。法術選單與出戰編成畫面也用它。它是時序敏感的一般 C 函式：8 個呼叫點（0x17D05、0x17EBD、0x1B981、0x1C0F0、0x1D0B1、0x1D0F4、0x319EE、0x31B55）都在逐畫格的迴圈內，格與格之間沒有等待，所以滑動的快慢由這個函式的執行時間決定。

驅動：從 CH01 的待命計時快照直接呼叫，工作緩衝區、面板來源與背景是三塊測試緩衝區。除了 `__CHK` 的堆疊檢查讀兩個全域（0x36CF2、0x36CFD），函式與它呼叫的函式都不讀全域，所以起始快照不影響路徑。畫格索引走遍呼叫者會傳的全部 12 個值 0～11（滑入時遞減，例如 0x17EA3；滑出時遞增，例如 0x1C0D9），三個面板的情形是：

- 左上面板：每格都畫。畫格 0～5 停在第 5 欄；6 起改由畫格索引算出欄位（0x1842F-0x18448），6 算出的仍是第 5 欄，7 起每格往左 16 欄。
- 右上面板：畫格 0～2 停在第 7 列；3～8 由畫格索引算出列（0x1845A-0x18478），3 算出的仍是第 7 列，4 起每格往上 16 列；9 起不畫（0x1847B-0x1847E）。
- 下方面板：畫格 0～5 才畫（0x1848F），畫格 0 在第 94 列，之後每格往下 16 列（0x18499-0x1849E）。

沒有不執行的函式：三個面板函式 `fd2_paint_status_panel_layer_left`、`fd2_paint_status_panel_layer_right`、`fd2_slide_panel_up_partial_step` 與 `memmove` 照常執行並計入。這個函式與三個面板函式的每一條指令都有走到。`memmove` 只走到來源位址比目的高的路徑（0x373D6 跳到 0x373FE）；遊戲中這幾塊緩衝區由 `malloc` 配置，先後由 heap 決定，來源較低時每次多走三條指令（0x373D8-0x373DD），這條路徑由 [`paint_status_panel_layer_left.md`](paint_status_panel_layer_left.md) 涵蓋。各塊緩衝區不會相同也不會重疊，所以不複製與倒著複製的路徑（0x373D4、0x373DF-0x373FC）不會用到。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_status_screen_slide_frame` | `frame_idx` 的值；三個緩衝區換成與佈局無關的位址 | 畫哪些面板、面板的位移，以及因而複製的列數與每列長度，只由畫格索引決定；`memmove` 依來源與目的的先後及是否重疊選擇路徑（0x373D2-0x373DD），兩邊的測試緩衝區在同一個位址；像素內容不影響指令數 |

```timing
snapshots idle 1
call fd2_render_status_screen_slide_frame 0 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 1 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 2 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 3 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 4 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 5 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 6 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 7 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 8 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 9 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 10 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 11 buf1 buf2 buf3
track fd2_render_status_screen_slide_frame arg0:v arg1:a arg2:a arg3:a
```
