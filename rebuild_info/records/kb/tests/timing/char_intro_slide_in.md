# tests/timing/char_intro_slide_in.md

判斷者：agent
commit：2db9c0842

## L3-3 1:a4ffc9040328

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案與位址 | src src/anim/anicine.c:633-676 fd2_play_char_intro_slide_in_anim；ghidra 0x29164 fd2_play_char_intro_slide_in_anim | 保留 |  |
| 9 個畫格，每格合成背景與單位、推到畫面、改寫整個色盤 | ghidra 0x29197-0x29253, 0x292A6-0x29356 fd2_play_char_intro_slide_in_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫：每次呼叫推畫面 9 次、改色盤 9 次 | 修改 | 原寫每格都合成「背景、單位與地形底座」；敵方的底座不是每格畫，只在開始前畫進背景一次或完全不畫，改在下表說明 |
| 畫格之間沒有計時等待 | ghidra 0x2919E-0x29253, 0x292AD-0x29356 fd2_play_char_intro_slide_in_anim；ghidra 0x11D40-0x11DED fd2_set_vga_palette_range；ghidra 0x11EB0-0x11EED fd2_blit_rectangle；ghidra 0x37795-0x377A0 | 保留 | 被呼叫的函式也沒有等待垂直掃描或 tick |
| 被呼叫的函式都執行並計入，沒有替身 | repo tests/timing/char_intro_slide_in.md；repo tools/timing/spec.md | 保留 |  |

## L5-5 1:253f580c9c33

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑只由 `team` 與 `skip_other_unit` 決定 | ghidra 0x2917A-0x29191, 0x29232-0x29237, 0x2927E-0x29283, 0x29335-0x2933A fd2_play_char_intro_slide_in_anim | 保留 |  |
| 四種組合各呼叫一次，走到每一條路徑 | run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 補上「走到每一條路徑」；驅動要涵蓋每一條路徑，原來沒有說明 |

## L7-10 4:a1068664d125

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不是敵方：底座每格畫一次，最後畫進背景一次 | ghidra 0x2919E-0x291B9, 0x29258-0x29271 fd2_play_char_intro_slide_in_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫：最後一次繪圖的目的地是背景緩衝區 | 修改 | 新增；更正原文「每格都畫底座」時需要分開說明兩種陣營 |
| 敵方：底座只在 `skip_other_unit` 為 0 時於第一格之前畫進背景一次 | ghidra 0x2927E-0x2929E fd2_play_char_intro_slide_in_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫：為 1 時沒有任何一次繪圖用到底座 | 修改 | 新增；理由同上 |
| `skip_other_unit` 為 0 時每格多畫另一個單位 | ghidra 0x2923D-0x2924B, 0x29340-0x2934E fd2_play_char_intro_slide_in_anim | 修改 | 新增；理由同上 |

## L12-12 1:221ef39595df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0 號單位我方、形態 0；11 號單位 `team` 0、形態 0x60 | run 用 python 讀原版與重建版 CH02 待命快照的單位陣列：0 號 `team` 2、形態 0，11 號 `team` 0、形態 0x60，兩邊前 16 筆完全相同；src src/include/common.h:80-80 | 保留 |  |
| 待機表是形態乘 3，第 0 與第 288 筆 | src src/include/anim.h:41 FIGANI_SHEETS_PER_FORM；data FIGANI.DAT[0]；data FIGANI.DAT[288] | 修改 | 補上「從 0 起算」 |
| 地形底座是 TAI.DAT 第 4 筆，154 欄 | data TAI.DAT[4] | 保留 | 開頭的寬度是 154、高度是 42 |
| `skip_other_unit` 不為 0 時第 4 個參數傳 0，與兩個呼叫者相同；函式不讀它 | ghidra 0x28161-0x2816D fd2_execute_summon_spell_cast；ghidra 0x2C66C-0x2C675 fd2_play_final_chapter_30_ending；ghidra 0x29232-0x29247, 0x29335-0x2934A fd2_play_char_intro_slide_in_anim | 修改 | 補上函式不讀它 |

## L14-14 1:dca660f4b464

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 背景在工作區之前；這個呼叫者先配置背景 | ghidra 0x28B23-0x28B37 fd2_play_full_combat_cinematic；repo tools/timing/spec.md | 修改 | 原寫「呼叫者先配置前者再配置後者」，像是全部呼叫者；六個呼叫者中結局的順序相反，改寫出函式名稱，並標明位址先後是推論 |
| 來源在目的之前時每列多 3 條指令 | ghidra 0x373D2-0x373DD memmove；ghidra 0x11ECE-0x11ED4 fd2_blit_rectangle | 修改 | 原寫「走不同的指令」，補上差在哪裡 |
| 結局的配置順序相反；來源在目的之後的走法由推到畫面執行 | ghidra 0x2C551-0x2C565 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:791-792 fd2_play_final_chapter_30_ending；ghidra 0x291E6-0x291F1, 0x292C3-0x292CD fd2_play_char_intro_slide_in_anim | 修改 | 新增 |

## L16-16 1:3628d74b5e42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 色盤內容影響指令數 | ghidra 0x11D91-0x11D97, 0x11DB9-0x11DBF, 0x11DE1-0x11DEB fd2_set_vga_palette_range | 修改 | 新增；原來沒有提到指紋以外的這項輸入 |
| 兩邊快照的色盤都是 FDOTHER.DAT 第 0 筆，驅動呼叫不會改變它 | data FDOTHER.DAT[0]；run 用 python 讀兩邊 CH02 待命快照中 data_fd2_vga_palette_data_ptr 指到的 768 bytes：都與 FDOTHER.DAT 第 0 筆相同；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫：兩邊每次呼叫的指令數與字串重複次數相同；ghidra 0x29164-0x29356 fd2_play_char_intro_slide_in_anim | 修改 | 新增；說明為什麼不必列入指紋 |

## L18-21 4:c5c78e4e2306

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前兩個參數決定路徑，兩邊的單位陣列相同 | ghidra 0x2918A-0x29191, 0x29232, 0x2927E, 0x29335 fd2_play_char_intro_slide_in_anim；run 用 python 讀原版與重建版 CH02 待命快照的單位陣列：前 16 筆完全相同 | 保留 |  |
| 圖的內容決定解碼的指令數，放圖的緩衝區內容不變 | ghidra 0x4E63D-0x4E6FA fd2_rle_blit_sprite；repo tests/timing/char_intro_slide_in.md | 修改 | 原寫「每個緩衝區在整份規格中內容不變」；工作區與背景其實會被畫上圖，改成只說放圖的緩衝區 |
| 工作區與背景緩衝區不影響指令數 | ghidra 0x291A5-0x291AA, 0x29211-0x2922A, 0x29258-0x29271 fd2_play_char_intro_slide_in_anim；ghidra 0x373D2-0x37415 memmove | 修改 | 原寫「只用來算讀寫的位置」；位址的先後會影響 `memmove`，改寫成每次呼叫的位址都相同、內容不影響指令數 |
| `fd2_blit_indexed_sprite` 的指令數取決於圖與模式，目的地與列距只用來算位址 | ghidra 0x29366-0x29393 fd2_blit_indexed_sprite；ghidra 0x4E656-0x4E68A, 0x4E6EB fd2_rle_blit_sprite | 修改 | 指紋欄補上列距也不列入，與規格區塊的 `arg3:x` 一致 |

## L23-34 12:fe1234201d8f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、三個 `dat`、四個驅動呼叫與兩行 `track` | repo tools/timing/spec.md；data FIGANI.DAT[0]；data FIGANI.DAT[288]；data TAI.DAT[4]；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 4 個驅動呼叫：參數與正文相同，都能執行到返回 | 保留 |  |
