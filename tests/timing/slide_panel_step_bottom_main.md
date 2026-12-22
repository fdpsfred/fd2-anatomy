# 隊伍狀態總覽下方寬條滑動一格的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `fd2_slide_panel_step_bottom_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1B0AD）。唯一的呼叫者 `fd2_open_party_status_overview_screen` 滑入時畫格由 0 遞增到 11（0x1B2BE）、滑出時由 11 遞減到 0（0x1B3BF），兩段傳的是同一組值；這裡 12 個值各呼叫一次，涵蓋全部路徑：

- 0～4：0x1B0CB `JL` 成立，直接返回。
- 5：頂列 191，底緣超過畫面，走 0x1B102，列數是 −9，迴圈 0 次。
- 6～9：頂列 182、173、164、155，不裁切，複製 16 列。
- 10、11：走 0x1B0D6 的固定頂列 155，複製 16 列。

來源是測試緩衝區 0：遊戲中是呼叫者配置的 64000 byte 緩衝區（0x1B2BD、0x1B3BE 推入 ESI），內容只被複製，不影響執行的指令。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區。

時序敏感的是呼叫者的兩個畫格迴圈：格與格之間沒有等待，動畫的長度由每一格搬移的執行時間決定。函式只呼叫 `memmove`，照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_bottom_main` | `src_buffer` 的位址記號、`frame_idx` 的值 | 分支與列數只由 `frame_idx` 決定（0x1B0C8-0x1B102），每列的長度是常數（0x1B11F）；來源的位址決定 `memmove` 走的方向與對齊 |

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
