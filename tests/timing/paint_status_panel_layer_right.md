# 右上狀態面板的逐次呼叫計數

`fd2_paint_status_panel_layer_right(y_offset, dst_workspace, src_buffer)`（`src/gfx/rndstat.c`，原版 0x18312）把狀態畫面右上面板從來源畫面逐列以 `memmove` 複製到工作緩衝區，每列 0xDF byte，最多 0x56 列，上緣放在第 `y_offset` 列，超出畫面上緣的部分不畫。它是時序敏感的一般 C 函式：`fd2_open_char_status_screen` 換下方面板的兩個迴圈（0x17B77、0x17CA2）每個畫格都呼叫它，`fd2_render_status_screen_slide_frame`（0x18487；狀態畫面、法術選單與出戰編成畫面的滑入、滑出）在畫格 0～8 呼叫它，畫格 9～11 不畫這個面板（0x1845A）。畫格之間沒有等待，動畫長度由每格的繪製耗時決定，這個函式的複製是其中一部分。

驅動：從 CH01 的待命快照直接呼叫十次，目的與來源是兩塊測試緩衝區。函式本身不讀任何全域（`__CHK` 只讀堆疊檢查用的兩個），輸入只有三個參數，所以起始快照不影響路徑。列位移的取法：

- 遊戲實際傳的六種：7（`fd2_open_char_status_screen` 的 0x17B75、0x17BF5、0x17CA0，與 `fd2_render_status_screen_slide_frame` 畫格 0～3），以及畫格 4～8 的 7 − (畫格 × 0x10 − 0x30)（0x18469-0x18478）：−9、−25、−41、−57、−73。負值進入裁切上緣的分支（0x1832E-0x1833B）。
- 剛好沒有列可畫的兩種：−86（列數 0）與 −87（列數 −1），0x18392-0x18394 的有號比較使迴圈一次都不執行。遊戲不會傳這兩個值。

這八種都以來源位址較高的順序呼叫一次；7 與 −9 再把兩塊緩衝區對調，來源位址較低，`memmove` 每列多走判斷是否重疊的三條指令（0x373D8-0x373DD）。遊戲中兩塊都由 `malloc` 配置，先後由 heap 決定。

沒有不執行的函式：`__CHK` 與 `memmove`（C 程式庫，原版 0x373C4）照常執行並計入。本函式的每一條指令都有走到。`memmove` 沒有走到來源與目的相同或重疊的路徑（0x373D4 的跳躍、0x373DF-0x373FC）：遊戲中兩者是各自配置的緩衝區，不會發生。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `y_offset` | 值 | 決定是否裁切（0x18327）與複製的列數（0x18332、0x18392） |
| `dst_workspace`、`src_buffer` | 與佈局無關的位址 | 本函式沒有分支看它們；`memmove` 依兩者的先後及是否重疊選擇路徑（0x373D2-0x373DD），兩邊的測試緩衝區在同一個位址；像素內容不影響指令數 |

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
call fd2_paint_status_panel_layer_right 7 buf2 buf1
call fd2_paint_status_panel_layer_right 0xFFFFFFF7 buf2 buf1
track fd2_paint_status_panel_layer_right arg0:v arg1:a arg2:a
```
