# 隊伍狀態總覽下方窄條滑動一格的逐次呼叫計數

`fd2_slide_panel_step_bottom_small(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B14B）畫出隊伍狀態總覽下方窄條滑動的一個畫格：從畫好的來源畫面逐列以 `memmove` 複製到工作區，共 15 列（0x1B161），每列 0x3F byte（0x1B1BE），左緣固定在欄 0x81（0x1B1B4）。

它是時序敏感的一般 C 函式：`fd2_open_party_status_overview_screen` 滑入與滑出的每一格各呼叫它一次（0x1B2C8、0x1B3C9），格與格之間沒有等待，動畫的長度由每一格搬移像素的執行時間決定。

從 CH01 待命快照直接呼叫。畫格索引 `frame_idx` 走遍呼叫者會傳的全部 12 個值（滑入時由 0 遞增到 0xB，0x1B290、0x1B2E8-0x1B2EC；滑出時由 0xB 遞減到 0，0x1B38E、0x1B3E9-0x1B3EC），另加呼叫者不會傳的 0xC 與 0xD，走到這個函式的每一條路徑：

- 0～7：直接返回，不複製（0x1B166-0x1B169）。
- 8：頂列算出來是 0xBC，加上 15 列超過畫面的 200 列；那時以頂列減 200 當列數（0x1B19E），得到 −12，所以一列也不複製。
- 9～0xB：頂列是 0xB8、0xB4、0xB0，不改列數（0x1B19C），複製 15 列。
- 0xC：同樣經過計算，位移是 0，頂列是定位的 0xAC，複製 15 列。遊戲中不會出現。
- 0xD：頂列直接設成 0xAC（0x1B174），複製 15 列。遊戲中不會出現；大於 0xC 的值都走這條路徑。

來源是測試緩衝區 1，列距 0x140。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區（0x1B1C1）。函式只呼叫 `__CHK` 與 `memmove`（0x373C4），都照常執行並計入。

`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD）。測試緩衝區的位址比兩邊快照的工作區都高，每次都由 0x373D6 直接跳到往前複製。來源較低時多走的重疊判斷（0x373D8-0x373DD）、來源與目的相同時不複製（0x373D4）與由尾端往前複製（0x373DF-0x373FC）都沒有走到；遊戲中來源是呼叫者另外配置的 64000 byte 緩衝區（0x1B208），與工作區不重疊，後兩種不會發生。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_bottom_small` | `frame_idx` 的值 | 分支與列數只由它算出（0x1B166-0x1B19E、0x1B1DE），每列的長度是常數（0x1B1BE）；`src_buffer` 不列入：它只當成複製的位址，影響的只有 `memmove` 對先後與重疊的判斷，而規格的每次呼叫都傳同一個緩衝區；像素由 `REP MOVSD`、`REP MOVSB` 原樣搬移（0x37409、0x3740F），內容不影響指令與重複次數 |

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
