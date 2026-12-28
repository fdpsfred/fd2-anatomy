# 兩個施法前效果的逐次呼叫計數

`src/spell/spellcin.c` 的兩個施法前效果是時序敏感的一般 C 函式。它們的每個畫格都把備份的背景搬回工作區（`memmove` 0x25680 byte）、畫圓、把戰場視窗拷到畫面（`fd2_blit_rectangle`），所以每一格的長度取決於執行的指令數：

- `fd2_play_rising_pre_cast_effect(caster_idx, radius, radius_step)`（原版 0x2189A）：以施法者為中心的光圈，共 10 格，半徑每格加 `radius_step`，格與格之間沒有等待（0x21920-0x21996）。每格畫圓之後還重畫一次單位。
- `fd2_play_variant_b_slide_pre_effect(radius, radius_step)`（原版 0x21EB1）：以游標所在的格子為中心的光圈，先畫 9 格，半徑每格加 `radius_step`；停 200 毫秒後，再以最後的半徑換 7 張換色表畫 7 格。每一格之後只有 `delay(5)`（0x21F84-0x21F86、0x22014-0x22016）。

計時快照不在施法過程中，所以從 CH02 待命快照直接呼叫，兩個函式各兩次。引數取呼叫者實際傳的值，施法者用 0 號單位：

| 呼叫 | 傳這組值的呼叫者 |
| --- | --- |
| `fd2_play_variant_b_slide_pre_effect(1, 2)` | `fd2_cast_spell_0d_variant_b`（治療術，0x21AF5-0x21AF9） |
| `fd2_play_variant_b_slide_pre_effect(8, 4)` | `fd2_cast_spell_0f_variant_b`（再生術，0x22138-0x2213C） |
| `fd2_play_rising_pre_cast_effect(0, 0xF, 10)` | `fd2_cast_spell_0b_with_prefx`（地震術，0x2187B-0x21883） |
| `fd2_play_rising_pre_cast_effect(0, 0x1E, 0x10)` | `fd2_cast_spell_0c_with_prefx`（裂地術，0x21ABA-0x21AC2） |

`fd2_chapter_23_end` 也傳後兩組的半徑與增量（0x24972-0x24978、0x249BE-0x249C4、0x24A0A-0x24A10）。其他呼叫者傳的值（回復術 2、4，神恩術 6、6，`fd2_execute_ai_item_use` 0x50、−4）不另外驅動：畫圓的函式不執行，這兩個函式自己的路徑不看引數。

`memmove` 與 `fd2_blit_rectangle` 照常執行並計入，下列函式不執行：

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫這兩個函式讀的狀態 |
| `malloc` | 回傳測試緩衝區 0 | 配置 0x25680 byte 的背景備份（0x218EF、0x21EE3）；兩邊計時快照的 heap 都沒有這麼大的空閒區塊，CRT 會以 INT 31h 要記憶體，模擬器停在那裡。兩個函式都不檢查回傳值。`memmove` 依來源與目的位址的先後選擇路徑（0x373D2-0x373DD），測試緩衝區在兩邊都位於工作區之後，所以走同一條路徑；遊戲中的備份區若在工作區之前，每次還原會多執行 3 條指令 |
| `free` | 無 | 釋放 `malloc` 配置的備份區（0x21999、0x22025），測試緩衝區不在 heap 中 |
| `fd2_composite_battle_tile_map` | 無 | 迴圈之前把沒有單位的戰場畫進備份區一次（0x21914、0x21F08）。它寫像素與圖塊、背景動畫的狀態，這兩個函式的路徑都不看它們；工作量隨 BIOS tick 推進的動畫相位改變，兩邊快照的 tick 不同。計數由 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 負責 |
| `fd2_composite_all_chars_overlay` | 無 | `fd2_play_rising_pre_cast_effect` 每格呼叫一次（0x2195D），重畫全部存活的單位；工作量同樣隨動畫相位改變。計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責 |
| `fd2_composite_battle_frame` | 無 | 迴圈之後重畫整個戰場一次（0x219A3、0x2202F），工作量同樣隨動畫相位改變；它之後不再有取決於狀態的分支。它裡面的繪圖函式的計數由 [`composite_battle_frame.md`](composite_battle_frame.md) 負責 |
| `fd2_render_circle_anim_row` | 無 | `fd2_play_rising_pre_cast_effect` 畫圓的函式（0x21955），沒有回傳值，計數由 [`render_circle_anim_row.md`](render_circle_anim_row.md) 負責 |
| `fd2_render_filled_circle_band_anim` | 無 | `fd2_play_variant_b_slide_pre_effect` 畫圓的函式（0x21F4C、0x21FE0），沒有回傳值，計數由 [`render_filled_circle_band_anim.md`](render_filled_circle_band_anim.md) 負責 |

`fd2_play_rising_pre_cast_effect` 套用共用結尾紀錄：原版以 0x219A8 的 `JMP 0x10B43` 進入共用的結尾，重建版有自己的結尾，少這一條 `JMP`。`fd2_play_variant_b_slide_pre_effect` 不套用：原版以 0x22041 的 `JMP` 進入同一個結尾，重建版的它也以一條 `JMP` 進入同一個檔中 `fd2_play_rising_pre_cast_effect` 的相同結尾，兩邊的條數本來就相等。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_variant_b_slide_pre_effect` | 兩個參數的值 | 路徑其實與參數無關：條件跳躍只有固定 9 次與 7 次的迴圈（0x21F91、0x22022），半徑只傳給畫圓的函式（0x21F46、0x21FDA），增量只用來加減半徑（0x21F80、0x21FA0）。列入是為了區分兩次呼叫 |
| `fd2_play_rising_pre_cast_effect` | 三個參數的值 | 路徑其實與參數無關：條件跳躍只有固定 10 次的迴圈（0x21996），施法者索引只用來算圓心（0x218AF-0x218E6），半徑與增量只用來算傳給畫圓函式的半徑（0x2194C、0x2198E）。列入是為了區分兩次呼叫 |

```timing
snapshots idle 2
call fd2_play_variant_b_slide_pre_effect 1 2
call fd2_play_variant_b_slide_pre_effect 8 4
call fd2_play_rising_pre_cast_effect 0 0xf 10
call fd2_play_rising_pre_cast_effect 0 0x1e 0x10
marker delay
stub malloc eax=buf0
stub free
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_composite_battle_frame
stub fd2_render_circle_anim_row
stub fd2_render_filled_circle_band_anim
track fd2_play_variant_b_slide_pre_effect arg0:v arg1:v
track fd2_play_rising_pre_cast_effect arg0:v arg1:v arg2:v
epilogue fd2_play_rising_pre_cast_effect
```
