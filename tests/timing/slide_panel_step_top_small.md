# 隊伍狀態總覽上方面板的逐次呼叫計數

`fd2_slide_panel_step_top_small(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B019）畫出隊伍狀態總覽上方面板滑動中的一個畫格：從畫好的面板逐列以 `memmove` 複製 0x66 byte 到工作緩衝區，最多 0x11 列，超出畫面上緣的列不畫。它是時序敏感的一般 C 函式：`fd2_open_party_status_overview_screen` 滑入與滑出的每個畫格都呼叫它（0x1B2B4、0x1B3B5），畫格之間沒有等待，動畫長度由每格的繪製耗時決定。

驅動：從 CH01 的待命快照直接呼叫，畫格索引取遊戲會傳的全部 12 種（0～0xB；滑入時從 0 遞增，0x1B290、0x1B2E8-0x1B2EC；滑出時從 0xB 遞減，0x1B38E、0x1B3E9-0x1B3EC）。它們走到這個函式的每一條路徑：

- 0～2：不畫（0x1B03C）。
- 3：面板上緣算出來是第 -5 列，裁掉畫面外的 5 列（0x1B05E-0x1B062），複製 12 列。
- 4～7：上緣依序在第 1、7、13、19 列，複製全部 17 列（0x1B047-0x1B05C）。
- 8～0xB：停在第 19 列，不經過計算（0x1B043）。

來源是測試緩衝區 1。目的位址取自 `data_fd2_graphics_work_area_ptr`（0x1B087），指向以 `malloc` 配置的記憶體，兩邊快照的值不保證相同，所以先以 `set` 把它指到測試緩衝區 2（0x1200000）。函式本身不讀其他全域（`__CHK` 只讀堆疊檢查用的兩個）。

沒有不執行的函式：它只呼叫 `__CHK` 與 C 程式庫的 `memmove`（原版 0x373C4），都照常執行並計入。規格中來源的位址比目的低，`memmove` 每列都經過判斷是否重疊的三條指令（0x373D8-0x373DD）；來源較高時會跳過它們，這份規格沒有走到。遊戲中來源與目的是兩塊各自配置的記憶體，不會相同也不會重疊，所以 `memmove` 不複製（0x373D4）與倒著複製（0x373DF-0x373FC）的路徑也沒有走到。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `src_buffer` | 與佈局無關的位址 | `memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD），不看對齊；像素內容不影響指令數 |
| `frame_idx` | 值 | 決定走哪條路徑（0x1B039-0x1B041、0x1B05A-0x1B05C）與複製的列數（0x1B060、0x1B0A4） |
| `data_fd2_graphics_work_area_ptr` | 4 byte 的內容 | 目的位址，與來源一起決定 `memmove` 的路徑；以 `set` 固定成測試緩衝區 2，兩邊相同 |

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

結果：兩邊各 12 次呼叫、12 種共同指紋，計數全部相等（合計 6465 條指令，含 `__CHK` 與 `memmove`；字串重複 3996 次）。
