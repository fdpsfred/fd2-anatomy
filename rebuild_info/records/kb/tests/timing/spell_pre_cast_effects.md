# tests/timing/spell_pre_cast_effects.md

判斷者：agent
commit：9f18a9b18

## L3-6 3:9dfffdba3841

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式在 `src/spell/spellcin.c`，參數與位址 | src src/spell/spellcin.c:179-213 fd2_play_rising_pre_cast_effect；src src/spell/spellcin.c:469-530 fd2_play_variant_b_slide_pre_effect；ghidra 0x2189A fd2_play_rising_pre_cast_effect；ghidra 0x21EB1 fd2_play_variant_b_slide_pre_effect | 修改 | 補上函式的位址與參數名 |
| 每格還原 0x25680 byte 的背景、畫圓、把戰場視窗拷到畫面 | ghidra 0x2192E-0x2193A, 0x21955, 0x21962-0x21986 fd2_play_rising_pre_cast_effect；ghidra 0x21F28-0x21F78, 0x21FBC-0x2200C fd2_play_variant_b_slide_pre_effect | 保留 |  |
| 光圈以施法者為中心、10 格、半徑每格加增量、格間沒有等待、每格重畫單位 | ghidra 0x218AF-0x218E6, 0x21920-0x21996 fd2_play_rising_pre_cast_effect | 修改 | 原來沒有說明這個效果是什麼，也漏了每格還會重畫單位 |
| 以游標的格子為中心，9 格、停 200 毫秒、7 格，每格之後 `delay(5)` | ghidra 0x21EC6-0x21EDB, 0x21F10-0x22022 fd2_play_variant_b_slide_pre_effect | 修改 | 原寫「9 格與 7 格之間各只有 `delay(5)`」；等待在每一格的最後，最後一格之後也等，而且兩段之間另有 200 毫秒的停頓 |

## L8-17 8:3195e5691b6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫，各兩次，施法者用 0 號單位 | repo tests/timing/spell_pre_cast_effects.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析規格區塊：快照與四個驅動呼叫和表格相同 | 保留 |  |
| 四組引數與傳它們的呼叫者 | ghidra 0x21AF5-0x21AF9 fd2_cast_spell_0d_variant_b；ghidra 0x22138-0x2213C fd2_cast_spell_0f_variant_b；ghidra 0x2187B-0x21883 fd2_cast_spell_0b_with_prefx；ghidra 0x21ABA-0x21AC2 fd2_cast_spell_0c_with_prefx | 修改 | 原來只寫 `src/spell/spell.c`；改成逐組寫出呼叫者、法術與位址 |
| 法術名稱 | repo assets/proper_nouns.md:417-422 | 修改 | 新增 |
| 其他呼叫者傳的值 | ghidra 0x24972-0x24978, 0x249BE-0x249C4, 0x24A0A-0x24A10 fd2_chapter_23_end；ghidra 0x1519D-0x151A2 fd2_execute_ai_item_use；ghidra 0x21BB5-0x21BB9 fd2_cast_spell_0e_variant_b；ghidra 0x2216F-0x22173 fd2_cast_spell_10_variant_b；run 以 Ghidra 列出兩個入口的引用：6 個與 4 個呼叫點，就是這些 | 修改 | 新增；原來看不出還有沒驅動的引數，也沒有說明為什麼可以不驅動 |

## L19-30 11:ebc3b88be70d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 與 `fd2_blit_rectangle` 照常執行 | repo tests/timing/spell_pre_cast_effects.md；repo tools/timing/spec.md | 保留 |  |
| `delay` 以 INT 21h 讀 DOS 時間忙等，只等待 | ghidra 0x3DCCD-0x3DD07；repo tools/timing/spec.md | 保留 |  |
| `malloc` 配置 0x25680 byte，兩個函式都不檢查回傳值 | ghidra 0x218EA-0x218F9 fd2_play_rising_pre_cast_effect；ghidra 0x21EDE-0x21EED fd2_play_variant_b_slide_pre_effect | 修改 | 原寫的 0x218EA、0x21EDE 是推入大小的指令，呼叫在 0x218EF、0x21EE3 |
| 快照的 heap 沒有這麼大的空閒區塊，CRT 以 INT 31h 要記憶體 | ghidra 0x3D51E-0x3D57E __ExpandDGROUP；ghidra 0x3D461-0x3D465；run 走訪 CH02 待命計時快照的 heap：最大的空閒區塊原版 0x24874 byte、重建版 0x328 byte，0x52832 的值是 1，走 INT 31h 那一邊 | 修改 | 原寫「heap 不夠時」，沒有說實際上夠不夠 |
| 備份區的位址影響 `memmove` 的路徑，兩邊的測試緩衝區都在工作區之後 | ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md；run 讀 CH02 待命計時快照：工作區在原版 0x246018、重建版 0x23E018，測試緩衝區 0 在 0x1000000 | 修改 | 原寫「位址是哪裡不影響走的路徑」，這不正確：來源在目的之前時多執行 0x373D8-0x373DD 的 3 條指令 |
| `free` 釋放備份區 | ghidra 0x21998-0x21999 fd2_play_rising_pre_cast_effect；ghidra 0x22024-0x22025 fd2_play_variant_b_slide_pre_effect | 修改 | 原寫「上一列的區塊」，要看表的順序才懂；補上不能執行的理由 |
| `fd2_composite_battle_tile_map` 在迴圈之前畫進備份區一次，寫像素與動畫狀態，計數由另一份規格負責 | ghidra 0x218F9-0x21914 fd2_play_rising_pre_cast_effect；ghidra 0x21EED-0x21F08 fd2_play_variant_b_slide_pre_effect；ghidra 0x11F0F-0x11F1E, 0x11F62-0x11F9A, 0x12132-0x12153 fd2_composite_battle_tile_map；repo tests/timing/composite_battle_tile_map.md | 修改 | 原寫三個重畫函式「只寫工作區與畫面的像素」；它寫的是備份區，也改寫動畫的計數與 tick 紀錄。原來指到的計數規格也不是它自己的那一份 |
| `fd2_composite_all_chars_overlay` 每格呼叫一次，重畫存活的單位 | ghidra 0x2195D fd2_play_rising_pre_cast_effect；ghidra 0x127B9-0x127D9 fd2_composite_all_chars_overlay；ghidra 0x127F9-0x12808, 0x128F5-0x12935 fd2_paint_char_sprite_at_world_pos；repo tests/timing/composite_all_chars_overlay.md | 修改 | 與別的重畫函式分開寫，指到它自己的計數規格 |
| `fd2_composite_battle_frame` 在迴圈之後重畫一次，工作量隨動畫相位改變 | ghidra 0x219A1-0x219A8 fd2_play_rising_pre_cast_effect；ghidra 0x2202D-0x22041 fd2_play_variant_b_slide_pre_effect；ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame；ghidra 0x12987-0x129E1；repo tests/timing/composite_battle_frame.md | 修改 | 原寫只寫像素、本函式不讀回；它也推進動畫狀態，改寫成真正的理由：之後沒有取決於狀態的分支 |
| 兩個畫圓的函式各由誰呼叫、沒有回傳值，計數各由自己的規格負責 | ghidra 0x21955 fd2_play_rising_pre_cast_effect；ghidra 0x21F4C, 0x21FE0 fd2_play_variant_b_slide_pre_effect；src src/include/gfx.h:795；src src/include/gfx.h:796；repo tests/timing/render_circle_anim_row.md；repo tests/timing/render_filled_circle_band_anim.md | 修改 | 原來只指出前者的規格，漏了後者的 |

## L32-32 1:f01f5eeb5495

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 光圈函式少一條 `JMP`，套用共用結尾紀錄 | ghidra 0x219A8 fd2_play_rising_pre_cast_effect；ghidra 0x10B43-0x10B4D；repo tests/timing/shared_epilogue.tsv:4；run 反組譯目前建置的 FD2.EXE：原版 79 條的最後一條是 `JMP 0x10B43`，前 78 條的助記符與重建版逐條相同，重建版接著是自己的 7 條結尾 | 修改 | 補上套用的理由 |
| 另一個函式兩邊都以一條 `JMP` 進入相同的結尾，不套用 | ghidra 0x22041 fd2_play_variant_b_slide_pre_effect；run 反組譯目前建置的 FD2.EXE：兩邊都是 112 條指令、助記符逐條相同，最後的 `JMP` 指向 `fd2_play_rising_pre_cast_effect` 的結尾，11 個 byte 與 0x10B43 起的相同 | 保留 | 補上原版那條 `JMP` 的位址 |

## L34-37 4:a372ecdd0c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的條件跳躍都只有固定次數的迴圈，參數不影響路徑 | ghidra 0x2189A-0x219A8 fd2_play_rising_pre_cast_effect；ghidra 0x21EB1-0x22041 fd2_play_variant_b_slide_pre_effect | 修改 | 原來沒有說明既然不影響路徑，為什麼還列入指紋 |
| 半徑與增量用在哪些指令 | ghidra 0x2194C, 0x2198E fd2_play_rising_pre_cast_effect；ghidra 0x21F46, 0x21F80, 0x21FA0, 0x21FDA fd2_play_variant_b_slide_pre_effect | 修改 | 原寫兩個參數都「傳給畫圓的函式（0x21F46、0x21F80）」；0x21F80 是把增量加到半徑，增量沒有傳出去 |
| 施法者索引只用來算圓心 | ghidra 0x218AF-0x218E6 fd2_play_rising_pre_cast_effect | 保留 |  |

## L39-56 18:230707b3f293

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、4 個驅動呼叫、一個 `marker`、七個替身、追蹤的函式與參數、一個共用結尾 | repo tools/timing/spec.md；run 以 `parse_spec` 解析：與正文的表逐項相同 | 保留 |  |
