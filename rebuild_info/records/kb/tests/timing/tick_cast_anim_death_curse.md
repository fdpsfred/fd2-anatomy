# tests/timing/tick_cast_anim_death_curse.md

判斷者：agent
commit：01780eb35

## L3-3 1:af7ceebe8930

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個參數、所在的檔案與原版位址 | src src/anim/anisummn.c:94-96 fd2_tick_cast_anim_death_curse；ghidra 0x275D6 fd2_tick_cast_anim_death_curse | 保留 | |
| 法術施放演出處理表的第 9 項，咒殺術 | ghidra 0x523DD data_fd2_battle_spell_cast_cinematic_phase_handler_table；src src/include/common.h:615；src src/table/btltab.c:268 | 修改 | 補上從 0 起算，避免讀成第九個 |
| 每個畫格呼叫兩次，之後才拷到 VGA 並等 1 個 BIOS tick | ghidra 0x2AD13, 0x2AC8E, 0x2AC98-0x2ACBC, 0x2ADC2, 0x2AEB6, 0x2AF8D, 0x2AF97-0x2AFC4, 0x2B23B, 0x2B1B6, 0x2B1C0-0x2B1E4 fd2_play_spell_cast_sequence；ghidra 0x17AB7-0x17ADD | 保留 | 另一個用處理表的 0x2BA22 只在一次打多個目標時執行；咒殺術的範圍欄是 0，只有一個目標 |
| 時序敏感的一般 C 函式 | ghidra 0x275D6-0x275DB fd2_tick_cast_anim_death_curse；repo rebuild_info/records/functions/fd2_tick_cast_anim_death_curse.md | 保留 | 有堆疊探測開頭 |
| 執行的指令取決於哪些輸入 | ghidra 0x275E0, 0x27617, 0x2767B, 0x2769F, 0x276B5, 0x276D9, 0x276DE fd2_tick_cast_anim_death_curse；ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite | 修改 | 原來漏了 0x2767B：計數在那裡選要畫的精靈，也就決定了解碼的指令 |

## L5-5 1:16a3d13ba582

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈表是 FDOTHER.DAT 第 44 筆，31 個精靈，是遊戲為這個法術載入的那一筆 | data FDOTHER.DAT[44]；ghidra 0x525CB；ghidra 0x2AAB2-0x2AAE8 fd2_play_spell_cast_sequence；src src/include/rsrc.h:79 | 保留 | 敵方的表第 9 格是 0x2C；資源開頭的精靈數是 0x1F |
| 列距 0x280 是繪圖階段的列距 | ghidra 0x2ACFF, 0x2AC7A, 0x2ADA5, 0x2AE99, 0x2AF79, 0x2B1A2, 0x2B227 fd2_play_spell_cast_sequence | 保留 | |
| 階段 0、3、6 呼叫者推入 0x140，函式不讀 | ghidra 0x2AC11, 0x2B0A5, 0x2B152 fd2_play_spell_cast_sequence；ghidra 0x275E0-0x2760B fd2_tick_cast_anim_death_curse | 修改 | 原來沒有說明規格在這三個階段也用 0x280，與遊戲傳的值不同；補上為什麼沒有影響 |

## L7-15 9:0595a418f8a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 階段 0：清旗標、計數設 1，回傳 0x14 | ghidra 0x275E9-0x275FC fd2_tick_cast_anim_death_curse | 保留 | |
| 階段 1、7 各兩次，旗標 0 與 1 各一次 | ghidra 0x2760D-0x27647 fd2_tick_cast_anim_death_curse；run 以 Unicorn 對原版 CH02 待命快照執行規格的 20 個驅動呼叫：兩個階段都是第一次畫精靈 0、第二次不畫 | 保留 | |
| 階段 2、8、9 回傳 0；遊戲只傳 0～8 | ghidra 0x2766B, 0x276E9 fd2_tick_cast_anim_death_curse；ghidra 0x2AC0F, 0x2ACFD, 0x2AC78, 0x2B0A3, 0x2ADA3, 0x2AE97, 0x2AF77, 0x2B150, 0x2B225, 0x2B1A0 fd2_play_spell_cast_sequence | 修改 | 補上 9 不是遊戲會傳的值 |
| 階段 3、6 直接回傳畫格數 | ghidra 0x275FD-0x2760B fd2_tick_cast_anim_death_curse | 修改 | 補上兩個值 0x3C 與 0x14 |
| 階段 4 每次都畫精靈 0 | ghidra 0x27648-0x27667 fd2_tick_cast_anim_death_curse | 保留 | |
| 階段 5 的八個計數各涵蓋什麼 | ghidra 0x27671-0x276EB fd2_tick_cast_anim_death_curse；run 以 Unicorn 對原版 CH02 待命快照執行規格的 20 個驅動呼叫：計數 6 與 0x24 各播一個音效，0x0F、0x2B 回傳 0，0x10、0x24、0x2A 回傳 1，0x3C 畫精靈 30，本函式沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 保留 | |
| 階段 0x100 被當成階段 0 | ghidra 0x275E0 fd2_tick_cast_anim_death_curse；run 以 Unicorn 對原版 CH02 待命快照執行規格的 20 個驅動呼叫：最後一個回傳 0x14，計數變回 1 | 修改 | 補上理由（只讀低 byte）與遊戲不會傳這個值 |

## L17-17 1:5b1e5c1c67bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各個計數怎麼來的 | run 以 Unicorn 對原版 CH02 待命快照執行規格的 20 個驅動呼叫：每次呼叫前後的計數與正文相同；repo tests/timing/tick_cast_anim_death_curse.md | 修改 | 原寫計數都以 `set` 寫入，不正確：1 來自階段 0，0x10 與 0x2B 是前一次呼叫加 1 的結果 |
| 都是一段 0x3C 畫格的演出中會出現的值 | ghidra 0x275F0, 0x27602, 0x276CC fd2_tick_cast_anim_death_curse；ghidra 0x2B0C2, 0x2AFCD fd2_play_spell_cast_sequence | 保留 | 計數依序是 1～0x3C |

## L19-19 1:a747a3165569

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個音效函式設為替身的理由 | ghidra 0x25AA4-0x25B38 fd2_play_sfx_with_handle；ghidra 0x25B53-0x25BE7 fd2_play_sfx_sample_from_bank；run 讀原版 CH02 待命快照：0x53EF1（音效驅動旗標）是 0，0x5411F（音效庫指標）是 0 | 修改 | 原寫直接「呼叫音效驅動」；這張快照沒有音效驅動，函式在第一個檢查就返回，所以改成有驅動時才進入 |
| 沒有回傳值，本函式不讀它們留下的狀態 | src src/audio/audio.c:181-207 fd2_play_sfx_with_handle；ghidra 0x276AE-0x276D2 fd2_tick_cast_anim_death_curse | 保留 | |
| `fd2_blit_indexed_sprite` 照常執行並計入 | repo tools/timing/output.md；ghidra 0x27636, 0x2765D, 0x27690 fd2_tick_cast_anim_death_curse | 保留 | |

## L21-28 7:1fa902fa5bdd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `caster_unit_id` 不讀 | ghidra 0x275D6-0x276EB fd2_tick_cast_anim_death_curse | 保留 | |
| `sprite_sheet`、`dst_origin` 原樣傳給繪圖函式，為什麼取位址記號 | ghidra 0x27626, 0x27632, 0x27653, 0x27659, 0x27677, 0x2768C fd2_tick_cast_anim_death_curse；ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite；repo tools/timing/timing.py:411-421 | 修改 | 原寫兩者的內容都來自同一個檔案，只有精靈表是；目的緩衝區只被寫入，內容不影響執行的指令 |
| `dst_stride` 原樣傳出，`phase` 決定分支 | ghidra 0x27622, 0x2764F, 0x27673, 0x275E0-0x2766B fd2_tick_cast_anim_death_curse | 保留 | |
| 翻轉旗標與畫格計數的用途 | ghidra 0x27617, 0x2767B, 0x2769F-0x276E1 fd2_tick_cast_anim_death_curse；src src/anim/anisummn.c:1476-1484 | 修改 | 只改語句，寫明哪一個位址屬於哪一個變數 |

## L30-61 32:23e76d649457

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、精靈表與 20 個驅動呼叫，中間的 `set` | repo tools/timing/spec.md；data FDOTHER.DAT[44]；run 以 Unicorn 對原版 CH02 待命快照執行規格的 20 個驅動呼叫：階段與計數的順序都與正文的表相同 | 保留 | |
| 兩個替身 | ghidra 0x276AE, 0x276C4 fd2_tick_cast_anim_death_curse | 保留 | |
| 指紋涵蓋全部 5 個參數與兩個 1 byte 的狀態全域 | ghidra 0x540FA data_fd2_battle_cast_anim_death_curse_hit_frame_counter；ghidra 0x540FB data_fd2_battle_cast_anim_death_curse_alternating_blit_toggle；repo tools/timing/spec.md | 保留 | 與正文的指紋表相同 |
