# 背景圖層滑入過場的逐次呼叫計數

`fd2_animate_bg_scroll_right_transition(char_unit_id, char_figani, clear_buf, workspace, terrain_bg)`（`src/anim/anispell.c`，原版 0x29C90）是時序敏感的一般 C 函式：前後兩段各 10 個畫格，每個畫格把一張背景圖層解碼進合成工作區、再把 320 × 200 的視窗複製到畫面，畫格之間沒有任何計時等待（0x29CA8-0x29CFD、0x29D8B-0x29DE7），過場的長度就是這些指令的執行時間。所以呼叫的繪圖函式全部照常執行並計入，沒有替身。

函式本身沒有取決於輸入的分支：兩個迴圈固定各 10 次。會改變指令數的是被呼叫的函式讀到的內容：三張背景圖層、場景背景與單位姿勢的圖，以及單位狀態面板的位置與數字（`fd2_flash_char_hit_sprite` 依單位的 `team` 選位置）。

驅動：CH02 待命快照，直接呼叫三次。三張背景圖層是 BG.DAT 第 0～2 筆（呼叫者 `fd2_execute_special_attack_skill` 載入的同三筆），以 `dat` 放進測試緩衝區 0～2；`data_fd2_battle_special_cinematic_bg_layers` 以 `set` 寫成這三個緩衝區的位址（0x1000000 + N × 0x100000，兩邊相同）。合成工作區與背景緩衝區也是測試緩衝區。

- 11 號單位（敵方，形態 0x60）：姿勢表是 FIGANI.DAT 第 288 筆，場景背景是 BG.DAT 第 5 筆。
- 0 號單位（我方，形態 0）：姿勢表是 FIGANI.DAT 第 0 筆，場景背景是 BG.DAT 第 34 筆（寬 318）。
- 同一個 0 號單位換成 BG.DAT 第 36 筆（101 列）。

套用的紀錄：`fd2_display_dialog_scene`（狀態面板的單位名字）的共用結尾（0x164E3，每次呼叫一條）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_bg_scroll_right_transition` | `char_unit_id` 的值，姿勢表與場景背景的位址，三個圖層指標的雜湊；兩個工作緩衝區不列入 | 單位編號決定狀態面板的內容與位置（兩邊快照的單位陣列來自同一份存檔）；每個測試緩衝區的內容在整份規格中不變，位址就指認是哪一張圖；兩個工作緩衝區只用來算讀寫的位置（0x29CE5、0x29D16、0x29D5C、0x29D65） |

```timing
snapshots idle 2
dat fd2_game_files/BG.DAT 0 buf0          # BG_SPECIAL_CINEMATIC_LAYER_0
dat fd2_game_files/BG.DAT 1 buf1          # BG_SPECIAL_CINEMATIC_LAYER_1
dat fd2_game_files/BG.DAT 2 buf2          # BG_SPECIAL_CINEMATIC_LAYER_2
dat fd2_game_files/FIGANI.DAT 288 buf3    # form 0x60, idle
dat fd2_game_files/FIGANI.DAT 0 buf4      # form 0, idle
dat fd2_game_files/BG.DAT 5 buf5
dat fd2_game_files/BG.DAT 34 buf6
dat fd2_game_files/BG.DAT 36 buf7
set data_fd2_battle_special_cinematic_bg_layers 0x00 0x00 0x00 0x01 0x00 0x00 0x10 0x01 0x00 0x00 0x20 0x01    # buf0, buf1, buf2
call fd2_animate_bg_scroll_right_transition 11 buf3 buf8 buf9 buf5
call fd2_animate_bg_scroll_right_transition 0 buf4 buf8 buf9 buf6
call fd2_animate_bg_scroll_right_transition 0 buf4 buf8 buf9 buf7
epilogue fd2_display_dialog_scene
track fd2_animate_bg_scroll_right_transition arg0:v arg1:a arg2:x arg3:x arg4:a mem:data_fd2_battle_special_cinematic_bg_layers+0:12
```
