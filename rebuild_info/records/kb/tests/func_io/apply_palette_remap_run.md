# tests/func_io/apply_palette_remap_run.md

判斷者：agent
commit：925cbca26

## L3-3 1:7461a41e9abc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；把連續 `byte_count` 個像素經換色表就地替換 | ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run；src src/gfx/palette.c:385-424 fd2_apply_palette_remap_run | 修改 | 補上所在檔案與位址；原來只寫了呼叫者的檔案 |
| 呼叫者只有 `fd2_render_circle_anim_row` 與 `fd2_render_filled_circle_band_anim` | ghidra 0x21A10 fd2_render_circle_anim_row；ghidra 0x2210B fd2_render_filled_circle_band_anim；src src/gfx/rndscene.c:1018-1060 fd2_render_circle_anim_row；src src/gfx/rndscene.c:1098-1143 fd2_render_filled_circle_band_anim | 修改 | 補上呼叫點與「光柱」 |
| 法術、AI 使用道具與劇情過場的程式都會呼叫這些特效 | ghidra 0x21AC2 fd2_cast_spell_0c_with_prefx；ghidra 0x151A2 fd2_execute_ai_item_use；ghidra 0x24A10 fd2_chapter_23_end；ghidra 0x33CE2 fd2_chapter_28_init；ghidra 0x33FA6 fd2_cinematic_warp_char_to_tile | 修改 | 原寫「只在法術的圓形特效中被呼叫」；沿呼叫者往上查，AI 使用道具與章節開場、結尾的過場也會呼叫 |

## L5-9 4:fe3fcf8d2b47

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入取自 CH02 顯示移動範圍的快照，都是遊戲的資料 | repo tests/func_io/apply_palette_remap_run.md；run 自寫腳本讀原版的 range ch02 快照：章、回合與狀態符合，快照記錄的 EXE 雜湊與遊戲檔相同 | 修改 | 刪掉「與計數規格相同」：計數規格用的是 CH02 待命快照，相同的只是取資料的寫法 |
| 整組換色表就是 `FDOTHER.DAT[3]`，共 23 張；第 i 張在 `base + [base + 6 + i*4]` | data FDOTHER.DAT[3]；ghidra 0x21922-0x2192C fd2_play_rising_pre_cast_effect；run 自寫腳本比對快照：指標指向的 5990 bytes 與第 3 筆整筆相同，檔頭的張數是 23，相鄰兩張相距 256 bytes | 修改 | 補上來自哪個遊戲檔與總張數；原來只寫「共 10 張」，看起來像檔案中只有 10 張 |
| 這些特效只用第 0～9 張 | ghidra 0x2191C-0x21996 fd2_play_rising_pre_cast_effect；ghidra 0x21F10-0x22022 fd2_play_variant_b_slide_pre_effect；ghidra 0x225AB-0x22637 fd2_animate_warp_light_rise；ghidra 0x2266C-0x226E3 fd2_animate_warp_light_fade_out；ghidra 0x2468D-0x2470C fd2_cast_screen_wide_spell_with_fade；ghidra 0x22376-0x22388 fd2_animate_warp_teleport_char | 保留 | 各迴圈的張號是 0～9、9～1 與 3～9、5～0、0～9、9～1；傳送動畫中間單獨畫的一格沿用上升動畫回傳的那張 |
| 索引一定在 0～0xFF，每張複製 0x100 bytes | ghidra 0x4DBAC-0x4DBB3 fd2_apply_palette_remap_run | 保留 | |
| 緩衝區是工作區 + 0x8088 的第一列，兩個呼叫者都由這裡起算；複製 0x138 bytes | ghidra 0x219F1-0x21A05 fd2_render_circle_anim_row；ghidra 0x220E5-0x220F9 fd2_render_filled_circle_band_anim；src src/include/gfx.h:49 | 修改 | 原來只寫與 `fd2_render_circle_anim_row` 相同；另一個呼叫者也相同 |
| 從同一個位址讀出再寫回，是輸入也是輸出 | ghidra 0x4DBA7-0x4DBB2 fd2_apply_palette_remap_run | 保留 | |
| 0x138 是整列寬度，也是左右裁切後的最大長度，遊戲會傳這個值 | ghidra 0x219CC-0x219EB, 0x21A87-0x21A99 fd2_render_circle_anim_row；ghidra 0x220B2-0x220E3 fd2_render_filled_circle_band_anim；ghidra 0x21ABA-0x21AC2 fd2_cast_spell_0c_with_prefx；run 自寫腳本以真實的半徑序列算每一列的長度：半徑從 0x1E 起每格加 0x10 的特效會出現 312 | 修改 | 補上「遊戲會傳這個值」與它是裁切後的最大值 |
| 長度 1 只為了涵蓋迴圈邊界，遊戲不會傳；圓心在畫面內時最短是 2 個像素 | ghidra 0x219CC-0x219EB, 0x21A46-0x21A99 fd2_render_circle_anim_row；ghidra 0x2209F-0x220E3 fd2_render_filled_circle_band_anim；ghidra 0x501F0；ghidra 0x50208；ghidra 0x21AF5-0x21AF9 fd2_cast_spell_0d_variant_b；run 自寫腳本對 13 個圓心欄位與各呼叫者的半徑序列算每一列的長度：沒有 1，最小值是 2（半徑 1、比例 1.6） | 修改 | 原寫「涵蓋圓的上下端只換一個像素」是錯的：長度是圓心左右兩半相加，水平又放大 1.2 或 1.6 倍，最上與最下一列也至少有 2 個像素 |

## L11-11 1:6c74aca3c604

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 迴圈內沒有分支；先換色才遞減計數，長度 0 會執行 2^32 次 | ghidra 0x4DBAE-0x4DBB3 fd2_apply_palette_remap_run；src src/gfx/palette.c:385-395 fd2_apply_palette_remap_run | 修改 | 新增：說明案例已涵蓋所有路徑，以及為什麼沒有長度 0 的案例 |

## L13-13 1:5b40b206e14e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，EAX 留著最後一個像素的新色號，不比對 | ghidra 0x4DBAC-0x4DBB8 fd2_apply_palette_remap_run；ghidra 0x21A10-0x21A23 fd2_render_circle_anim_row；ghidra 0x2210B-0x2211A fd2_render_filled_circle_band_anim；repo tools/func_io/func_io.py:624-641 | 修改 | 補上 EAX 的內容與「不比對」；兩個呼叫者都不讀它 |

## L15-62 48:0c2738e8f3bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 顯示移動範圍快照、回傳值不比、11 個案例的換色表位移、緩衝區與長度 | repo tools/func_io/func_io.py:121-255；data FDOTHER.DAT[3]；run 以 `func_io.py` 的 `parse_spec` 解析並逐行對照：`table0`～`table9` 的位移是 6 + 4 × i，`single` 用第 0 張與長度 1，十張表對這一列換出的結果各不相同，每張至少改變 290 個像素 | 保留 | |
