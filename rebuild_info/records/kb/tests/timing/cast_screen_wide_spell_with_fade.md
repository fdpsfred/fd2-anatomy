# tests/timing/cast_screen_wide_spell_with_fade.md

判斷者：agent
commit：306cdfdf7

## L3-3 1:412dd2571e71

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的參數、所在檔案與位址 | src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade；ghidra 0x24618 fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 9 個畫格各等 `delay(5)`，之後 32 步各等 `delay(4)` | ghidra 0x2468D-0x24692, 0x246FF-0x2470C, 0x24724-0x24748 fd2_cast_screen_wide_spell_with_fade | 修改 | 原寫「9 個畫格之間只有」；等待在每一格的最後，最後一格之後也等 |
| 每格的還原、換色、拷到畫面 | ghidra 0x246A2-0x246F3 fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 漸白的每一步寫整個色盤 | ghidra 0x24728-0x24730 fd2_cast_screen_wide_spell_with_fade；ghidra 0x11DF2 fd2_set_vga_palette_range_with_add | 修改 | 原來只說它「也是」照常執行，沒有說它在漸白的迴圈中 |
| 替身以外的函式都照常執行並計入 | repo tests/timing/cast_screen_wide_spell_with_fade.md；repo tools/timing/output.md | 修改 | 原寫「除了重畫單位都照常執行」；漏了另外六個替身 |

## L5-9 4:e3f018ade9e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計時快照不在演出中，從 CH27 待命快照直接呼叫 | repo tools/timing/snapshots.md；ghidra 0x33BB9, 0x33C09, 0x33C66 fd2_chapter_27_init；ghidra 0x252EE fd2_chapter_27_end | 修改 | 補上為什麼直接呼叫、為什麼是 CH27 |
| 選哪一章不影響路徑 | ghidra 0x24658-0x24673 fd2_cast_screen_wide_spell_with_fade；ghidra 0x22046-0x2211A fd2_render_filled_circle_band_anim；ghidra 0x219AD-0x21A99 fd2_render_circle_anim_row；ghidra 0x11EB0-0x11EED fd2_blit_rectangle；ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run | 修改 | 新增；照常執行的函式都沒有讀章號或地圖 |
| 呼叫者實際傳的三組值與位址 | ghidra 0x245BB-0x245BD fd2_chapter_22_end；ghidra 0x336CF-0x336D1 fd2_chapter_23_init；ghidra 0x33CCC-0x33CCE fd2_chapter_28_init；ghidra 0x25836-0x25838 fd2_chapter_30_end；ghidra 0x252DD-0x252DF fd2_chapter_27_end；ghidra 0x33BA6-0x33BA8, 0x33BF9-0x33BFB, 0x33C53-0x33C55 fd2_chapter_27_init；run 以 Ghidra 列出 0x24618 的引用：共 8 個呼叫點，就是這些 | 修改 | 原來 10 與 8 只列兩個沒有名稱的位址，漏了第 28 章開頭與第 30 章結尾，也看不出三組已經涵蓋全部呼叫者 |

## L11-19 8:28faa4094a42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前兩個參數是視窗中的格子，視窗 13 欄 × 8 列 | ghidra 0x24632-0x24646, 0x24664-0x24666 fd2_cast_screen_wide_spell_with_fade；src src/field/chinit.c:1206-1208 | 修改 | 新增；原來沒有說明座標的意義 |
| 格（6, 3）、10 與 8：逐格變寬，沒有裁切 | ghidra 0x246FB fd2_cast_screen_wide_spell_with_fade；ghidra 0x220B4-0x220E3 fd2_render_filled_circle_band_anim；run 依 asm 的式子計算 9 格的半徑與半寬：圓心（156, 88），半徑 10～74、半寬 16～118，都在 312×192 之內 | 修改 | 補上沒有裁切 |
| 同一格、10 與 10：最後一格半徑 90，最上面一列超出視窗 | ghidra 0x21A19-0x21A35 fd2_render_circle_anim_row；run 同上計算：半徑 10～90，圓從圓心列減 89 開始，最後一格是第 -1 列 | 修改 | 補上這一格已經碰到上端 |
| 同一格、2 與 2：小半徑 | run 同上計算：半徑 2～18，沒有裁切 | 修改 | 補上半徑的範圍 |
| 格（0, 0）：左端與上端裁切；格（12, 7）：右端與下端裁切 | ghidra 0x220B8-0x220DB fd2_render_filled_circle_band_anim；ghidra 0x219D0-0x219E5, 0x21A19-0x21A35, 0x21A87-0x21A97 fd2_render_circle_anim_row；run 同上計算：圓心（12, 16）時每格都裁左端、第 2 格起裁上端，圓心（300, 184）時每格都裁右端與下端 | 保留 | |

## L21-29 9:909bc699afde

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 讀 DOS 時間忙等，只等待 | ghidra 0x3DCCD-0x3DD07；repo tools/timing/spec.md | 保留 | |
| `malloc` 配置 0x25680 byte，不檢查回傳值 | ghidra 0x24649-0x24672 fd2_cast_screen_wide_spell_with_fade | 修改 | 原寫的 0x24649 是推入大小的指令，呼叫在 0x2464E |
| 快照的 heap 沒有這麼大的空閒區塊，CRT 以 INT 31h 要記憶體 | ghidra 0x3D51E-0x3D57E __ExpandDGROUP；ghidra 0x3D461-0x3D465；run 走訪 CH27 待命計時快照的 heap：最大的空閒區塊原版 0x23E80 byte、重建版 0x328 byte（組語版的快照），0x52832 的值是 1，走 INT 31h 那一邊 | 修改 | 原寫「heap 不夠時」，沒有說實際上夠不夠 |
| 緩衝區的位址影響 `memmove` 的路徑，兩邊的測試緩衝區都在工作區之後 | ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md；run 讀 CH27 待命計時快照：工作區在原版 0x246018、重建版 0x23E018，測試緩衝區 0 在 0x1000000 | 修改 | 原寫「位址是哪裡不影響路徑」，這不正確：來源在目的之前時多執行 0x373D8-0x373DD 的 3 條指令 |
| `free` 釋放 `malloc` 配置的緩衝區 | ghidra 0x2470E-0x2470F fd2_cast_screen_wide_spell_with_fade；repo tools/timing/spec.md | 修改 | 原寫「上一列的區塊」，要看表的順序才懂；補上不能執行的理由 |
| `fd2_load_spell_sfx_bank` 從 FDOTHER.DAT 讀音效庫，指標只傳給播放函式 | ghidra 0x1D4CB-0x1D4F5 fd2_load_spell_sfx_bank；ghidra 0x111BA-0x112A4 fd2_load_dat_resource；ghidra 0x2462D, 0x2467F, 0x2474A fd2_cast_screen_wide_spell_with_fade | 保留 | |
| `fd2_play_sfx_with_handle` 在音效開啟時進入 AIL，沒有回傳值 | ghidra 0x25A96-0x25B44 fd2_play_sfx_with_handle；ghidra 0x24685-0x2468D fd2_cast_screen_wide_spell_with_fade | 修改 | 補上「音效開啟時」：三個開關任何一個不符就直接返回 |
| `fd2_composite_battle_tile_map` 寫像素與動畫狀態，本函式的路徑不看它們，計數由另一份規格負責 | ghidra 0x11F0F-0x11F1E, 0x11F62-0x11F9A, 0x12132-0x12153, 0x121FA-0x12220 fd2_composite_battle_tile_map；ghidra 0x24673 fd2_cast_screen_wide_spell_with_fade；repo tests/timing/composite_battle_tile_map.md | 修改 | 原寫「只寫快照的像素」；它也改寫翻轉旗標、背景與圖塊動畫的計數和 tick 紀錄 |
| `fd2_composite_all_chars_overlay` 每格呼叫一次，重畫存活的單位，工作量隨動畫相位改變，計數由另一份規格負責 | ghidra 0x22077 fd2_render_filled_circle_band_anim；ghidra 0x127B9-0x127D9 fd2_composite_all_chars_overlay；ghidra 0x127F9-0x12808, 0x128F5-0x12935 fd2_paint_char_sprite_at_world_pos；repo tests/timing/composite_all_chars_overlay.md | 修改 | 原寫「全部單位」；死亡的單位會跳過 |

## L31-31 1:6d422a50d64a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊都以一條 `JMP` 進入相同的結尾，不套用共用結尾紀錄 | ghidra 0x2474F fd2_cast_screen_wide_spell_with_fade；ghidra 0x10B46-0x10B4D；src src/spell/spellcin.c:179 fd2_play_rising_pre_cast_effect；run 反組譯目前建置的 FD2.EXE：兩邊都是 90 條指令、助記符與長度逐條相同，最後的 `JMP` 指向 `fd2_play_rising_pre_cast_effect` 的結尾，8 個 byte 與 0x10B46 相同 | 保留 | 那個函式也在 `src/spell/spellcin.c` |

## L33-35 3:375d5477bb86

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本體的條件跳躍只有固定 9 次與 32 次的迴圈 | ghidra 0x24618-0x2474F fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 圓的列範圍、寬度與裁切取決於圓心與半徑，換色表與像素只當資料讀 | ghidra 0x219AD-0x21A99 fd2_render_circle_anim_row；ghidra 0x2209B-0x2211A fd2_render_filled_circle_band_anim；ghidra 0x4DBA1-0x4DBB3 fd2_apply_palette_remap_run | 保留 | |
| 加亮後超過 0x3F 的分量多執行一或兩條指令，取決於基本色盤；兩邊的色盤相同 | ghidra 0x11E45-0x11E4A, 0x11E71-0x11E76, 0x11E9D-0x11EAB fd2_set_vga_palette_range_with_add；ghidra 0x10129-0x1013E fd2_load_save_and_init_engine；data FDOTHER.DAT[0]；run 讀兩邊 CH27 待命計時快照的色盤：768 byte 都與 FDOTHER.DAT 第 0 筆相同 | 修改 | 新增；原來漏了這個影響指令數、但不在指紋中的輸入 |

## L37-52 16:16af41018219

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH27 待命快照、5 個驅動呼叫、一個 `marker`、六個替身、追蹤的函式與四個參數 | repo tools/timing/spec.md；run 以 `parse_spec` 解析：與正文的兩張表逐項相同 | 保留 | |
