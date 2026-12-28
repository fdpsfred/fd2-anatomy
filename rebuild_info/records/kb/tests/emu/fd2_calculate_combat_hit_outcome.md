# tests/emu/fd2_calculate_combat_hit_outcome.md

判斷者：agent
commit：f6def370e

## L3-3 1:5d97f2f9833b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `tools/emu/` 的驗收輸入，確認以測試緩衝區當輸出參數的函式能在兩邊執行並比對 | repo tools/emu/test_emu.py:567-589；repo tools/emu/spec.md:44 | 修改 | 原寫「重現該票的試做」，依據是一張規劃票；規劃票不能當長存的依據，改寫這份規格的用途 |
| 不能當關卡規格；關卡用的是 `rebuild_info/records/emulation/` 的同名規格，另外涵蓋沒走到的情形，並依 asm 說明輸入怎麼取 | repo rebuild_info/records/emulation/fd2_calculate_combat_hit_outcome.md；ghidra 0x29F72-0x2A288 fd2_calculate_combat_hit_outcome | 修改 | 原寫「不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）」；改成直接連到那一份並說明差別 |

## L5-5 1:bb6b7b982e2b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 戰場起點有 21 個單位，兩兩當攻擊方與防守方，包括自己打自己 | run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：`data_fd2_battle_runtime_char_count` 是 21；repo tools/emu/spec.md:24 | 修改 | 補上「包括自己打自己」，原本沒有寫明 |
| 第一、二個參數是攻擊方與防守方，第三個是輸出緩衝區的位址 | ghidra 0x29F83,0x29FB8,0x29FCF fd2_calculate_combat_hit_outcome；src src/battle/battle.c:493-495 fd2_calculate_combat_hit_outcome | 保留 | |
| 種子 0～63，共 28224 次執行 | repo tools/emu/spec.md:24；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：28224 個執行鍵 | 保留 | |

## L7-7 1:21c98da4678b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走到命中與未命中、暴擊、傷害為 0、計算經驗值 | ghidra 0x2A162,0x2A183,0x2A1DE,0x2A20D-0x2A275 fd2_calculate_combat_hit_outcome；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：輸出第 0 項有 0 與 1，第 1 項有 1，命中而傷害為 0 的有，寫 `data_fd2_battle_pending_xp_credit` 的有 5120 次 | 修改 | 新增：原本沒有交代這組輸入涵蓋哪些情形 |
| 沒走到中毒、暴擊加成、連擊；場上單位裝備的武器都沒有特效 | ghidra 0x2A0F0-0x2A140 fd2_calculate_combat_hit_outcome；ghidra 0x602B6,0x60482,0x60596,0x60762,0x6092E；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：讀到的道具是 0x00、0x14、0x20、0x34、0x48，特效欄都是 0，輸出第 2、4 項都是 0 | 修改 | 新增：說明這份規格不足以當關卡規格的原因 |
| 沒有飛行單位，兩邊的地形修正都執行 | ghidra 0x2A064,0x2A0AA fd2_calculate_combat_hit_outcome；ghidra 0x1F1A3-0x1F1C9 fd2_check_char_is_flying；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：21 個單位的種族沒有 4、5，職業沒有 0x13，28224 次都讀了兩張地形修正表 | 修改 | 新增，理由同上 |
| 隊伍 2 的攻擊方都不符合等級加成的條件 | ghidra 0x2A209-0x2A23E fd2_calculate_combat_hit_outcome；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：單位 0～4 的職業是 1、5、3、0x19、2，角色編號是 0、9、4、0x1E、1 | 修改 | 新增，理由同上 |

## L9-9 1:9d4f993d5c3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不比回傳值；結果寫進輸出緩衝區，唯一的呼叫者在 0x294C8 呼叫後不使用 `EAX` | ghidra 0x294C8-0x29510 fd2_execute_combat_hit_cinematic；ghidra 0x2A27A-0x2A288 fd2_calculate_combat_hit_outcome；src src/anim/anicine.c:854 fd2_execute_combat_hit_cinematic | 修改 | 原寫「函式回傳 void，不比 EAX」，沒有依據；補上結果寫在哪裡與呼叫者的 asm |

## L11-15 4:3d6be594145f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色陣列指標由函式本身與查裝備、查道具、判斷飛行的 callee 讀取 | ghidra 0x29FC6 fd2_calculate_combat_hit_outcome；ghidra 0x1B85B fd2_find_equipped_item_by_kind；ghidra 0x1B73A fd2_get_inventory_slot_item_id；ghidra 0x1F19B fd2_check_char_is_flying | 修改 | 原寫「沿用規劃票 05 的判斷」；改成 asm 依據 |
| 戰場地圖與圖塊屬性表的指標由 `fd2_read_tile_attribute_at_pos` 讀取，用來取得地形 | ghidra 0x12E5C,0x12E86 fd2_read_tile_attribute_at_pos；ghidra 0x2A073-0x2A080,0x2A0B8-0x2A0C5 fd2_calculate_combat_hit_outcome | 修改 | 同上，改成 asm 依據 |
| 三個尋路指標欄位，函式與 callee 都不讀寫，列出來不影響比對 | ghidra 0x29F72-0x2A288 fd2_calculate_combat_hit_outcome；ghidra 0x12E38-0x12EA9 fd2_read_tile_attribute_at_pos；ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；repo tools/emu/emu.py:538-556；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：讀寫的全域都不含這三個 | 修改 | 同上；原本沒有說明這三個欄位這個函式用不到 |

## L17-34 18:007803a2ab9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：受測函式、`returns void`、CH02、兩個 0～20 的參數、緩衝區與種子，都與正文相同 | repo tools/emu/spec.md:7-24；ghidra 0x29F72-0x2A288 fd2_calculate_combat_hit_outcome | 保留 | |
| 三個堆積擁有者、六個指標欄位，名稱都存在而且是指標全域 | ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x53A51 data_fd2_battle_tile_map_ptr；ghidra 0x53A69 data_fd2_tile_attribute_table_ptr；ghidra 0x60060 data_fd2_battle_pathfind_tile_attribute_table_ptr；ghidra 0x60064 data_fd2_battle_pathfind_battle_tile_map_ptr；ghidra 0x6006A data_fd2_battle_pathfind_move_cost_table_ptr | 保留 | |
