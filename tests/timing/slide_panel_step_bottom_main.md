# 隊伍狀態總覽下方寬條滑動一格的逐次呼叫計數

`fd2_slide_panel_step_bottom_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B0AD）畫出隊伍狀態總覽下方寬條滑動的一個畫格：從畫好的來源畫面逐列以 `memmove` 複製到工作區，共 16 列，每列 170 byte，左緣固定在欄 75。

從 CH02 待命計時快照直接呼叫。唯一的呼叫者 `fd2_open_party_status_overview_screen` 滑入時畫格由 0 遞增到 11（呼叫在 0x1B2BE），滑出時由 11 遞減到 0（呼叫在 0x1B3BF），兩段用的是同一組值。規格把這 12 個值各呼叫一次，走到這個函式的每一條路徑：

- 0～4：0x1B0CB `JL` 成立，直接返回，不複製。
- 5：頂列算出來是 191，加上 16 列超過畫面的 200 列，走到 0x1B102；那裡以頂列減 200 當列數，得到 −9，所以迴圈一次也不執行。
- 6～9：頂列是 182、173、164、155，0x1B100 `JLE` 成立，不改列數，複製 16 列。畫格 9 已經在定位，但位置仍然經過計算。
- 10、11：頂列直接設成定位的 155（0x1B0D6），複製 16 列。

來源是測試緩衝區 0，內容為 0。遊戲中的來源是呼叫者配置的 64000 byte 緩衝區（0x1B208 配置，0x1B2BD 與 0x1B3BE 推入 `ESI`），內容只被複製，不影響執行的指令。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區（0x1B125）。

時序敏感的是呼叫者的兩個畫格迴圈（0x1B294-0x1B2EC、0x1B395-0x1B3EC）：格與格之間沒有等待，動畫的長度由每一格搬移像素的執行時間決定，這個函式是其中一部分。函式只呼叫 `__CHK` 與 `memmove`（0x373C4），都照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD）。測試緩衝區的位址比兩邊快照的工作區都高，每次都由 0x373D6 直接跳到往前複製。來源較低時多走的重疊判斷（0x373D8-0x373DD）、來源與目的相同時不複製（0x373D4）與倒著複製（0x373DF-0x373FC）都沒有走到；遊戲中兩者是各自配置的記憶體，後兩種不會發生。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_bottom_main` | `src_buffer` 的位址記號、`frame_idx` 的值 | 分支與列數只由 `frame_idx` 決定（0x1B0C8-0x1B102），每列的長度是常數（0x1B11F）；來源的位址只影響 `memmove` 對先後與重疊的判斷 |

```timing
snapshots idle 2
call fd2_slide_panel_step_bottom_main buf0 0
call fd2_slide_panel_step_bottom_main buf0 1
call fd2_slide_panel_step_bottom_main buf0 2
call fd2_slide_panel_step_bottom_main buf0 3
call fd2_slide_panel_step_bottom_main buf0 4
call fd2_slide_panel_step_bottom_main buf0 5
call fd2_slide_panel_step_bottom_main buf0 6
call fd2_slide_panel_step_bottom_main buf0 7
call fd2_slide_panel_step_bottom_main buf0 8
call fd2_slide_panel_step_bottom_main buf0 9
call fd2_slide_panel_step_bottom_main buf0 10
call fd2_slide_panel_step_bottom_main buf0 11
track fd2_slide_panel_step_bottom_main arg0:a arg1:v
```
