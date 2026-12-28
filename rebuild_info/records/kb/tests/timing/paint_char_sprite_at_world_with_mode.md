# tests/timing/paint_char_sprite_at_world_with_mode.md

判斷者：agent
commit：479f9d38e

## L3-3 1:06b68df657fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址、五個參數，把單位畫成原色或單色剪影 | src src/gfx/rndscene.c:613-615 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x1DA16, 0x1DA27, 0x1DB0D, 0x1DB29, 0x1DB36, 0x1DB58 fd2_paint_char_sprite_at_world_with_mode | 保留 | |
| 時序敏感的一般 C 函式 | ghidra 0x1DA16-0x1DA24 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x14060, 0x140B6 fd2_ai_pass_turn_with_heal | 保留 | 有 `__CHK` 開頭；在每格都等待 tick 的閃爍中執行 |
| 閃爍的剪影與原色兩格都由它畫 | ghidra 0x14045-0x140B6 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B-0x1A393, 0x1A459-0x1A46E fd2_run_full_turn_cycle；ghidra 0x1EA28-0x1EA59, 0x1EADA-0x1EB00 fd2_animate_attack_hit_sequence | 修改 | 原寫「回合回復的閃爍以它畫每一格」；改成說明是休息回復 HP，兩格各是剪影與原色。攻擊動畫第 2 步之後不再呼叫它 |
| 沒有迴圈，路徑只取決於列出的邊界、面向、行走相位、畫格計數與模式 | ghidra 0x1DA16-0x1DB60 fd2_paint_char_sprite_at_world_with_mode | 保留 | 逐條看過全部條件跳躍 |

## L5-5 1:86f7e8b214ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1、2 章的待命快照，位置與圖像是快照中的真實資料 | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；run 從原版 CH01、CH02 待命快照讀單位陣列與視窗原點：與下表的座標相同 | 保留 | |
| 先模式 2、0xFD，再模式 0、0，與三個呼叫者對同一個單位的順序和引數相同 | ghidra 0x14045-0x14060, 0x1409E-0x140B6 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B-0x1A393, 0x1A459-0x1A46E fd2_run_full_turn_cycle；ghidra 0x1EA47-0x1EA59, 0x1EAFC-0x1EB00 fd2_animate_attack_hit_sequence | 修改 | 補上「對同一個單位」：回合循環是先把所有要回復的單位都畫成剪影，之後才逐一畫回原色 |
| 目的是工作區列距 0x1C8 或畫面 0xA0504 列距 0x140 | ghidra 0x14050-0x1405F fd2_ai_pass_turn_with_heal；ghidra 0x1A383-0x1A392 fd2_run_full_turn_cycle；ghidra 0x1EA4F-0x1EA54 fd2_animate_attack_hit_sequence | 保留 | |

## L7-12 6:1b433f8061f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩章的視窗原點、五個單位的座標，各在視窗內或哪一側之外 | run 從原版 CH01、CH02 待命快照讀單位陣列與視窗原點：第 1 章原點 (0,13)，第 2 章原點 (10,13)，座標與表相同；ghidra 0x1DA53-0x1DA90 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x51A87；ghidra 0x51A8B | 保留 | 寬 13、高 8；左、上、右多留 1 格，下方多留 2 列 |
| 待命畫格計數 3 折返成 1；畫到畫面 | ghidra 0x1DAC7, 0x1DAD5-0x1DADA fd2_paint_char_sprite_at_world_with_mode；repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md | 保留 | |
| 行走相位 3，行走畫格計數 1 與 3 | ghidra 0x1DAC1-0x1DACF, 0x1DAD5-0x1DADA fd2_paint_char_sprite_at_world_with_mode；repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md | 保留 | |
| 往左、上、右走一格後面向 1、2、3，行走相位 0 | ghidra 0x13040, 0x1314F fd2_walk_step_left；ghidra 0x131BA, 0x13310 fd2_walk_step_up；ghidra 0x13349, 0x1345B fd2_walk_step_right；ghidra 0x12FF0 fd2_walk_step_down；run 依 asm 的捲動規則推算三步的座標與視窗原點：兩章的 0 號單位都留在視窗內 | 保留 | |
| 往上之後行走相位 3 的那一組畫到畫面，其餘畫到工作區 | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md | 修改 | 新增；規格中這一組的目的位址是 0xA0504，表格沒有寫 |

## L14-14 1:f9b4ce5b2cc3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行走相位不為 0 的分支走不到：走完一格時已寫回 0 | ghidra 0x12FF0 fd2_walk_step_down；ghidra 0x1314F fd2_walk_step_left；ghidra 0x1389E-0x138A2, 0x1394C fd2_cutscene_event_trigger；src src/battle/btl_init.c:206；src src/rsrc/rsrc.c:438 | 修改 | 原來只提行走函式；過場走位也會寫這個欄位，補上它歸 0 的位址。其他寫入處都寫 0 |
| 替身效果把 0 號單位的 `walk_phase` 寫成 3，是走一格途中寫的 1～6 之一 | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；ghidra 0x12F21, 0x12F5F-0x12F7C fd2_walk_step_down；src src/include/common.h:669 | 保留 | |
| 行走函式也呼叫這個替身，但隨後寫入自己的相位 | ghidra 0x13095-0x1309E fd2_walk_step_left；ghidra 0x13286-0x1328E fd2_walk_step_up；ghidra 0x133DE-0x133E6 fd2_walk_step_right | 修改 | 新增；說明替身的效果為什麼不會干擾走一格 |
| 模式不是 0 也不是 2 的路徑沒有呼叫者會走到 | ghidra 0x1DB43-0x1DB48 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x1404A, 0x140A0 fd2_ai_pass_turn_with_heal；ghidra 0x1A380, 0x1A45B fd2_run_full_turn_cycle；ghidra 0x1EA4C, 0x1EAFE fd2_animate_attack_hit_sequence | 保留 | 五個呼叫點只推入 0 或 2 |

## L16-16 1:17756983499c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個畫格計數由 `fd2_tick_map_anim_phases` 推進，0～3 循環；行走計數每次呼叫加 1，待命計數相隔至少 5 個 tick 或 tick 變小才加 1 | ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases | 修改 | 原寫「由計時器推進」；行走畫格計數與計時器無關，每次呼叫就加 1 |
| 快照的值隨拍攝時刻而定，以 `set` 寫成同一組值 | run 讀 CH01 待命快照：原版兩次拍攝的行走計數是 1 與 0，重建版是 3；repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md | 修改 | 原寫「兩邊快照的值不同」；不是必然不同，改成不一定相同 |

## L18-18 1:4356c0a93a6e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個 24×24 繪圖函式有自己的計數規格，沒有回傳值 | repo tests/timing/tile_blit_24x24_passthrough.md；repo tests/timing/tile_blit_24x24_solid_color.md；ghidra 0x1DB3B-0x1DB3E, 0x1DB5D-0x1DB60 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough | 保留 | |
| 行走函式呼叫的其他遊戲函式也不執行，等 tick 的函式是 `marker` | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；ghidra 0x13089-0x13123, 0x13175 fd2_walk_step_left；ghidra 0x1323C-0x1326C, 0x1327E-0x13291 fd2_walk_step_up；ghidra 0x13394-0x133C4, 0x133D6-0x133E9 fd2_walk_step_right；ghidra 0x13460 fd2_wait_one_bios_tick | 修改 | 原寫「其他函式」；堆疊檢查 `__CHK` 不是替身，會執行，所以改成「其他遊戲函式」 |

## L20-28 8:030027cb4c01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dst_buf` 只加進目的位址，工作區在堆積上兩邊不同 | ghidra 0x1DB0D-0x1DB27 fd2_paint_char_sprite_at_world_with_mode；run 讀 CH01 待命快照的 `data_fd2_graphics_work_area_ptr`：原版 0x246018，重建版 0x243018 | 保留 | |
| 模式決定呼叫哪個繪圖函式，`char_idx` 決定單位；列距與 `color` 不影響執行路徑 | ghidra 0x1DA27-0x1DA3B, 0x1DA9A, 0x1DAB4, 0x1DB00, 0x1DB08, 0x1DB29-0x1DB58 fd2_paint_char_sprite_at_world_with_mode | 修改 | 原寫「列距與模式決定畫法」；列距只參與位址計算並傳給繪圖函式，沒有條件跳躍看它 |
| 以驅動呼叫的序號分辨單位狀態，兩邊相同 | repo tools/timing/snapshots.md；ghidra 0x1DA35-0x1DA4C fd2_paint_char_sprite_at_world_with_mode；run 比較原版與重建版 CH01 待命快照：規格用到的五個單位的座標、圖像、面向與行走相位相同 | 保留 | |
| 兩個畫格計數讀出後與 3 比較 | ghidra 0x1DAC7-0x1DAD8 fd2_paint_char_sprite_at_world_with_mode | 保留 | |
| 視窗原點是邊界判斷的另一邊；寬與高從不寫入 | ghidra 0x1DA53-0x1DA90 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；src src/include/ui_menu.h:335-336 | 修改 | 原寫「唯讀常數」；它們是一般全域，src/ 也刻意不宣告成 const，但所有引用都是讀取 |

## L30-30 1:9789c4dd1fd0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版以 `JMP` 進入共用的結尾，重建版是自己的結尾 | ghidra 0x1DB60 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x22BBE-0x22BC5；repo tests/timing/shared_epilogue.tsv:12；run 反組譯重建版的這個函式：最後的 `ADD ESP,0x10` 之後直接是 `ADD ESP,4`、四個 `POP` 與 `RET`，其餘指令與原版逐條相同 | 保留 | |

## L32-93 62:ff16b97d589b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L33：第 1、2 章待命快照；L34-46：五個單位各兩個呼叫，待命計數 0；L47-50：畫到畫面，待命計數 3；L51-57：行走相位 3，行走計數 1 與 3；L58-78：左、上、右各走一格，站立與行走相位 3 各一組 | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析：2 張快照、39 個步驟，並逐行對照正文與呼叫者的引數 | 保留 | |
| L79-90：`marker`、`stub` 與替身效果；效果寫的位址是 0 號單位的 `walk_phase` | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；src src/include/common.h:669 | 保留 | |
| L91-92：指紋項與正文的表逐項相同，套用 `epilogue` | repo tests/timing/paint_char_sprite_at_world_with_mode.md；repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:12 | 保留 | |
