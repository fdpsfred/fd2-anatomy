# tests/timing/apply_palette_remap_run.md

判斷者：agent
commit：db8d97591

## L3-3 1:8ad6ca84bbd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、三個參數；把連續 `byte_count` 個像素經換色表就地替換 | ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run；src src/gfx/palette.c:385-424 fd2_apply_palette_remap_run | 修改 | 只補上函式的位址 |
| 指令只取決於 `byte_count`：它是 `LOOP` 的次數，除此之外沒有分支 | ghidra 0x4DBA4, 0x4DBAE-0x4DBB3 fd2_apply_palette_remap_run | 修改 | 只改語句：原寫「迴圈內沒有分支」，但 `LOOP` 本身就是分支 |
| 換色表與緩衝區的內容只當資料讀寫，不影響路徑 | ghidra 0x4DBAE-0x4DBB2 fd2_apply_palette_remap_run | 保留 | |

## L5-9 4:bb92aa33266f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者只有 `fd2_render_circle_anim_row` 與 `fd2_render_filled_circle_band_anim` | ghidra 0x21A10 fd2_render_circle_anim_row；ghidra 0x2210B fd2_render_filled_circle_band_anim；src src/gfx/rndscene.c:1018-1060 fd2_render_circle_anim_row；src src/gfx/rndscene.c:1098-1143 fd2_render_filled_circle_band_anim | 修改 | 補上呼叫點與「光柱」 |
| 法術、AI 使用道具與劇情過場會播放這些特效 | ghidra 0x21AC2 fd2_cast_spell_0c_with_prefx；ghidra 0x21AF9 fd2_cast_spell_0d_variant_b；ghidra 0x151A2 fd2_execute_ai_item_use；ghidra 0x24A10 fd2_chapter_23_end；ghidra 0x33CE2 fd2_chapter_28_init；ghidra 0x33FA6 fd2_cinematic_warp_char_to_tile | 修改 | 原寫「只在法術的圓形特效中被呼叫」；沿呼叫者往上查，AI 使用道具與章節開場、結尾的過場也會播放 |
| 計時快照停在等指令或顯示移動範圍的時候，這時沒有特效，所以直接呼叫 | repo tools/emu/battlesnap.py:4-14；ghidra 0x21955 fd2_play_rising_pre_cast_effect；ghidra 0x21F4C, 0x21FE0 fd2_play_variant_b_slide_pre_effect；ghidra 0x22388 fd2_animate_warp_teleport_char；ghidra 0x225F6 fd2_animate_warp_light_rise；ghidra 0x226A1 fd2_animate_warp_light_fade_out；ghidra 0x246C7 fd2_cast_screen_wide_spell_with_fade | 修改 | 原寫「兩種計時快照都不會呼叫到」而沒有理由 |
| 函式不讀遊戲狀態，只用一張快照 | ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run；repo tests/timing/_index.md | 保留 | |
| 第 i 張換色表在 `base + [base + 6 + i*4]` | ghidra 0x21920-0x2192C fd2_play_rising_pre_cast_effect；data FDOTHER.DAT[3] | 保留 | |
| 整組是 `FDOTHER.DAT[3]`，共 23 張 | ghidra 0x25CB1-0x25CC6 main；data FDOTHER.DAT[3]；run 自寫腳本：檔頭的張數是 23、相鄰兩張相距 256 bytes，原版 CH01 待命快照中這個指標所指的內容與第 3 筆整筆相同 | 修改 | 原來只寫「共 10 張」，看起來像整組只有 10 張；補上來源與總張數 |
| 這些特效只用第 0～9 張，規格各呼叫一次 | ghidra 0x2191C-0x21996 fd2_play_rising_pre_cast_effect；ghidra 0x21F10-0x22022 fd2_play_variant_b_slide_pre_effect；ghidra 0x225AB-0x22637 fd2_animate_warp_light_rise；ghidra 0x2266C-0x226E3 fd2_animate_warp_light_fade_out；ghidra 0x2468D-0x2470C fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 緩衝區是工作區 + 0x8088 的第一列，兩個呼叫者都由這裡起算 | ghidra 0x219F1-0x21A05 fd2_render_circle_anim_row；ghidra 0x220E5-0x220F9 fd2_render_filled_circle_band_anim；src src/include/gfx.h:49 | 修改 | 原來只寫與 `fd2_render_circle_anim_row` 相同；另一個呼叫者也相同 |
| 0x138 是整列寬度與左右裁切後的最大長度，遊戲會傳這個值 | ghidra 0x219CC-0x219EB, 0x21A87-0x21A99 fd2_render_circle_anim_row；ghidra 0x220B2-0x220E3 fd2_render_filled_circle_band_anim；run 自寫腳本以各呼叫者的半徑序列與 13 個圓心欄位算每一列的長度：最大值是 312 | 修改 | 原寫「`fd2_render_circle_anim_row` 的右界」；補上它是最大長度而且遊戲會傳 |
| 長度 1 只為了涵蓋迴圈的邊界，遊戲不會傳；圓心在畫面內時最短是 2 個像素 | ghidra 0x219CC-0x219EB, 0x21A46-0x21A99 fd2_render_circle_anim_row；ghidra 0x2209F-0x220E3 fd2_render_filled_circle_band_anim；ghidra 0x501F0；ghidra 0x50208；ghidra 0x21AF5-0x21AF9 fd2_cast_spell_0d_variant_b；run 同上的腳本：最小值是 2（半徑 1、水平比例 1.6） | 修改 | 原寫「涵蓋圓的上下端只換一個像素的列」是錯的：長度是圓心左右兩半相加，最上與最下一列也至少有 2 個像素 |
| 先換色才遞減計數，長度 0 會執行 2^32 次，不列入 | ghidra 0x4DBAE-0x4DBB3 fd2_apply_palette_remap_run | 修改 | 新增：說明為什麼沒有長度 0 的呼叫 |

## L11-15 4:e343bc32661f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `byte_count`；換色表與緩衝區的位址兩邊不同而且不影響路徑，不列入 | ghidra 0x4DBA1-0x4DBB3 fd2_apply_palette_remap_run；repo tests/timing/_index.md | 保留 | |

## L17-31 15:999e18940b7b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、第 0～9 張表各以 0x138 呼叫一次、第 0 張再以 1 呼叫一次，與指紋項 | ghidra 0x4DBA1-0x4DBA7 fd2_apply_palette_remap_run；data FDOTHER.DAT[3]；repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀入並逐行對照：十個位移是 6 + 4 × i，參數順序與 asm 相同 | 保留 | |
