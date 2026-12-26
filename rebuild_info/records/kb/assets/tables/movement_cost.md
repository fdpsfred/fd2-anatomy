# assets/tables/movement_cost.md

判斷者：agent
commit：02d8ecaf5

## L3-5 3:0af031921da9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x61646，29 列 × 20 bytes，共 580 bytes，Ghidra 型別 `byte[580]` | ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table | 保留 |  |
| 每列是一個職業走進各種地形的移動力花費 | ghidra 0x4E558-0x4E568 fd2_get_movement_cost_table_for_job；ghidra 0x4E17B-0x4E18B fd2_flood_fill_neighbor_step | 保留 |  |
| src/ 的型別與所在檔案 | src src/table/btltab3.c:381-411 data_fd2_battle_movement_cost_table | 修改 | 原本只寫 Ghidra 型別，補上 src/ 的定義位置 |
| 緊接在後的是 0x6188A 的職業可裝備表 | ghidra 0x6188A data_fd2_battle_job_allowed_items_table | 保留 |  |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x55446-0x55689 | 保留 |  |

## L9-10 2:3e8f6f77bfeb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列號是 job_id，0x00～0x1C 共 29 列；0x1B、0x1C 都有單位使用 | ghidra 0x4E558-0x4E568 fd2_get_movement_cost_table_for_job；ghidra 0x61D0C, 0x61D84, 0x61D8E, 0x61D98 data_fd2_battle_enemy_data_table；ghidra 0x62042 data_fd2_battle_character_base_table；src src/include/common.h:561-563 | 修改 | 原寫只有 27 個職業、第 27～28 列是範圍外的保留列；職業 0x1B 有女村民、男村民、卡納恩三世使用，0x1C 有沼澤怪物與達克塞使用 |
| 第 n 個 byte 是地形類別 n 的花費，無號 | ghidra 0x4E181-0x4E18B fd2_flood_fill_neighbor_step；ghidra 0x4E343-0x4E34D fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原文稱「tile-attribute class」，改用欄位名 terrain_class |
| 地形類別見 `fdshap.md` | repo resource_info/fdshap.md；src src/include/battle.h:58 | 保留 |  |

## L12-12 1:f289eaeef70c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚只用到類別 0～5 | run 讀 FDSHAP.DAT 33 張地圖的屬性表（奇數筆）每 4 bytes 的 +1，只出現 0、1、2、3、4、5 | 修改 | 原寫「20 種 tile 屬性類別」；表有 20 欄，但遊戲資料只用到前 6 欄 |
| 欄 6～19 每一列都是 1 | ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table；src src/table/btltab3.c:381-411 data_fd2_battle_movement_cost_table | 修改 | 原文沒有寫；逐列看過 29 列 |

## L14-15 2:8da35bd3cdf6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 20 是 MOVEMENT_COST_IMPASSABLE | src src/include/table.h:417-423；ghidra 0x11702-0x11709 fd2_wait_for_action_target_input | 修改 | 原寫「幾乎不可通行（一步耗盡預算）」；搜尋是不夠減就不走進，不是走進後耗盡 |
| 資料表中的移動力最高 9，轉職最多加 2 | ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；ghidra 0x31759-0x3175E fd2_execute_class_promotion_with_dialog | 修改 | 原文沒有寫，用來說明 20 為什麼走不進去；逐筆讀過三張表的移動力欄位 |
| 不夠減才拒絕，沒有另外檢查 20 | ghidra 0x4E188-0x4E1A5 fd2_flood_fill_neighbor_step；ghidra 0x4E34A-0x4E3B2 fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原文沒有寫 |
| 風精之羽讓移動力永久加 1，沒有上限 | ghidra 0x60B5A-0x60B5B data_fd2_battle_item_effect_table；ghidra 0x20F0A-0x20F57 fd2_apply_use_effect_dispatch；ghidra 0x210D0-0x210D8 fd2_apply_item_stat_modifier_with_anim | 修改 | 原文沒有寫；因此 20 不是絕對走不進去 |

## L19-19 1:dff11a0fce22

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄名是地形類別 | ghidra 0x4E181-0x4E188 fd2_flood_fill_neighbor_step | 修改 | 原文只有兩列範例，改列出全部 29 列 |

## L21-51 31:2e37ae93042d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個職業在類別 0～5 的花費 | compare 移動花費 | 修改 | 原本只列第 0、1 列的範例，標題寫「全 29 rows」卻只有一個連到 `assets/jobs.md` 的說明，而那裡沒有這些數值；補上全表 |
| 職業 0x1B 的名稱頁是空白 | data FDTXT.DAT[0]；compare 移動花費 | 修改 | 新增的欄位；名稱頁是兩個全形空白，表中寫「（空白）」 |

## L53-57 5:61e24a9bec87

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 大多數職業相同，類別 1、5 不能走，類別 3、4 花 2 | ghidra 0x6165A-0x61889 data_fd2_battle_movement_cost_table | 修改 | 原本寫在劍士那一列的範例；23 個職業的內容相同 |
| 騎士與聖騎士在類別 2、3、4 多花 1 | ghidra 0x61682-0x61687, 0x61722-0x61727 data_fd2_battle_movement_cost_table | 修改 | 原文沒有寫 |
| 龍劍士與龍騎士只有類別 5 不能走 | ghidra 0x61772-0x61777, 0x617C2-0x617C7 data_fd2_battle_movement_cost_table | 修改 | 原文只把 0x13 稱為「飛行類（固定 cost）」；它就是龍騎士的列，類別 5 仍是 20 |
| 0x1C 是沼澤怪物與達克塞的職業，類別 0～5 中只有類別 4 不是 20 | ghidra 0x61876-0x6187B data_fd2_battle_movement_cost_table；ghidra 0x61D0C data_fd2_battle_enemy_data_table；ghidra 0x62042 data_fd2_battle_character_base_table | 修改 | 原寫這一列是保留列 |
| 0x00 不是職業，沒有單位使用；每一欄都是 1，借來計算不受地形影響的距離 | ghidra 0x61646-0x61659 data_fd2_battle_movement_cost_table；ghidra 0x14852-0x1485D fd2_compute_aoe_targets；ghidra 0x159A5-0x159AF fd2_ai_score_offensive_spell；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；src src/include/common.h:535 | 修改 | 改正：原寫「龍飛行」，後來寫成 0x00（龍），都把它當成職業；沒有單位是職業 0x00，全 1 的列是用來量距離的 |

## L59-59 1:21422ecd9b6e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 3 只在第 19 章、類別 4 只在第 20 章、類別 5 只在第 25～30 章的地圖上 | run 逐格解 FDFIELD.DAT 第 3k 筆的地圖，以圖磚編號（低 10 bit）查 FDSHAP.DAT 第 2k+1 筆的 +1：類別 3 只有 k=18，類別 4 只有 k=19，類別 5 只有 k=24～29（第 k+1 章） | 修改 | 原文沒有寫 |

## L63-64 2:d4b327b2ecfd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 傳回第 job_id 列的位址，不檢查範圍 | ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 修改 | 原寫 job_id 範圍是 0..0x1A；函式不檢查範圍，實際的職業到 0x1C |
| 這是唯一直接引用這張表的函式，有八個呼叫者 | ghidra 0x4E562 fd2_get_movement_cost_table_for_job；ghidra 0x14BDB, 0x18908, 0x116DC, 0x14854, 0x1417B, 0x142ED, 0x1569B, 0x159A7 | 保留 |  |

## L66-75 10:3b95bc9a79d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 玩家行動選單用來算移動範圍與路徑 | ghidra 0x188E1-0x1890D, 0x1893C-0x1894D fd2_player_action_menu_loop；src src/ui_menu/menu.c:408-443 fd2_player_action_menu_loop | 修改 | 原本只列函式名稱，補上用途與取得的列；本表其他各列也是 |
| fd2_ai_walk_to_target_tile 用在 AI 移動與玩家命令全體移動 | ghidra 0x14BB6-0x14C3A, 0x14D7D, 0x14E9F fd2_ai_walk_to_target_tile；ghidra 0x17113 fd2_field_command_menu_loop；src src/ui_menu/menu.c:88-99 fd2_field_command_menu_loop | 修改 | 補上用途 |
| fd2_ai_seek_optimal_position 尋找 28 步以內的對方單位 | ghidra 0x14153-0x141BD fd2_ai_seek_optimal_position；src src/battle/btl_aitg.c:820-832 fd2_ai_seek_optimal_position | 修改 | 補上用途 |
| fd2_ai_score_physical_attack 用來算移動範圍 | ghidra 0x142C2-0x142F5, 0x14331-0x1433E fd2_ai_score_physical_attack；src src/battle/btl_aisc.c:621-638 fd2_ai_score_physical_attack | 修改 | 補上用途 |
| 傳送的目的地值是 20 就不能選 | ghidra 0x116A2-0x1170F fd2_wait_for_action_target_input；src src/input/input.c:940-954 fd2_wait_for_action_target_input | 修改 | 補上用途 |
| fd2_compute_aoe_targets 以 0x00 列找出距離以內的單位 | ghidra 0x14834-0x1485D fd2_compute_aoe_targets；src src/battle/btl_aitg.c:694-701 fd2_compute_aoe_targets；src src/ui_menu/menu.c:570,606；src src/ui_menu/status.c:698,710；src src/spell/spellsel.c:396,402 | 修改 | 補上用途；原文沒有提到它與下面兩個函式固定取第 0x00 列 |
| fd2_ai_score_offensive_spell 以 0x00 列算施放距離 | ghidra 0x159A5-0x159AF, 0x15A43-0x15A60 fd2_ai_score_offensive_spell；src src/battle/btl_aisc.c:293,314-318 fd2_ai_score_offensive_spell | 修改 | 補上用途 |
| fd2_ai_score_item_use 取得後沒有使用 | ghidra 0x15699-0x156A9 fd2_ai_score_item_use；src src/battle/btl_aisc.c:429 fd2_ai_score_item_use | 修改 | 補上用途；傳回值在 EAX，0x156A7 直接蓋掉 |

## L77-78 2:74ebd45f349e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 飛行單位改用龍騎士的列 | ghidra 0x188EE-0x188F2, 0x14BC3-0x14BC7, 0x14163-0x14167, 0x142DD-0x142E1, 0x116D2-0x116D6 | 修改 | 原寫「飛行類 0x13（固定 cost）」；0x13 就是龍騎士的職業編號 |
| 達克塞在行動選單改用鬥士，在 AI 移動、尋找目的地與傳送改用劍士 | ghidra 0x188F9-0x18902 fd2_player_action_menu_loop；ghidra 0x14BCC-0x14BD5 fd2_ai_walk_to_target_tile；ghidra 0x1416C-0x14175 fd2_ai_seek_optimal_position；ghidra 0x116BA-0x116C4 fd2_wait_for_action_target_input | 修改 | 原寫「unit 0x10 換用另一張 cost 表」；0x10 不是單位，是鬥士的職業編號，換的是同一張表的另一列，而且只有行動選單用它 |
| 鬥士與劍士兩列內容相同 | ghidra 0x6165A-0x6166D, 0x61786-0x61799 data_fd2_battle_movement_cost_table | 修改 | 原文沒有寫 |
| fd2_ai_score_physical_attack 沒有替達克塞換列 | ghidra 0x142D1-0x142ED fd2_ai_score_physical_attack；ghidra 0x1F1A3-0x1F1AA fd2_check_char_is_flying | 修改 | 原文沒有寫 |

## L80-82 3:665c38348e7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每走進一格減去花費，不夠減就不能走進 | ghidra 0x4E188-0x4E18B fd2_flood_fill_neighbor_step；ghidra 0x4E34A-0x4E34D fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原本只提到移動範圍的函式，漏了路徑搜尋的函式 |
| 完整規則見 `pathfind.md` | repo program_info/pathfind.md | 改成連結 | 搜尋的機制與 +0x3B 移動力的來源以 `program_info/pathfind.md` 為正本；原文把 +0x3B 指到 `enemy_data.md`，角色的移動力並不來自那張表 |

## L84-85 2:f18f98336cca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 找不到路時改用 28 步搜尋，可以穿過一格值為 20 的地形 | ghidra 0x14C42-0x14C7D fd2_ai_walk_to_target_tile；ghidra 0x4E34A-0x4E34D fd2_pathfind_neighbor_step_with_tiebreak；src src/include/battle.h:235 | 修改 | 原文沒有寫；28 減 20 剩 8，所以最多只能穿過一格 |
| 這條路只決定方向，實際走的路以移動力為限 | ghidra 0x14C94-0x14D43, 0x14E75-0x14E9F fd2_ai_walk_to_target_tile；src src/battle/btl_aitg.c:560-645 fd2_ai_walk_to_target_tile | 修改 | 原文沒有寫 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 反組譯 `SUB CL, byte ptr [ESI + EAX]` 與 runtime +0x3B 的說明 | ghidra 0x4E188 fd2_flood_fill_neighbor_step | 刪除 | 原在「消費端語意」；內容沒錯，已改寫成文字，移動力的說明以 `program_info/pathfind.md` 為正本 |
| 1 是一般格、2..3 是較難地形 | ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table | 刪除 | 原在「消費端語意」；全表列出後，數值就是要花的移動力，不需要另外分級 |

## 比對 移動花費

```toml
kind = "table"
basis = "列號是 job_id，每列 20 bytes（0x4E558-0x4E568），列中以 terrain_class 為索引（0x4E17B-0x4E188）；名稱頁是 job_id + 0x96（0x1822C-0x18235）。圖磚只用到類別 0～5，所以只列前 6 欄"
heading = "各職業的數值"
index = "row"
indexes = "range(29)"

[columns]
"編號" = 'f"0x{i:02X}"'
"職業" = 'text(0x96 + i).strip() or "（空白）"'
"0" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 0]'
"1" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 1]'
"2" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 2]'
"3" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 3]'
"4" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 4]'
"5" = 'table("data_fd2_battle_movement_cost_table")[i * 20 + 5]'
```
