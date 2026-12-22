# 隊伍狀態總覽主面板滑入的逐次呼叫計數

`fd2_slide_panel_step_right_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1AF99）把主面板從來源畫面複製到工作區開頭的畫面，每次一個畫格。它是時序敏感的一般 C 函式：唯一的呼叫者 `fd2_open_party_status_overview_screen` 的滑入迴圈（0x1B294-0x1B2EC）在畫格之間沒有等待。

從 CH02 待命計時快照直接呼叫，畫格索引是呼叫者會傳的全部 12 個值（0x1B290 從 0 起，0x1B2E9 `CMP EBX,0xC`）：

- 畫格 0、1、2：右緣超出畫面，每列複製 45、95、145 bytes（0x1AFD2-0x1AFDE）。
- 畫格 3、4：還在移動，右緣不超出畫面，每列 170 bytes（0x1AFD7 的 `JLE` 成立）。
- 畫格 5～0xB：停在定位（0x1AFB0-0x1AFB7）。

來源是測試緩衝區 1，內容為 0：函式不讀像素的值。它呼叫的 `memmove`（0x373C4）照常執行並計入，分支取決於來源與目的的先後、有沒有重疊與長度；測試緩衝區與工作區不重疊，與遊戲中各自配置的兩塊記憶體相同。負的畫格索引呼叫者不會傳，不放進規格：索引 -1 時每列長度是 -5，`memmove` 當成無號長度。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_right_main` | 第 1 個參數的位址記號、第 2 個參數的值 | 函式的分支只看畫格索引（0x1AFB0、0x1AFD2）；來源位址只影響 `memmove` 對先後與重疊的判斷 |

```timing
snapshots idle 2
call fd2_slide_panel_step_right_main buf1 0
call fd2_slide_panel_step_right_main buf1 1
call fd2_slide_panel_step_right_main buf1 2
call fd2_slide_panel_step_right_main buf1 3
call fd2_slide_panel_step_right_main buf1 4
call fd2_slide_panel_step_right_main buf1 5
call fd2_slide_panel_step_right_main buf1 6
call fd2_slide_panel_step_right_main buf1 7
call fd2_slide_panel_step_right_main buf1 8
call fd2_slide_panel_step_right_main buf1 9
call fd2_slide_panel_step_right_main buf1 10
call fd2_slide_panel_step_right_main buf1 11
track fd2_slide_panel_step_right_main arg0:a arg1:v
```
