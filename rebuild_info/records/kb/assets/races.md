# assets/races.md

判斷者：agent
commit：7237c1e64

## L3-5 3:53f8482735df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 種族編號是 `runtime_char` +0x1F 的 `race_id`，常數是 `enum race_id` | src src/include/common.h:584-595 race_id；src src/include/common.h:677,714；ghidra 0x10DD8, 0x10E7E fd2_init_runtime_char_for_battle | 修改 | 原文把 +0x1F 叫作 `archetype_flag`，那是舊名稱；補上常數的位置 |
| 角色取自角色基本資料表的第一個 byte | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x10E28-0x10E31, 0x10E78-0x10E7E fd2_init_runtime_char_for_battle；src src/include/table.h:220,234 | 保留 | |
| 編號 0x44 以上的單位取自敵方資料表的第一個 byte | ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x10D99-0x10DB1, 0x10DD2-0x10DD8 fd2_init_runtime_char_for_battle；src src/include/table.h:180,191 | 修改 | 原寫「敵人」；這張表也包含友軍，改用編號範圍說明 |

## L7-8 2:8a93c6c1f58d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 登上戰場時由 `fd2_init_runtime_char_for_battle` 複製 | ghidra 0x10DD2-0x10DD8, 0x10E78-0x10E7E fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:180,194 fd2_init_runtime_char_for_battle | 保留 | |
| 角色加入隊伍時由 `fd2_init_runtime_char_from_base_growth` 複製 | ghidra 0x113AF-0x113B1 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:337 fd2_init_runtime_char_from_base_growth | 修改 | 原文只寫了登上戰場的函式，補上另一個寫入種族的地方 |
| 轉職不會改變種族 | src src/ui_menu/promote.c:560-561 fd2_run_class_promotion_menu_main；ghidra 0x10DD8, 0x10E7E, 0x113B1 | 修改 | 原文沒有寫，補上；掃過全部程式，寫入 +0x1F 的只有上面兩個函式的三道指令，轉職只寫職業與形態 |

## L12-12 1:94cc86c2339e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱是第 `race_id` + 0x8C 頁 | ghidra 0x181FB-0x1820B fd2_render_full_char_stat_panel；src src/include/dialog.h:16；data FDTXT.DAT[0] | 修改 | 原寫「種族名取自各 id 下單位的名稱」，其實遊戲有自己的種族名稱頁 |
| 顯示在狀態畫面與教會的復活名單 | ghidra 0x181FB-0x1820B fd2_render_full_char_stat_panel；ghidra 0x30ADA-0x30AEA fd2_render_revive_members_grid；src src/gfx/rndstat.c:235-239 fd2_render_full_char_stat_panel；src src/gfx/rndmenu.c:786-791 fd2_render_revive_members_grid | 修改 | 原文沒有寫，補上 |

## L14-25 12:26b6d292e830

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 個種族的名稱、識別字、角色與單位 | compare 種族 | 修改 | 7 原寫「魔神」、9 原寫「魔物」，遊戲的名稱是「元素」「其他」。原本只舉代表單位，改成列出全部。4 原本列的「龍劍士」是職業名稱，單位 0x49 的名稱是「龍人」；其餘「機甲射手」等名稱與名稱頁相同 |

## L27-28 2:5539f8683391

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「其他單位」是編號 0x44 以上的單位，包含友軍與敵人，同名只列一次 | src src/include/common.h:453-523；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0] | 修改 | 新增的欄位說明 |
| 名稱頁空白的有 0x4B、0x80～0x84 六個，0x4B、0x84 是人類，0x80～0x83 是其他 | ghidra 0x61B3F, 0x61D51-0x61D82 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0] | 修改 | 原文沒有提到這六筆，補上 |

## L30-33 3:1f553bbe6d94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地、水、風、火魔神是元素，空魔神是其他 | ghidra 0x61D15-0x61D46 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0] | 修改 | 內容相同，種族名稱由「魔神」「魔物」改成「元素」「其他」；句中的「魔神」是單位名稱的一部分，保留 |
| 惡魔有兩個，0x4A 是人類，0x6D 是魔族 | ghidra 0x61B35, 0x61C93 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0] | 修改 | 原文沒有寫；列出全部單位後「惡魔」會出現在兩列，補上原因 |
| 0x4A 沒有出現在任何一章的出場紀錄中 | run 以腳本讀 FDFIELD.DAT 每張地圖第 chapter_id × 3 + 1 筆的全部出場紀錄，+0x01 是 0x4A 的有 0 筆；src src/include/common.h:460 | 修改 | 同上；逐筆看過各章的全部出場紀錄，沒有這個編號 |

## L37-37 1:619640cd067f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只對龍人、魔族、龍有特別處理 | ghidra 0x1F1B9-0x1F1C1 fd2_check_char_is_flying；ghidra 0x28B7F-0x28B87, 0x28BE7-0x28BEF fd2_play_full_combat_cinematic；ghidra 0x11909, 0x11A0D fd2_game_main_loop；ghidra 0x1AE3B fd2_render_terrain_info_hud_panel；ghidra 0x1B638 fd2_count_active_chars_for_team_filter；ghidra 0x2024A fd2_open_tactical_overview_zoom | 修改 | 原文沒有寫種族的作用，補上這一節；掃過全部程式中讀取 +0x1F 的指令，除了顯示名稱的兩處，只有這些比較 |

## L39-42 4:65e85247e189

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 龍人、魔族與職業龍騎士是飛行單位，達克塞例外 | ghidra 0x1F1A3-0x1F1CB fd2_check_char_is_flying；src src/battle/battle.c:420-433 fd2_check_char_is_flying | 修改 | 原文沒有寫，補上 |
| 對地形修正與法術的影響見 `battle.md` | repo program_info/battle.md | 改成連結 | 新增的指引，正本是「物理傷害公式」「法術傷害公式」 |
| 對移動的影響見 `pathfind.md` | repo program_info/pathfind.md | 改成連結 | 新增的指引，那裡說明飛行單位用哪一列移動成本 |
| 對戰鬥動畫背景與地形底座的影響見 `tai.md` | repo resource_info/tai.md | 改成連結 | 新增的指引，正本是「選用哪一張」；0x28B7B、0x28BE3 的種族比較就在那一段說明的函式中 |

## L44-44 1:0fed5f132e89

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 下列四個函式略過龍，也依單位編號略過沼澤怪物 | ghidra 0x118F8-0x1190C, 0x119FC-0x11A10 fd2_game_main_loop；ghidra 0x1B62B-0x1B63B fd2_count_active_chars_for_team_filter；ghidra 0x2023D-0x2024D fd2_open_tactical_overview_zoom；ghidra 0x1AE2A-0x1AE47 fd2_render_terrain_info_hud_panel；src src/include/common.h:508 | 修改 | 原文沒有寫，補上 |

## L46-51 6:d77081b9efcf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 按空白鍵或 Enter 不會開啟行動選單或狀態畫面 | ghidra 0x11905-0x1190C, 0x11AA3 fd2_game_main_loop；src src/ui_menu/menu.c:241,270-299 fd2_game_main_loop | 修改 | 新增的表格 |
| 按 F2 或 Home 不會開啟狀態畫面 | ghidra 0x11A09-0x11A17 fd2_game_main_loop；src src/ui_menu/menu.c:314-322 fd2_game_main_loop；src src/include/input.h:30-31 | 修改 | 同上 |
| 戰況畫面的各隊人數不計入龍 | ghidra 0x1B634-0x1B63B fd2_count_active_chars_for_team_filter；ghidra 0x1B518, 0x1B53C, 0x1B55D fd2_render_party_status_overview_content；src src/gfx/rndstat.c:894-903 fd2_render_party_status_overview_content | 修改 | 同上 |
| 全地圖縮圖不標出龍的位置 | ghidra 0x20246-0x2024D fd2_open_tactical_overview_zoom；src src/ui_menu/menufld.c:541-543 fd2_open_tactical_overview_zoom | 修改 | 同上 |
| 地形資訊面板不顯示友軍的龍的圖像與 HP，敵方的龍照常顯示，沼澤怪物不分隊伍都不顯示 | ghidra 0x1AE2A-0x1AE47 fd2_render_terrain_info_hud_panel；src src/gfx/rndstat.c:774-779 fd2_render_terrain_info_hud_panel；src src/include/common.h:79-83 | 修改 | 同上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色用到 1～6，敵人用到 1～0x0A | ghidra 0x61AF9-0x620A0 | 刪除 | 原在表格之前；內容沒錯，但表格現在列出全部單位，直接看得出來 |
| `spawn_group` 與 `race_id` 是不同的欄位，並舉哈瓦特為例 | ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp；src src/include/field.h:89；data FDFIELD.DAT[1]；repo resource_info/fdfield.md | 刪除 | 原本是獨立一節；內容沒錯，但它是在澄清以前把出場群組誤認成種族的說法，和種族無關。出場群組的正本是 `resource_info/fdfield.md`「出場紀錄」 |

## 比對 種族

```toml
kind = "table"
basis = "table.h 的 character_base、enemy_data 第一個欄位 race_id；種族名稱頁是 race_id + 0x8C（0x181FF），角色與單位的名稱頁是編號 + 1（fd2_render_full_char_stat_panel），敵方資料表的索引是單位編號 - 0x44；識別字是 enum race_id。同名只列一次，空白名稱不列"
heading = "種族一覽"
index = "row + 1"
indexes = "range(1, 11)"

[columns]
"編號" = 'f"0x{i:02X}"'
"種族" = 'text(0x8C + i)'
"識別字" = '"`" + enum("race_id", i) + "`"'
"角色" = '"、".join(dict.fromkeys(text(1 + k) for k, c in enumerate(table("data_fd2_battle_character_base_table")) if c.race_id == i)) or "（無）"'
"其他單位" = '"、".join(dict.fromkeys(text(0x45 + k) for k, c in enumerate(table("data_fd2_battle_enemy_data_table")) if c.race_id == i and text(0x45 + k).strip())) or "（無）"'
```
