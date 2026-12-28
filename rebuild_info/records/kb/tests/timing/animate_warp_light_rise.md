# tests/timing/animate_warp_light_rise.md

判斷者：agent
commit：bdd6dcfad

## L3-3 1:dcef0c650ed5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個參數的名稱、檔案、位址 | ghidra 0x22547 fd2_animate_warp_light_rise；src src/spell/spellcin.c:742-744 fd2_animate_warp_light_rise | 保留 | |
| 6 個畫格，每格等 `delay(10)` | ghidra 0x225AB, 0x2262A-0x22637 fd2_animate_warp_light_rise；ghidra 0x3DCCD-0x3DD07 __delay | 保留 | |
| 開頭把傳送門精靈畫進快照 | ghidra 0x22555-0x225A3 fd2_animate_warp_light_rise | 修改 | 原寫「開頭畫傳送門精靈」；補明是畫進快照，不是畫進工作區 |
| 每格依序還原工作區、重畫單位與換色、拷到畫面 | ghidra 0x225B5-0x22622 fd2_animate_warp_light_rise；ghidra 0x2206F-0x2211A fd2_render_filled_circle_band_anim | 修改 | 原寫「重畫圓」；圓不是畫上去的，是把那個範圍的像素換色，同一個函式也重畫單位 |
| 除了等待與重畫單位都照常執行並計入 | repo tests/timing/animate_warp_light_rise.md；repo tools/timing/spec.md | 修改 | 原寫「這些都照常執行」，漏說重畫單位不執行 |

## L5-5 1:7e9b165c2418

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫兩次 | repo tools/timing/spec.md；run `parse_spec` 解析規格：idle 2、2 個 call | 保留 | |
| 呼叫者只有一個，圓心的算式 | ghidra 0x222EA-0x22302, 0x22348 fd2_animate_warp_teleport_char；src src/spell/spellcin.c:596-605 fd2_animate_warp_teleport_char | 修改 | 原寫「游標格 × 0x18」，補明是游標在視窗中的欄與列（0x53AB9、0x53ABD），不是地圖座標 |
| 精靈是第 0x7C 項 | ghidra 0x222D9-0x222E6 fd2_animate_warp_teleport_char；run 位移 (0x1F6 - 6) / 4 = 0x7C；data FDOTHER.DAT[6]+0x1f6 | 保留 | |
| 精靈表與換色表由 `main` 在啟動時載入 | ghidra 0x25CC6, 0x25D2E main；src src/life/main.c:97-116 main | 修改 | 補上載入的函式與位址 |

## L7-12 5:4e0d78b1fe91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩次呼叫是欄 6 列 4 與左上角的格子 | ghidra 0x222EA-0x22302 fd2_animate_warp_teleport_char；run 6×24+12=0x9C、4×24+15=0x6F、0xC、0xF | 修改 | 改成表格，補上圓心的值 |
| 起始列每格往上移 22 列、3 列；第二次呼叫的第一格帶狀區一次都不跑 | ghidra 0x225DD-0x225EE fd2_animate_warp_light_rise；ghidra 0x2209B, 0x220FB-0x220FF fd2_render_filled_circle_band_anim；run 起始列依序為 110、88、66、44、22、0 與 15、12、9、6、3、0 | 修改 | 原只寫左上角的格每格多 3 列；補上另一次呼叫的列數與迴圈不跑的情形 |
| 左上角的格在左端裁切，欄 6 的格不裁切 | ghidra 0x21A89-0x21A95 fd2_render_circle_anim_row；ghidra 0x2209F-0x220E3 fd2_render_filled_circle_band_anim；ghidra 0x50208；run 半寬 11 × 1.6 取整為 17，範圍為 -5～29 與 139～173 | 修改 | 補上圓也在左端裁切 |
| 右端裁切與圓的下端截斷沒有走到，由另一份規格涵蓋 | ghidra 0x220D4 fd2_render_filled_circle_band_anim；ghidra 0x21A19-0x21A1D fd2_render_circle_anim_row；repo tests/timing/render_filled_circle_band_anim.md；run 兩次呼叫的圓到第 121、25 列，結束列是 192，而另一份規格有圓心 0x12C 與半徑 0x69 的呼叫 | 修改 | 新增：沒有走到的路徑要寫明 |

## L14-14 1:b1264145fc96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是初值為 0 的測試緩衝區；精靈解碼與拷貝都不看目的地原有的內容 | ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E916-0x4E92B；ghidra 0x373C4-0x37415 memmove；repo tools/timing/spec.md | 修改 | 補上位址 |
| `memmove` 走來源較高的路徑；來源較低時多三條，規格沒有走到 | ghidra 0x373D2-0x373FE memmove；ghidra 0x2227E-0x2228D fd2_animate_warp_teleport_char；repo tools/timing/spec.md | 修改 | 新增：`memmove` 依兩塊緩衝區的位址先後選路徑，沒有走到的路徑要寫明 |

## L16-20 5:7f8f3cf963b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 忙等，不寫本函式讀的狀態 | ghidra 0x375B2 delay；ghidra 0x3DCCD-0x3DD07 __delay；repo tools/timing/spec.md | 保留 | |
| 最後一格之後等兩次 BIOS tick，模擬器中 tick 不會動 | ghidra 0x2263D-0x22649 fd2_animate_warp_light_rise；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| 每格重畫存活的單位，工作量隨動畫相位改變 | ghidra 0x22077 fd2_render_filled_circle_band_anim；ghidra 0x127B9-0x127DE fd2_composite_all_chars_overlay；ghidra 0x127F1-0x12810, 0x128E7-0x12935 fd2_paint_char_sprite_at_world_pos | 修改 | 原寫「全部單位」；死亡的單位會跳過（0x127CC） |
| 計數由自己的規格負責；沒有回傳值，之後的路徑不看它畫的像素 | repo tests/timing/composite_all_chars_overlay.md；ghidra 0x22077-0x2207C fd2_render_filled_circle_band_anim；ghidra 0x4DBAE-0x4DBB3 fd2_apply_palette_remap_run | 修改 | 加上連結，並補上略過它不影響路徑的理由 |

## L22-22 1:ded022f08ff6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版跳進共用結尾，重建版是自己的結尾，少一條 `JMP` | ghidra 0x22651 fd2_animate_warp_light_rise；ghidra 0x1E5B9-0x1E5BF fd2_roll_stat_gain_and_show_message；repo tests/timing/shared_epilogue.tsv:18；run 反組譯重建版 FD2.EXE 的這個函式：最後的 `ADD ESP,4` 之後直接是 `MOV EAX,EDI`、四個 `POP`、`RET`，其餘指令與原版相同 | 保留 | |

## L24-26 3:a9d4f3d8c46a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取圓心；唯一的條件跳躍是固定 6 次的迴圈 | ghidra 0x225AB, 0x22634-0x22637 fd2_animate_warp_light_rise | 保留 | |
| 圓心決定起始列、列數與裁切；半徑、結束列與拷貝大小是常數 | ghidra 0x225D7-0x22622 fd2_animate_warp_light_rise；ghidra 0x2209B-0x220FF fd2_render_filled_circle_band_anim；ghidra 0x219CA-0x21A99 fd2_render_circle_anim_row | 修改 | 補上其他決定列範圍的輸入都是常數的位址 |
| 圖塊座標只決定精靈的寫入位址；快照兩邊都是緩衝區 0；精靈固定是同一個 | ghidra 0x2255D-0x225A3 fd2_animate_warp_light_rise；repo tools/timing/spec.md | 修改 | 快照的位址會影響 `memmove` 的路徑，因此寫明兩邊位址相同、不必列入 |

## L28-37 10:9e40d753dbf1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命、兩次呼叫的六個參數、marker、兩個 stub、指紋、epilogue，與正文相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:18；run `parse_spec` 解析成功，1 張快照、2 個驅動呼叫、1 個 marker、2 個 stub、6 個參數項、1 個 epilogue | 保留 | |
