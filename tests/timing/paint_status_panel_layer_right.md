# 右上狀態面板的逐次呼叫計數

`fd2_paint_status_panel_layer_right(y_offset, dst_workspace, src_buffer)`（`src/gfx/rndstat.c`，原版 0x18312）是時序敏感的一般 C 函式：角色狀態畫面滑入滑出的每個畫格都呼叫它，每列以 `memmove` 複製 0xDF byte，最多 0x56 列，畫格之間沒有等待。

驅動：從 CH01 的待命快照直接呼叫，目的與來源是兩塊測試緩衝區。函式只讀三個參數，不讀任何全域，所以起始快照不影響路徑。列位移的取法：

- 遊戲實際傳的六種：7（`fd2_open_char_status_screen` 的 0x17B75、0x17BF5、0x17CA0，與 `fd2_render_status_screen_slide_frame` 畫格 0～3），以及畫格 4～8 的 7 − (畫格 × 0x10 − 0x30)（0x18469-0x18478）：−9、−25、−41、−57、−73。負值進入裁切上緣的分支（0x1832E-0x1833B）。
- 剛好沒有列可畫的兩種：−86（列數 0）與 −87（列數 −1），0x18392 的有號比較使迴圈一次都不執行。遊戲不會傳這兩個值。

沒有不執行的函式：唯一的 callee 是 CRT 的 `memmove`，照常執行並計入。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `y_offset` | 值 | 決定是否裁切（0x18327）與複製的列數（0x18332、0x18392） |
| `dst_workspace`、`src_buffer` | 與佈局無關的位址 | `memmove` 依兩者的先後與對齊選擇複製方式，兩邊的測試緩衝區在同一個位址；像素內容不影響指令數 |

```timing
snapshots idle 1
call fd2_paint_status_panel_layer_right 7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFF7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFE7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFD7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFC7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFB7 buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFAA buf1 buf2
call fd2_paint_status_panel_layer_right 0xFFFFFFA9 buf1 buf2
track fd2_paint_status_panel_layer_right arg0:v arg1:a arg2:a
```

結果：兩邊各 8 次呼叫、8 種共同指紋，計數全部相等。
