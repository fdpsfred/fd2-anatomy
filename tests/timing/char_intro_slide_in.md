# 演出開場滑入的逐次呼叫計數

`fd2_play_char_intro_slide_in_anim(char_idx, skip_other_unit, char_sheet, other_sheet, workspace, backdrop, platform)`（`src/anim/anicine.c`，原版 0x29164）是時序敏感的一般 C 函式：9 個畫格各把背景、單位與地形底座合成到工作區、推到畫面、改寫整個色盤，畫格之間沒有任何計時等待（0x2919E-0x29253、0x292AD-0x29356），動畫的長度就是這些指令的執行時間。所以呼叫的繪圖與色盤函式全部照常執行並計入，沒有替身。

執行的路徑只有兩個決定：`char_idx` 的 `team` 是否為 0（0x2918A-0x29191），以及 `skip_other_unit` 是否為 0（0x29232、0x2927E、0x29335）。四種組合各呼叫一次。

驅動：CH02 待命快照。0 號單位是我方、形態 0，11 號單位是敵方（`team` 0）、形態 0x60；圖以 `dat` 從 FIGANI.DAT 取這兩個形態的待機表（形態 × 3，第 0 與第 288 筆），地形底座取 TAI.DAT 第 4 筆（154 欄）。`skip_other_unit` 不為 0 時第 4 個參數傳 0，與呼叫者 0x2816D、0x2C675 相同。背景緩衝區排在工作區之前：呼叫者先配置前者（0x28B23）再配置後者（0x28B32），`memmove` 依來源與目的的先後走不同的指令。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_char_intro_slide_in_anim` | `char_idx`、`skip_other_unit` 的值，兩張精靈表與地形底座的位址；工作區與背景緩衝區不列入 | 前兩個決定路徑（兩邊快照的單位陣列來自同一份存檔，索引決定 `team`）；圖的內容決定解碼的指令數，每個緩衝區在整份規格中內容不變；另外兩個緩衝區的位址固定，只用來算讀寫的位置 |
| `fd2_blit_indexed_sprite` | 精靈表的位址、畫格編號、繪製模式的值；目的地不列入 | 查表後把畫格的圖原樣交給 `fd2_rle_blit_sprite`，指令數取決於圖與模式；目的地與列距只用來算位址 |

```timing
snapshots idle 2
dat fd2_game_files/FIGANI.DAT 0 buf0      # form 0, idle
dat fd2_game_files/FIGANI.DAT 288 buf1    # form 0x60, idle
dat fd2_game_files/TAI.DAT 4 buf2
call fd2_play_char_intro_slide_in_anim 0 0 buf0 buf1 buf4 buf3 buf2
call fd2_play_char_intro_slide_in_anim 0 1 buf0 0 buf4 buf3 buf2
call fd2_play_char_intro_slide_in_anim 11 0 buf1 buf0 buf4 buf3 buf2
call fd2_play_char_intro_slide_in_anim 11 1 buf1 0 buf4 buf3 buf2
track fd2_play_char_intro_slide_in_anim arg0:v arg1:v arg2:a arg3:a arg4:x arg5:x arg6:a
track fd2_blit_indexed_sprite arg0:a arg1:v arg2:x arg3:x arg4:v
```
