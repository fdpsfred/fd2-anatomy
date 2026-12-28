# 隊伍狀態總覽主面板滑入的逐次呼叫計數

`fd2_slide_panel_step_right_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1AF99）畫出隊伍狀態總覽主面板從右側滑入的一個畫格：從畫好的來源畫面逐列以 `memmove` 複製到工作區開頭的畫面，共 0x75 列，每列最多 170 byte，超出畫面右緣的欄不複製。它是時序敏感的一般 C 函式：唯一的呼叫者 `fd2_open_party_status_overview_screen` 在滑入迴圈（0x1B294-0x1B2EC）的每個畫格呼叫它一次（0x1B2AA），畫格之間沒有等待，動畫長度由每格的繪製耗時決定。

從 CH02 待命計時快照直接呼叫，畫格索引是呼叫者會傳的全部 12 個值（0x1B290 從 0 起，0x1B2E8-0x1B2EC 遞增到 0xB）。它們走到這個函式的每一條路徑：

- 畫格 0、1、2：面板左緣在欄 275、225、175，右緣超出畫面，每列只複製 45、95、145 byte（0x1AFD9-0x1AFDE）。
- 畫格 3、4：左緣在欄 125、75，右緣不超出畫面，每列 170 byte（0x1AFD7 的 `JLE` 成立）。畫格 4 已經在定位，但位置仍然經過計算。
- 畫格 5～0xB：停在定位的欄 75，不經過計算（0x1AFB7）。

來源是測試緩衝區 1，內容為 0：像素只被複製，不影響執行的指令。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區（0x1AFF2）。

函式只呼叫 `__CHK` 與 C 程式庫的 `memmove`（原版 0x373C4），都照常執行並計入。`memmove` 的分支取決於來源與目的的先後及是否重疊（0x373D2-0x373DD），長度決定字串指令重複的次數。規格中來源的位址比工作區高，`memmove` 每列都直接往前複製（0x373D6 的 `JNC` 成立）；來源較低時多走的三條判斷重疊的指令（0x373D8-0x373DD）沒有走到。遊戲中來源與工作區是兩塊各自配置的記憶體，不會相同也不會重疊，所以不複製（0x373D4）與倒著複製（0x373DF-0x373FC）的路徑也沒有走到。

負的畫格索引呼叫者不會傳，不放進規格：索引 -1 時每列長度是 -5，`memmove` 會當成無號長度。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_right_main` | 第 1 個參數的位址記號、第 2 個參數的值 | 選路徑的分支與每列的長度只看畫格索引（0x1AFB0、0x1AFD2-0x1AFDE），列數是常數（0x1B00F）；來源位址只影響 `memmove` 對先後與重疊的判斷 |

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
