# 背景圖層往左捲動過場的逐次呼叫計數

`fd2_animate_bg_scroll_left_transition(char_idx, char_sheet, platform, backdrop, workspace, background)`（`src/anim/anispell.c`，原版 0x29DED）是時序敏感的一般 C 函式：前後兩段共 19 個畫格，每個畫格把一張背景圖層解碼進合成工作區、再把 320 × 200 的視窗複製到畫面，畫格之間沒有任何計時等待（0x29E06-0x29E62、0x29F11-0x29F6B），兩段之間合成單位的場景時也沒有等待，過場的長度就是這些指令的執行時間。所以呼叫的繪圖函式全部照常執行並計入，沒有替身。

函式本身沒有取決於輸入的分支：兩個迴圈固定 9 次與 10 次。會改變指令數的是被呼叫的函式讀到的內容：三張背景圖層、場景背景與地形底座的圖，單位姿勢表的第 0 個姿勢（0x29EF4-0x29F02），以及單位狀態面板的位置與內容。`fd2_render_mini_char_status_panel_by_team` 依單位的 `team` 選面板的位置（0x2A2A7-0x2A2B7；第 25 章的 0x11 號單位例外，0x2A2BC-0x2A2CC），面板的內容是 HP 與 MP 的長條和數字、等級與名字。畫名字時每個字都檢查鍵盤緩衝區（0x16486），有按鍵時每個字多執行兩條指令（0x10647、0x1648F）；兩邊的快照都沒有等待讀取的按鍵。

驅動：CH02 待命快照，直接呼叫三次。三張背景圖層是 BG.DAT 第 0～2 筆，以 `dat` 放進測試緩衝區 0～2；`data_fd2_battle_special_cinematic_bg_layers` 以 `set` 寫成這三個緩衝區的位址（0x1000000 + N × 0x100000，兩邊相同）。合成工作區與背景緩衝區也是測試緩衝區。

- 0 號單位（我方，形態 0）：姿勢表是 FIGANI.DAT 第 0 筆（待機姿勢表），底座是 TAI.DAT 第 4 筆（154 欄），場景背景是 BG.DAT 第 5 筆。
- 同一個單位與底座，場景背景換成 BG.DAT 第 34 筆（寬 318）。
- 11 號單位（敵方，形態 0x60）：姿勢表是 FIGANI.DAT 第 288 筆（待機姿勢表），底座是 TAI.DAT 第 3 筆（不畫任何像素的空白圖），場景背景是 BG.DAT 第 36 筆（101 列）。

第三次的敵方單位是刻意取的，讓面板畫在左下角。遊戲只在兩種情形呼叫本函式：敵方攻擊時捲到它的對手（0x296FD），非敵方單位連續攻擊時捲回攻擊者自己（0x29C01），所以捲進來的都是非敵方單位。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_bg_scroll_left_transition` | `char_idx` 的值，姿勢表、底座與場景背景的位址，三個圖層指標的雜湊；兩個工作緩衝區不列入 | 單位編號決定狀態面板的內容與位置（兩邊快照的單位陣列來自同一份存檔）；放圖的測試緩衝區內容在整份規格中不變，位址就指認是哪一張圖；兩個工作緩衝區只用來算讀寫的位置（`workspace` 在 0x29E43、0x29E59、0x29E6B、0x29F18、0x29F51，`backdrop` 在 0x29E7B、0x29E8E、0x29EA9、0x29EC7、0x29EE2）。`memset` 的路徑看位址的對齊（0x3DD16、0x3DD4B），`memmove` 的路徑看來源與目的的先後（0x373D2-0x373DD），兩邊用相同的測試緩衝區，所以走的路徑相同 |

套用的紀錄：`fd2_display_dialog_scene`（狀態面板的單位名字）的共用結尾（0x164E3，每次呼叫一條）。

```timing
snapshots idle 2
dat fd2_game_files/BG.DAT 0 buf0          # BG_SPECIAL_CINEMATIC_LAYER_0
dat fd2_game_files/BG.DAT 1 buf1          # BG_SPECIAL_CINEMATIC_LAYER_1
dat fd2_game_files/BG.DAT 2 buf2          # BG_SPECIAL_CINEMATIC_LAYER_2
dat fd2_game_files/FIGANI.DAT 0 buf3      # form 0, idle
dat fd2_game_files/FIGANI.DAT 288 buf4    # form 0x60, idle
dat fd2_game_files/TAI.DAT 4 buf5
dat fd2_game_files/TAI.DAT 3 buf6         # TAI_EMPTY
dat fd2_game_files/BG.DAT 5 buf7
dat fd2_game_files/BG.DAT 34 buf8
dat fd2_game_files/BG.DAT 36 buf9
set data_fd2_battle_special_cinematic_bg_layers 0x00 0x00 0x00 0x01 0x00 0x00 0x10 0x01 0x00 0x00 0x20 0x01    # buf0, buf1, buf2
call fd2_animate_bg_scroll_left_transition 0 buf3 buf5 buf10 buf11 buf7
call fd2_animate_bg_scroll_left_transition 0 buf3 buf5 buf10 buf11 buf8
call fd2_animate_bg_scroll_left_transition 11 buf4 buf6 buf10 buf11 buf9
epilogue fd2_display_dialog_scene
track fd2_animate_bg_scroll_left_transition arg0:v arg1:a arg2:a arg3:x arg4:x arg5:a mem:data_fd2_battle_special_cinematic_bg_layers+0:12
```
