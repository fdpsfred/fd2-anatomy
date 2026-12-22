# 隊伍狀態總覽主面板滑出一格的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `fd2_slide_panel_step_left_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1AF1E），畫格依唯一的呼叫者 `fd2_open_party_status_overview_screen` 的滑出迴圈（0x1B395-0x1B3EC）由 11 遞減到 0，涵蓋全部路徑：

- 11～5：0x1AF41 `JGE` 成立，面板停在欄 0x4B。
- 4、3：走位移公式，目的欄是 75、25，0x1AF57 `JGE` 成立，不裁切。
- 2、1、0：目的欄是 −25、−75、−125，走 0x1AF59-0x1AF5D 的裁切，每列複製 145、95、45 bytes。

來源是測試緩衝區 0：遊戲中是呼叫者配置的 64000 byte 緩衝區（0x1B3AA 推入 ESI），內容只被複製，不影響執行的指令。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區。

時序敏感的是呼叫者的滑出迴圈：格與格之間沒有等待，動畫的長度由每一格搬移的執行時間決定。函式只呼叫 `memmove`，照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_left_main` | `src_buffer` 的位址記號、`frame_idx` 的值 | 分支與每列的長度只由 `frame_idx` 決定（0x1AF3C、0x1AF43-0x1AF5D），列數是常數（0x1AF8F）；來源的位址決定 `memmove` 走的方向與對齊 |

```timing
snapshots idle 2
call fd2_slide_panel_step_left_main buf0 11
call fd2_slide_panel_step_left_main buf0 10
call fd2_slide_panel_step_left_main buf0 9
call fd2_slide_panel_step_left_main buf0 8
call fd2_slide_panel_step_left_main buf0 7
call fd2_slide_panel_step_left_main buf0 6
call fd2_slide_panel_step_left_main buf0 5
call fd2_slide_panel_step_left_main buf0 4
call fd2_slide_panel_step_left_main buf0 3
call fd2_slide_panel_step_left_main buf0 2
call fd2_slide_panel_step_left_main buf0 1
call fd2_slide_panel_step_left_main buf0 0
track fd2_slide_panel_step_left_main arg0:a arg1:v
```

結果（CH02 待命快照）：兩邊各 12 次呼叫、12 種共同指紋，計數全部相等。
