# tests/timing/paint_char_sprite_at_world_pos.md

判斷者：agent
commit：87faf0aa4

## L3-3 1:fe625fe04765

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址、參數，把單位的地圖精靈畫進戰場工作區 | src src/gfx/rndscene.c:265-266 fd2_paint_char_sprite_at_world_pos；ghidra 0x127E0, 0x12815, 0x1294B-0x1295A, 0x12961-0x12970 fd2_paint_char_sprite_at_world_pos | 保留 | |
| 時序敏感的一般 C 函式；每畫一次角色層，對每個沒有死亡的單位呼叫一次 | ghidra 0x127E0-0x127E5 fd2_paint_char_sprite_at_world_pos；ghidra 0x127B4-0x127D7 fd2_composite_all_chars_overlay；ghidra 0x3455B-0x34564 fd2_check_char_is_dead | 修改 | 原寫「戰場每次合成」；逐一呼叫的是畫角色層的 `fd2_composite_all_chars_overlay`，改成寫明函式。有 `__CHK` 開頭，是編譯器產生的函式 |
| 沒有迴圈，路徑只取決於列出的 tick、邊界、面向、麻痺、行走相位、畫格計數與已行動旗標 | ghidra 0x127E0-0x12978 fd2_paint_char_sprite_at_world_pos；src src/include/common.h:75；src src/include/common.h:364 | 修改 | 逐條看過全部條件跳躍，位址都對。補上比的是 tick 低 word 的有號擴展（0x127F6） |
| 0x1293F 走不到，位移最小是 0x2040 | ghidra 0x1284E-0x12889, 0x12893-0x128E5, 0x12937-0x1293F fd2_paint_char_sprite_at_world_pos；run 依 asm 計算：0x75D8 − 0x2AC0 − 0x18 − 6 × 0x720 = 0x2040 | 修改 | 原來沒有寫行走位移的最小值；補上數字，讓結論可以驗算 |

## L5-5 1:07bd588be640

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章的待命快照，位置、面向、圖像與旗標是真實資料；由疊圖函式逐一呼叫 | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；ghidra 0x127B4-0x127D7 fd2_composite_all_chars_overlay | 保留 | |
| 四個行走函式每畫格把行走相位設成 1～6 並重畫全部單位 | ghidra 0x131BA, 0x1328B-0x1328E, 0x1323C fd2_walk_step_up；ghidra 0x12EDF, 0x12F79-0x12F7C, 0x12F2A fd2_walk_step_down；ghidra 0x13349, 0x133E3-0x133E6, 0x13394 fd2_walk_step_right；ghidra 0x13040, 0x1309A-0x1309E, 0x130F3 fd2_walk_step_left | 保留 | |
| 已行動由 `fd2_mark_char_acted_this_turn` 設定 | ghidra 0x13530 fd2_mark_char_acted_this_turn | 保留 | |

## L7-14 8:4a2dc131971c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動 0～3：tick 多 1 之後不變，待命畫格計數 0～3，四個視窗邊界 | ghidra 0x127F6-0x12810, 0x128F5-0x1290F fd2_paint_char_sprite_at_world_pos；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；run 從 30 章的原版待命快照讀單位陣列、視窗原點與地圖大小，依 asm 的條件推算每個驅動呼叫走到的路徑：四個邊界外與視窗內都有單位 | 修改 | 原寫「第一個單位」；死亡的單位不會被畫，改成「第一個被畫的單位」 |
| 驅動 4、5：低 word 0x8001 與有號擴展的上一次相等，加 1 之後不等 | ghidra 0x127F6-0x127FF fd2_paint_char_sprite_at_world_pos；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md | 保留 | |
| 驅動 6～9：0 號單位往上、下、右、左，計數 1 與 3，四個面向、相位不為 0 | ghidra 0x131BA, 0x1328B-0x1328E, 0x1323C fd2_walk_step_up；ghidra 0x12EDF, 0x12F79-0x12F7C, 0x12F2A fd2_walk_step_down；ghidra 0x13349, 0x133E3-0x133E6, 0x13394 fd2_walk_step_right；ghidra 0x13040, 0x1309A-0x1309E, 0x130F3 fd2_walk_step_left；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；run 從 30 章的原版待命快照讀單位陣列、視窗原點與地圖大小，依 asm 的條件推算每個驅動呼叫走到的路徑：30 章的 0 號單位都活著，走的時候都在視窗內 | 保留 | |
| 驅動 10、11：標成已行動後再畫，走灰階分支 | ghidra 0x12945-0x12949, 0x12970 fd2_paint_char_sprite_at_world_pos；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；run 從 30 章的原版待命快照讀單位陣列、視窗原點與地圖大小，依 asm 的條件推算每個驅動呼叫走到的路徑：30 章的 0 號單位都在視窗內 | 保留 | |
| 驅動 12、13：第 10 章 0x32 號在 (0x18, 8)、0x33 號在 (6, 8)，麻痺回合數 100，各在視窗內 | ghidra 0x33346-0x3335E fd2_chapter_10_init；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；run 從 30 章的原版待命快照讀單位陣列、視窗原點與地圖大小，依 asm 的條件推算每個驅動呼叫走到的路徑：第 10 章只有這兩個麻痺單位，座標與回合數相同，兩個呼叫各畫到一個，其他章沒有麻痺單位 | 保留 | |

## L16-16 1:9359265b5167

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照的值隨拍攝時刻而定，兩邊不一定相同，以 `bda` 與 `set` 寫成同一組 | run 讀 CH01 待命快照：原版的待命計數、行走計數、上一次的 tick 是 0、0、651，重建版是 1、3、659；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md | 修改 | 原寫「兩邊快照的值不同」；不是必然不同 |
| 兩個畫格計數由 `fd2_tick_map_anim_phases` 推進，0～3 循環 | ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases | 修改 | 原寫「由計時器推進」；行走畫格計數與計時器無關，每次呼叫就加 1 |
| tick 的低 word 走遍 0～0xFFFF（一天 0x1800B0 個 tick），上一次的 tick 是有號擴展 | ext IBM PC BIOS 的 INT 1Ah：計時器一天 0x1800B0 個 tick 後歸零；ghidra 0x1280D-0x12810 fd2_paint_char_sprite_at_world_pos | 保留 | |
| 驅動 12、13 的視窗原點在第 10 章是游標移動會到的值，其他章只當比較與減法的輸入 | ghidra 0x11C12-0x11C31 fd2_cursor_move_right；ghidra 0x11C6C-0x11C84 fd2_cursor_move_left；ghidra 0x11B5B-0x11B73 fd2_cursor_move_up；ghidra 0x11BB3-0x11BD2 fd2_cursor_move_down；ghidra 0x12848-0x12887, 0x128B7, 0x128D3 fd2_paint_char_sprite_at_world_pos；run 讀 CH10 待命快照：地圖 31 × 45 | 修改 | 原來沒有寫是哪一章、為什麼到得了；補上地圖大小與捲動上限 |

## L18-18 1:7361f5b02b97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個 24×24 繪圖函式有自己的計數規格，沒有回傳值 | repo tests/timing/tile_blit_24x24_passthrough.md；repo tests/timing/tile_blit_24x24_dimmed_grayscale.md；ghidra 0x1295A-0x1295F, 0x12970-0x12978 fd2_paint_char_sprite_at_world_pos；ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；ghidra 0x4DE56-0x4DED9 fd2_tile_blit_24x24_dimmed_grayscale | 保留 | 呼叫之後沒有讀 EAX |
| 行走函式與疊圖函式呼叫的其他遊戲函式不執行，等 tick 的是 `marker` | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；ghidra 0x127C2, 0x127D9 fd2_composite_all_chars_overlay；ghidra 0x13089-0x13123, 0x13175 fd2_walk_step_left；ghidra 0x13234-0x1326C, 0x1327E-0x13291 fd2_walk_step_up；ghidra 0x13394-0x133C4, 0x133D6-0x133E9 fd2_walk_step_right；ghidra 0x12F2A-0x12F5A, 0x12F6C-0x12F7F fd2_walk_step_down | 修改 | 原寫其他函式都不執行；疊圖函式判斷死亡的 `fd2_check_char_is_dead` 不在替身中，會執行 |

## L20-26 6:9eaef5577bc3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位狀態以驅動呼叫與序號指認，兩邊陣列內容相同；tick 沒有名稱，也由序號指認 | ghidra 0x127F1, 0x12823-0x12841 fd2_paint_char_sprite_at_world_pos；repo tools/timing/snapshots.md；repo tools/timing/spec.md；run 比較原版與目前重建版 CH01 待命快照：全部單位的 80 bytes 相同 | 保留 | |
| 兩個畫格計數讀出後與 3 比較 | ghidra 0x128F5-0x1290D fd2_paint_char_sprite_at_world_pos | 保留 | |
| 視窗原點是四個邊界判斷的另一邊；寬與高從不寫入 | ghidra 0x12848-0x12889 fd2_paint_char_sprite_at_world_pos；ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles | 修改 | 原寫「唯讀常數」；它們是一般全域，但所有引用都是讀取，值是 13 與 8 |

## L28-28 1:c08f3a4f5816

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版以 0x12978 的 `JMP` 進入共用的結尾，重建版是自己的結尾 | ghidra 0x12978 fd2_paint_char_sprite_at_world_pos；ghidra 0x10B46-0x10B4D；repo tests/timing/shared_epilogue.tsv:10；run 反組譯目前重建版的這個函式：最後的 `ADD ESP,0xC` 之後直接是 `ADD ESP,8`、四個 `POP` 與 `RET`，其餘指令條數與原版相同 | 保留 | |

## L30-78 49:8182769f5774

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L30-65：30 章待命快照與 14 個驅動呼叫，順序、`bda` 與 `set` 的值和正文的表相同 | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；run 逐行對照正文，並以 `parse_spec` 解析成功 | 保留 | |
| L66-75：`marker` 與 `stub` | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md | 保留 | 涵蓋行走函式、疊圖函式與本函式呼叫的遊戲函式，只有 `fd2_check_char_is_dead` 照常執行 |
| L76-77：指紋項與正文的表相同，套用 `epilogue` | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:10 | 保留 | |
