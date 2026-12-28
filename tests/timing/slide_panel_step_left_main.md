# 隊伍狀態總覽主面板滑出一格的逐次呼叫計數

`fd2_slide_panel_step_left_main(src_buffer, frame_idx)`（`src/anim/aniwalk.c`，原版 0x1AF1E）畫出隊伍狀態總覽的主面板向左滑出的一個畫格：從畫好的面板逐列以 `memmove` 複製到工作區，共 0x75 列（0x1AF8F），超出畫面左緣的欄不複製。

從 CH02 待命計時快照直接呼叫，畫格索引依唯一的呼叫者 `fd2_open_party_status_overview_screen` 的滑出迴圈（0x1B38E-0x1B3EC）由 11 遞減到 0。這 12 個值走到這個函式的每一條路徑：

- 11～5：0x1AF41 `JGE` 成立，面板停在欄 0x4B，每列複製 170 bytes。
- 4、3：走位移公式，目的欄是 75、25，0x1AF57 `JGE` 成立，不裁切，每列同樣是 170 bytes。
- 2、1、0：算出的目的欄是 −25、−75、−125，走 0x1AF59-0x1AF5D 的裁切，改從欄 0 畫起，每列複製 145、95、45 bytes。

來源是測試緩衝區 0：遊戲中是呼叫者配置的 64000 byte 緩衝區（0x1B208 配置，0x1B3AA 推入 `ESI`），內容只被複製，不影響執行的指令。目的是快照中 `data_fd2_graphics_work_area_ptr` 指向的工作區（0x1AF72）。

時序敏感的是呼叫者的滑出迴圈：格與格之間沒有等待，動畫的長度由每一格搬移像素的執行時間決定，這個函式是其中一部分。函式只呼叫 `__CHK` 與 `memmove`（0x373C4），都照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD）。測試緩衝區的位址比兩邊快照的工作區都高，每次都由 0x373D6 直接跳到往前複製。來源較低時多走的重疊判斷（0x373D8-0x373DD）、來源與目的相同時不複製（0x373D4）與倒著複製（0x373DF-0x373FC）都沒有走到；遊戲中兩者是各自配置的記憶體，後兩種不會發生。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_step_left_main` | `src_buffer` 的位址記號、`frame_idx` 的值 | 分支與每列的長度只由 `frame_idx` 決定（0x1AF3C-0x1AF5D），列數是常數（0x1AF8F）；來源的位址只影響 `memmove` 對先後與重疊的判斷 |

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
