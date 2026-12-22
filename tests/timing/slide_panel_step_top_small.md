# 隊伍狀態總覽上方面板的逐次呼叫計數

`fd2_slide_panel_step_top_small(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B019）是時序敏感的一般 C 函式：隊伍狀態總覽滑入與滑出的每個畫格都呼叫它，每列以 `memmove` 複製 0x66 byte，最多 0x11 列，畫格之間沒有等待。

驅動：從 CH01 的待命快照直接呼叫，畫格索引取遊戲會傳的全部 12 種（0～0xB，`fd2_open_party_status_overview_screen` 滑入時遞增、滑出時遞減，0x1B2B2、0x1B3B3）。它們走到每一條路徑：小於 3 不畫（0x1B03C）、3 裁切上緣（0x1B05E-0x1B062）、4～7 滑動、大於 7 停在定位（0x1B043）。

來源是測試緩衝區 1。目的位址取自 `data_fd2_graphics_work_area_ptr`（0x1B087），是遊戲啟動時配置的記憶體，兩邊快照的值不保證相同，所以先以 `set` 把它指到測試緩衝區 2（0x1200000）。函式不讀其他全域。

沒有不執行的函式：唯一的 callee 是 CRT 的 `memmove`，照常執行並計入。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `src_buffer` | 與佈局無關的位址 | `memmove` 依來源與目的的先後與對齊選擇複製方式；像素內容不影響指令數 |
| `frame_idx` | 值 | 決定走哪條路徑（0x1B039、0x1B03E、0x1B05A）與複製的列數（0x1B060、0x1B0A4） |
| `data_fd2_graphics_work_area_ptr` | 4 byte 的內容 | 目的位址；固定成測試緩衝區 2，兩邊相同 |

```timing
snapshots idle 1
set data_fd2_graphics_work_area_ptr 0x00 0x00 0x20 0x01
call fd2_slide_panel_step_top_small buf1 0
call fd2_slide_panel_step_top_small buf1 1
call fd2_slide_panel_step_top_small buf1 2
call fd2_slide_panel_step_top_small buf1 3
call fd2_slide_panel_step_top_small buf1 4
call fd2_slide_panel_step_top_small buf1 5
call fd2_slide_panel_step_top_small buf1 6
call fd2_slide_panel_step_top_small buf1 7
call fd2_slide_panel_step_top_small buf1 8
call fd2_slide_panel_step_top_small buf1 9
call fd2_slide_panel_step_top_small buf1 10
call fd2_slide_panel_step_top_small buf1 11
track fd2_slide_panel_step_top_small arg0:a arg1:v mem:data_fd2_graphics_work_area_ptr+0:4
```

結果：兩邊各 12 次呼叫、12 種共同指紋，計數全部相等。
