# tests/func_io/palette_cycle_anim.md

判斷者：agent
commit：3c7436b1b

## L3-3 1:cd860cc8dcec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 差值至少 2 才前進一格，改寫 DAC 0xE0～0xEF 共 16 項，讀表中位移「畫格索引 × 3」起的 48 byte | ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim；src src/gfx/palette.c:219-248 fd2_update_palette_cycle_anim | 修改 | 原寫「比上一次前進時晚了至少 2 個 tick」；比的是 16 位元無號差值，午夜歸零後 tick 變小也會前進。並註明位移從 0 起算 |
| RGB 表是 93 byte 的唯讀表，兩邊相同，由工具的輸入檢查比對 | ghidra 0x60003 data_fd2_animation_palette_cycle_rgb_table；src src/table/anitab.c:97-106 data_fd2_animation_palette_cycle_rgb_table；repo tools/func_io/func_io.py:707-737；run 自寫腳本讀 CH01 待命快照：原版表的 93 byte 在 C 版與正式建置的快照中都找得到，恰好一處 | 修改 | 原寫「live-in 檢查」，改用工具文件的名稱「輸入檢查」 |
| 沒有參數與緩衝區 | ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim；src src/include/gfx.h:775 | 保留 | |

## L5-5 1:059a310fbeab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑只取決於 tick、上一次的 tick 與畫格索引；各指令的位址與作用 | ghidra 0x4DFCE-0x4DFEF fd2_update_palette_cycle_anim；ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；ghidra 0x60000 data_fd2_animation_palette_cycle_last_tick；ghidra 0x60002 data_fd2_animation_palette_cycle_frame_idx | 修改 | 補上「小於 2 時」跳走，原來沒有寫 JB 的條件 |
| 兩邊快照的值不同，所以以 `bda`、`set` 寫入 | run 自寫腳本讀 CH01 待命快照的 0x46C 與兩個全域：原版、C 版、正式建置的 tick 都不同；repo tools/func_io/func_io.py:362-370 | 保留 | |
| tick 介於 0 與 0x1800AF 之間 | ext IBM PC BIOS 的 INT 1Ah：計時器一天 0x1800B0 個 tick 後歸零 | 保留 | |
| 上一次的 tick 是先前讀到的 tick 的低 16 位元，畫格索引在 0～15 | ghidra 0x4DFE0-0x4DFEF, 0x4E023-0x4E028 fd2_update_palette_cycle_anim；run 以 Ghidra 列出 0x60000 與 0x60002 的引用：只有這個函式讀寫 | 保留 | |
| 0x028D 與畫格 9 的來源 | run 自寫腳本讀兩份原版 CH01 待命快照：一份的 tick 是 0x028D、上一次的 tick 是 0x028D、畫格是 9，另一次拍攝的是 0x028C、0x028B、8 | 修改 | 原寫「0x028D 是原版 CH01 待命快照中的 tick」，像是固定的值；重拍後就不同。並補上畫格 9 的來源 |

## L7-13 7:5a1a590e905d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `early_same_tick`、`early_one_tick`：差 0 與差 1 都提早返回，不改寫兩個全域、不送出 OUT | ghidra 0x4DFD3-0x4DFDE, 0x4E02E-0x4E030 fd2_update_palette_cycle_anim；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 修改 | 「不寫任何東西」改成「不改寫兩個全域」：PUSHAD 仍會寫堆疊 |
| `advance_then_early`：畫格 9 變 0x0A，從位移 30 起送出 16 項、共 64 次 OUT，存回重新讀到的 tick；再呼叫一次提早返回 | ghidra 0x4DFE0-0x4E028 fd2_update_palette_cycle_anim；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 修改 | 「第 30 byte」改成「位移 30」，避免誤讀成從 1 起算；「確認存回的是 tick」改成確認有更新上一次的 tick：兩次讀到的 tick 相同，分不出存回的是哪一次讀到的值 |
| `wrap`：遞增成 0x10 後歸 0，從位移 0 起送出 64 次 OUT | ghidra 0x4DFE6-0x4DFEF, 0x4E009-0x4E021 fd2_update_palette_cycle_anim；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 修改 | 「第 0 byte」改成「位移 0」 |
| `last_frame_tick_carry`：差值 2，畫格 0x0E 變 0x0F，讀位移 45～92，到 93 byte 表的最後一個 byte | ghidra 0x4DFD3-0x4E021 fd2_update_palette_cycle_anim；ghidra 0x60003 data_fd2_animation_palette_cycle_rgb_table；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 修改 | 「第 45～92 byte」改成「位移 45～92」；「剛從 0xFFFF 進位」改成「已從」，因為 tick 是進位後再多 1 |
| `early_tick_carry`：差值 1，提早返回 | ghidra 0x4DFD3-0x4DFDE fd2_update_palette_cycle_anim；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 保留 | |
| `midnight_reset`：差值 0xFF51，無號比較會前進，畫格 3 變 4；有號比較會提早返回 | ghidra 0x4DFD3-0x4DFDE fd2_update_palette_cycle_anim；ext IBM PC BIOS 的 INT 1Ah：計數到 0x1800B0 時歸零；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 保留 | |

## L15-15 1:c02885c825ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，原版保存全部暫存器 | ghidra 0x4DFCC-0x4DFCD, 0x4E02E-0x4E030 fd2_update_palette_cycle_anim；src src/include/gfx.h:775 | 修改 | 原來只寫 PUSHAD／POPAD，補上外層的 PUSH EBP 與 POP EBP |
| 兩個全域的寫入由工具依名稱比對，另以 `global` 讀出結束時的值；`fd2_read_bios_midnight_tick` 照常執行 | repo tools/func_io/func_io.py:624-650,707-715；ghidra 0x4DFCE, 0x4E023 fd2_update_palette_cycle_anim | 保留 | |

## L17-58 42:e45a5aa6c869

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、回傳值不比、兩個全域的長度、7 個案例的 tick 與全域的值 | src src/gfx/palette.c:14 data_fd2_animation_palette_cycle_last_tick；src src/gfx/palette.c:22 data_fd2_animation_palette_cycle_frame_idx；repo tools/func_io/func_io.py:121-255；run 自寫腳本以 `func_io.py` 的 `parse_spec` 解析規格，逐案例算差值、畫格、讀表範圍與 OUT 次數，與正文相同 | 保留 | |
