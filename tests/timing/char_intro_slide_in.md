# 演出開場滑入的逐次呼叫計數

`fd2_play_char_intro_slide_in_anim(char_idx, skip_other_unit, char_sheet, other_sheet, workspace, backdrop, platform)`（`src/anim/anicine.c`，原版 0x29164）是時序敏感的一般 C 函式。它有 9 個畫格，每格把背景與單位合成到工作區、推到畫面，再改寫整個色盤；畫格之間沒有任何計時等待（0x2919E-0x29253、0x292AD-0x29356），動畫的長度就是這些指令的執行時間。所以呼叫的繪圖與色盤函式全部照常執行並計入，沒有替身。

本函式的路徑只有兩個決定：`char_idx` 的 `team` 是否為 0（0x2918A-0x29191），以及 `skip_other_unit` 是否為 0（0x29232、0x2927E、0x29335）。四種組合各呼叫一次，走到本函式的每一條路徑：

| `team` | 地形底座 | `skip_other_unit` 為 0 時多做的事 |
| --- | --- | --- |
| 不是 0 | 每格與單位一起畫（0x2919E-0x291B9），最後再畫進背景一次（0x29258-0x29271） | 每格多畫另一個單位（0x2923D-0x2924B） |
| 0（敵方） | 只在 `skip_other_unit` 為 0 時，於第一格之前畫進背景一次（0x29285-0x2929E） | 除了左欄的底座，每格多畫另一個單位（0x29340-0x2934E） |

驅動：CH02 待命快照。0 號單位是我方、形態 0，11 號單位是敵方（`team` 0）、形態 0x60；圖以 `dat` 從 FIGANI.DAT 取這兩個形態的待機表（形態 × 3，第 0 與第 288 筆，從 0 起算），地形底座取 TAI.DAT 第 4 筆（154 欄）。`skip_other_unit` 不為 0 時第 4 個參數傳 0，與呼叫者 0x2816D、0x2C675 相同；這時函式不讀它。

背景緩衝區（緩衝區 3）的位址排在工作區（緩衝區 4）之前，依據是 `fd2_play_full_combat_cinematic` 先配置背景（0x28B23）再配置工作區（0x28B32）；配置的先後會反映在位址上是推論，因為堆積還有空間時通常由低往高配置。先後有影響，是因為 `memmove` 的來源在目的之前時，每一列多執行 3 條檢查重疊的指令（0x373D8-0x373DD）。結局 `fd2_play_final_chapter_30_ending` 的配置順序相反（0x2C556、0x2C565），規格沒有另外呼叫；來源在目的之後的走法，每格把工作區推到畫面時都會執行。

`fd2_set_vga_palette_range` 把顏色分量減到負數時多執行歸零的指令（0x11D97、0x11DBF、0x11DEB），所以指令數也取決於目前的色盤。它不在指紋內：兩邊快照的色盤都是 FDOTHER.DAT 第 0 筆，內容相同，驅動呼叫也不會改變它。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_char_intro_slide_in_anim` | `char_idx`、`skip_other_unit` 的值，兩張精靈表與地形底座的位址；工作區與背景緩衝區不列入 | 前兩個決定路徑（兩邊快照的單位陣列來自同一份存檔，索引決定 `team`）；圖的內容決定解碼的指令數，放圖的緩衝區在整份規格中內容不變，所以用位址就能辨認；另外兩個緩衝區每次呼叫都相同，內容只被搬移與覆寫，不影響指令數 |
| `fd2_blit_indexed_sprite` | 精靈表的位址、畫格編號、繪製模式的值；目的地與列距不列入 | 查表後（0x29366-0x2937D）把畫格的圖原樣交給 `fd2_rle_blit_sprite`，指令數取決於圖與模式；目的地與列距只用來算位址 |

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
