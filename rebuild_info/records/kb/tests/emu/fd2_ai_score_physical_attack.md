# tests/emu/fd2_ai_score_physical_attack.md

判斷者：agent
commit：d3ac76ef6

## L3-3 1:5940293fe10f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `tools/emu/` 的驗收輸入，確認步數很多、會配置記憶體並改寫戰場地圖的函式能在兩邊執行並比對 | repo tools/emu/test_emu.py:567-589；ghidra 0x142F7-0x1430A,0x1436C,0x1437A-0x1437C fd2_ai_score_physical_attack；ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state | 修改 | 原寫「重現該票的試做」，並以一張規劃票當依據；規劃票不能當長存的依據，改寫這份規格的用途 |
| 不能當關卡規格；關卡用的是 `rebuild_info/records/emulation/` 的同名規格，另外從 CH26 出發，涵蓋沒走到的情形，並依 asm 說明輸入 | repo rebuild_info/records/emulation/fd2_ai_score_physical_attack.md；ghidra 0x14237-0x145CC fd2_ai_score_physical_attack | 修改 | 原寫「不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）」；改成直接連到那一份並說明差別 |

## L5-5 1:c2314074c0e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一個參數是行動單位的索引，CH02 戰場起點有 21 個單位；第二個參數是行動方的陣營 0～2；共 63 次 | ghidra 0x14258-0x1426C,0x14316-0x14329 fd2_ai_score_physical_attack；repo tools/emu/spec.md:24；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：`data_fd2_battle_runtime_char_count` 是 21，執行鍵 63 個，單位的隊伍有 0、1、2 | 保留 | |
| 不抽亂數，所以不設種子 | ghidra 0x14237-0x145CC fd2_ai_score_physical_attack；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：讀寫的全域都不含 `data_fd2_shared_rng_seed` | 保留 | |
| 陣營不必與單位實際的隊伍相同，會出現以自己或同隊單位為目標的組合 | ghidra 0x14316-0x1431D,0x14430-0x14448 fd2_ai_score_physical_attack；ghidra 0x14992-0x149D8 fd2_compute_aoe_targets；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：單位 11 配陣營 1 時選中的目標是 11 | 修改 | 新增：原本沒有說明單位與陣營是全部組合，會出現遊戲中不會有的情形 |

## L7-11 4:309a2d464985

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位 5～10 沒有裝備武器，直接返回 | ghidra 0x14288-0x14296 fd2_ai_score_physical_attack；ghidra 0x1B875-0x1B8A5 fd2_find_equipped_item_by_kind；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：單位 5～10 裝備中的只有道具 0x80，不是武器 | 修改 | 新增：原本沒有交代這組輸入涵蓋哪些情形 |
| 走到沒有目標，以及分數 0、8、0x12 | ghidra 0x14464,0x14479-0x14485,0x1458A-0x1459A fd2_ai_score_physical_attack；run 自寫腳本依 asm 重算快照上的 63 次評分，分數、目標與移動位置和原版輸出全部相同，三種分數與沒有目標都有出現 | 修改 | 新增，理由同上 |
| 走到能反擊時的加減分，以及目標是索爾時乘以 1.5 | ghidra 0x14496-0x144A9,0x144AB-0x144C3 fd2_ai_score_physical_attack；src src/include/common.h:413；run 自寫腳本依 asm 重算快照上的 63 次評分，分數、目標與移動位置和原版輸出全部相同，兩個分支都有走到 | 修改 | 新增，理由同上 |

## L13-13 1:13f02d83dfdd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒走到飛行單位；飛行單位的移動消耗改用飛行職業的表，並套用地形修正 | ghidra 0x142D5-0x142E6,0x143CD-0x1442C,0x14536-0x14584 fd2_ai_score_physical_attack；ghidra 0x1F1A3-0x1F1C9 fd2_check_char_is_flying；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：21 個單位的種族沒有 4、5，職業沒有 0x13，沒有讀地形修正表 | 修改 | 新增：說明這份規格不足以當關卡規格的原因 |
| 沒走到最小射程大於 1 的武器；裝備的武器射程都是 1～1 或 1～2 | ghidra 0x142B2-0x142BE fd2_ai_score_physical_attack；ghidra 0x602B8-0x602B9 data_fd2_battle_item_effect_table；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：武器是 0x00、0x14、0x20、0x34、0x48，道具表 +0xB 都是 1，+0xC 是 1 或 2 | 修改 | 新增，理由同上 |

## L15-15 1:ac2b4a4dc5db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有武器時 147 步；最多約 133 萬步，是單位 2 配陣營 1、2 | run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：步數 147～1331897 | 修改 | 原寫「最多約 137 萬步」；目前規格的原版輸出最多是 1331897 步 |
| 步數隨可到達的格數增加，每格都要掃過整張 27 × 21 的地圖好幾遍，平均每格約 2.6 萬到 2.9 萬步，最多 50 格 | ghidra 0x14392-0x14461 fd2_ai_score_physical_attack；ghidra 0x14870-0x148C5 fd2_compute_aoe_targets；ghidra 0x4DC15-0x4DC2D fd2_battle_reset_tile_transient_state；run 自寫腳本依 asm 重算快照上的 63 次評分，分數、目標與移動位置和原版輸出全部相同，並算出每次可到達的格數，步數除以格數是 25500～29243 | 修改 | 原寫「洪水填充最多約 137 萬步」；洪水填充只占一小部分，單位 2 那次只檢查相鄰格 2868 次，步數主要來自逐格掃描整張地圖 |
| `maxsteps` 300 萬，預設是 200 萬 | repo tools/emu/spec.md；repo tools/emu/emu.py:250 | 修改 | 新增：說明為什麼設這個值，預設值其實已經足夠 |

## L17-17 1:933d6feeca4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值固定是 0；結果寫在四個 `data_fd2_battle_ai_best_physical_` 全域，由寫入的比對涵蓋 | ghidra 0x1427E,0x144D5-0x144F4,0x145C3 fd2_ai_score_physical_attack；ghidra 0x53C43 data_fd2_battle_ai_best_physical_move_x；ghidra 0x53C47 data_fd2_battle_ai_best_physical_move_y；ghidra 0x53C4B data_fd2_battle_ai_best_physical_target_idx；ghidra 0x53C4F data_fd2_battle_ai_best_physical_score | 修改 | 新增：規格寫 `returns value`，但只比回傳值看不出評分對不對 |
| `data_fd2_battle_pathfind_step_stack` 是純暫存，依例外紀錄不比 | ghidra 0x4E0CC fd2_init_movement_range_floodfill；ghidra 0x4E0DC-0x4E16D fd2_flood_fill_movement_range_recursive；repo rebuild_info/records/exceptions/pathfind-step-stack-scratch.md；repo tools/emu/emu.py:364 | 修改 | 新增：說明這張表為什麼不列入比對 |

## L19-24 5:721489aed5d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色陣列指標由函式本身與多個 callee 讀取 | ghidra 0x14266,0x14523 fd2_ai_score_physical_attack；ghidra 0x1B85B fd2_find_equipped_item_by_kind；ghidra 0x1F19B fd2_check_char_is_flying；ghidra 0x1495C fd2_compute_aoe_targets | 修改 | 原寫「沿用規劃票 05 的判斷」；改成 asm 依據 |
| 戰場地圖指標傳給洪水填充與清除圖塊暫存狀態的函式，所指的地圖會被改寫 | ghidra 0x14337,0x1436C,0x14456 fd2_ai_score_physical_attack；ghidra 0x4DC15-0x4DC27 fd2_battle_reset_tile_transient_state；ghidra 0x4E1A0 fd2_flood_fill_neighbor_step | 修改 | 同上，改成 asm 依據 |
| 圖塊屬性表指標傳給洪水填充，用來查圖塊的地形 | ghidra 0x14331 fd2_ai_score_physical_attack；ghidra 0x4E170-0x4E188 fd2_flood_fill_neighbor_step | 修改 | 同上，改成 asm 依據 |
| 三個尋路指標欄位由 `fd2_init_movement_range_floodfill` 寫入，要列成指標欄位才能跨佈局比對 | ghidra 0x4E047,0x4E068,0x4E081 fd2_init_movement_range_floodfill；repo tools/emu/emu.py:540-556 | 修改 | 同上，改成 asm 依據 |

## L26-42 17:52e54fb0208e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：受測函式、`returns value`、CH02、兩個參數的範圍與步數上限，都與正文相同 | repo tools/emu/spec.md:7-24；ghidra 0x14237-0x145CC fd2_ai_score_physical_attack | 保留 | |
| 三個堆積擁有者、六個指標欄位，名稱都存在而且是指標全域 | ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x53A51 data_fd2_battle_tile_map_ptr；ghidra 0x53A69 data_fd2_tile_attribute_table_ptr；ghidra 0x60060 data_fd2_battle_pathfind_tile_attribute_table_ptr；ghidra 0x60064 data_fd2_battle_pathfind_battle_tile_map_ptr；ghidra 0x6006A data_fd2_battle_pathfind_move_cost_table_ptr | 保留 | |
