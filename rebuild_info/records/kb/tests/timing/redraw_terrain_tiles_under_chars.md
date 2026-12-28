# tests/timing/redraw_terrain_tiles_under_chars.md

判斷者：agent
commit：3a6760625

## L3-3 1:f5083e9433f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址，是時序敏感的一般 C 函式 | src src/gfx/rndscene.c:379-421 fd2_redraw_terrain_tiles_under_chars；ghidra 0x129EC-0x12AC1 fd2_redraw_terrain_tiles_under_chars | 保留 | 有 `__CHK` 開頭 |
| 每畫一次角色層由 `fd2_composite_all_chars_overlay` 呼叫一次，另有三個直接的呼叫者 | ghidra 0x127D9 fd2_composite_all_chars_overlay；ghidra 0x1377B fd2_cutscene_event_trigger；ghidra 0x1DC6B fd2_play_death_animation_and_mark_dead；ghidra 0x32B86 fd2_animate_party_addition_with_appear_effect | 修改 | 原寫「每個畫格畫完全部角色之後」，沒有說由誰呼叫；補上呼叫者 |
| 對每個不是飛行單位、沒有死亡的單位呼叫 2～4 次，各是哪些格 | ghidra 0x12A3D-0x12AC1, 0x12A01-0x12A2C fd2_redraw_terrain_tiles_under_chars | 修改 | 次數不變；補上什麼情形是 2、3、4 次 |

## L5-5 1:04a088d2921b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先直接呼叫一次，全部單位的 `walk_phase` 是 0；再上、下、左、右各一步 | repo tests/timing/redraw_terrain_tiles_under_chars.md；repo tools/timing/spec.md；run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：開始時 30 章全部單位的 `walk_phase` 都是 0 | 保留 |  |
| 行走函式每個畫格寫入 `walk_phase` 1～6 再呼叫本函式，每張快照共 25 次 | ghidra 0x131BA, 0x1328B-0x1328E, 0x1323C fd2_walk_step_up；ghidra 0x12EDF, 0x12F79-0x12F7C, 0x12F2A fd2_walk_step_down；ghidra 0x13040, 0x1309A-0x1309E, 0x130F3 fd2_walk_step_left；ghidra 0x13349, 0x133E3-0x133E6, 0x13394 fd2_walk_step_right；run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：每章 25 次、合計 750 次，每步的 `walk_phase` 依序是 1～6 | 修改 | 原寫「隨畫格改變」；寫明範圍，次數從文末的結果段移來 |
| 0 號單位 y 最小 7、x 最小 3，回到原位，全程在地圖內 | run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：第 16 章 y=7、第 13 章 x=3，每章走完都回到起始座標 | 保留 | 補上走完回到原位 |

## L7-14 7:aa7d9871a8b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個方向與分支位址的對應 | ghidra 0x12AA7-0x12AAF, 0x12A01-0x12A0A, 0x12AB6-0x12ABB, 0x12ABF fd2_redraw_terrain_tiles_under_chars；src src/include/common.h:44-50；ghidra 0x131BA, 0x1328B-0x1328E, 0x1323C fd2_walk_step_up；ghidra 0x12EDF, 0x12F79-0x12F7C, 0x12F2A fd2_walk_step_down；ghidra 0x13040, 0x1309A-0x1309E, 0x130F3 fd2_walk_step_left；ghidra 0x13349, 0x133E3-0x133E6, 0x13394 fd2_walk_step_right | 修改 | 原來把 `FACING_UP`、`FACING_DOWN`、`FACING_LEFT`、`FACING_RIGHT` 依序對到 0x12AAF、0x12A0A、0x12ABB、0x12ABF；前三個對錯了，往下是 0x12AAF、往左是 0x12A0A、往上是 0x12ABB |
| 比全部待命的那一次多 14、9、15、18 條，每個畫格都相同 | ghidra 0x12AA5-0x12AC1, 0x12A01-0x12A2C fd2_redraw_terrain_tiles_under_chars；run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：四個方向各 180 個畫格，多出的指令數都是這四個數字 | 保留 | 從文末的結果段移到表中 |
| 0 號單位在 30 章都不是飛行單位，也沒有死亡 | run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：0 號單位沒有一章被跳過；ghidra 0x1F1A3-0x1F1CB fd2_check_char_is_flying；ghidra 0x3455B-0x34564 fd2_check_char_is_dead | 修改 | 新增；這是每個畫格都進入方向分支的前提 |

## L16-16 1:368a42c97cbe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 死亡的單位只有第 1 章有，飛行單位第 10～30 章都有，兩條跳過的路徑都走到 | run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的 5 個驅動呼叫（替身照規格）：第 1 章 1 個死亡單位，其他章沒有，第 1～9 章沒有飛行單位，第 10～30 章每章 2～44 個；ghidra 0x12A45-0x12A54 fd2_redraw_terrain_tiles_under_chars | 修改 | 新增；原來沒有寫跳過的路徑有沒有走到 |

## L18-21 3:16b9b7f6c413

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_blit_animated_tile_at_pos` 設為 `stub`：有自己的規格、沒有回傳值、不影響路徑 | src src/gfx/blittile.c:92 fd2_blit_animated_tile_at_pos；repo tests/timing/blit_animated_tile_at_pos.md；ghidra 0x12A14-0x12A2F, 0x12A82-0x12AA1 fd2_redraw_terrain_tiles_under_chars | 修改 | 刪掉工作流程用語「處理單位」；每次呼叫之後 `EAX` 沒有被讀取 |
| 其他替身在本函式之外執行，沒有分支看它們的結果 | repo tests/timing/redraw_terrain_tiles_under_chars.md；repo tools/timing/spec.md；ghidra 0x127CF-0x127D9 fd2_composite_all_chars_overlay；ghidra 0x12F2A-0x12FC0 fd2_walk_step_down；ghidra 0x13089-0x1312C, 0x13175-0x1317A fd2_walk_step_left；ghidra 0x13214-0x132F0 fd2_walk_step_up；ghidra 0x13394-0x1342A fd2_walk_step_right | 修改 | 結論不變，語句改清楚 |

## L23-23 1:4c5769ce5f3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個檢查函式照常執行，回傳值決定跳過哪些單位，計數包含它們 | ghidra 0x12A3D-0x12A54 fd2_redraw_terrain_tiles_under_chars；repo tests/timing/redraw_terrain_tiles_under_chars.md；repo tools/timing/spec.md | 保留 |  |

## L25-30 5:38ecb1ef9662

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 決定路徑的單位欄位在堆積的單位陣列中，以 `drv`、`seq` 指認 | ghidra 0x1F1A3, 0x1F1AC, 0x1F1B5 fd2_check_char_is_flying；ghidra 0x3455B fd2_check_char_is_dead；ghidra 0x12A60-0x12A73 fd2_redraw_terrain_tiles_under_chars；src src/include/common.h:668-678 | 修改 | 原寫的 0x12A3D、0x12A4A 是呼叫檢查函式的位址，改成實際讀欄位的位址，並補上漏列的 `form_id` |
| 兩邊同一個序號的狀態相同 | repo tools/emu/battlesnap.py:1-25；ghidra 0x131BA, 0x1328B-0x1328E, 0x1323C fd2_walk_step_up；ghidra 0x12EDF, 0x12F79-0x12F7C, 0x12F2A fd2_walk_step_down；ghidra 0x13040, 0x1309A-0x1309E, 0x130F3 fd2_walk_step_left；ghidra 0x13349, 0x133E3-0x133E6, 0x13394 fd2_walk_step_right；run 比較原版與另一份建置的 30 對待命快照：每個單位的前 9 個 byte、種族與職業全部相同 | 保留 |  |
| 單位數是迴圈次數 | ghidra 0x12A30-0x12A36 fd2_redraw_terrain_tiles_under_chars；ghidra 0x53BEB data_fd2_battle_runtime_char_count | 保留 |  |

## L32-32 1:6aaa9b83ac38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工作區指標與座標沒有分支看它們 | ghidra 0x12A0B-0x12A27, 0x12A68-0x12A99, 0x12AAF-0x12AC1 fd2_redraw_terrain_tiles_under_chars；ghidra 0x53A49 data_fd2_graphics_work_area_ptr | 修改 | 只改語句：原寫「只傳給」，座標會先加減 1 或 2 再傳 |

## L34-51 18:80f0c844e488

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L35-40：30 張待命快照與 5 個驅動呼叫，順序與正文相同 | repo tests/timing/redraw_terrain_tiles_under_chars.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析：30 張快照、5 個呼叫、1 個 `marker`、8 個 `stub`、1 個 `track` | 保留 |  |
| L41-49：`marker` 與 `stub` 涵蓋本函式的繪圖呼叫、角色層的畫角色呼叫，以及四個行走函式呼叫的其他遊戲函式 | ghidra 0x12A82 fd2_redraw_terrain_tiles_under_chars；ghidra 0x127CF fd2_composite_all_chars_overlay；ghidra 0x12F52-0x12FB8 fd2_walk_step_down；ghidra 0x1308D-0x13175 fd2_walk_step_left；ghidra 0x13234-0x132DE fd2_walk_step_up；ghidra 0x133BC-0x13422 fd2_walk_step_right | 保留 |  |
| L50：指紋項與正文的表相同 | repo tests/timing/redraw_terrain_tiles_under_chars.md；repo tools/timing/spec.md | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：兩邊各 750 次呼叫、750 種共同指紋，計數全部相等，字串重複 0 次 | repo tools/timing/output.md | 刪除 | 比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄；有用的呼叫次數與四個方向的指令數已移到正文 |
