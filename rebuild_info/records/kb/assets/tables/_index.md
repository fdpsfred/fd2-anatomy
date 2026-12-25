# assets/tables/_index.md

判斷者：agent
commit：a562c62a6

## L1-7 5:252983e6c5a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張資料表一份文件，寫位址、大小、欄位、索引與讀取的函式 | repo assets/tables/character_base.md；repo assets/tables/character_growth.md；repo assets/tables/enemy_data.md；repo assets/tables/item_effect.md；repo assets/tables/spell_effect.md；repo assets/tables/spell_learning.md；repo assets/tables/job_crit.md；repo assets/tables/job_magic_resist.md；repo assets/tables/job_allowed_items.md；repo assets/tables/movement_cost.md；repo assets/tables/class_promotion.md；repo assets/tables/chapter_town_metadata.md；repo assets/tables/chapter_no_town_flag.md | 修改 | 原以「橋接層」與箭頭描述，改成白話 |
| 欄名以 table.h 的 struct 為準 | src src/include/table.h:31-49,147-154,179-189,219-232,255-258,275-282,302-305,316-319,331-342,353-360 | 保留 | |
| 角色、單位、道具、法術、職業的名稱與數值列在 `assets/` 的各份文件；部分數值以本資料夾為準 | repo assets/characters.md；repo assets/enemies.md；repo assets/items.md；repo assets/spells.md；repo assets/jobs.md；repo assets/tables/class_promotion.md；repo assets/tables/movement_cost.md；repo assets/tables/job_allowed_items.md | 修改 | 原寫「本資料夾只放 struct、位址、邊界，數值一律在別處」；轉職資料、可裝備類型、移動花費、城鎮熱鍵與有沒有城鎮的全表其實都在本資料夾 |

## L9-34 18:2df73c34f9c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| character_base 的內容 | src src/include/table.h:219-232；ghidra 0x61DA1 data_fd2_battle_character_base_table | 修改 | 原寫「初始裝備」並用縮寫列欄位；+12 的 2 格是裝備、+14 的 4 格是攜帶的道具，分開寫 |
| character_growth 的內容：每個形態一筆，升級與轉職的成長範圍、學哪一組法術 | src src/include/table.h:264-282；src src/battle/btl_turn.c:1044-1057,1180 fd2_roll_stat_gain_and_show_message；ghidra 0x620A1 data_fd2_battle_character_growth_table | 修改 | 原寫「每職業」；索引是形態。「含升級 roll 組語+C 證據」已不在該文件，刪除 |
| enemy_data 的內容 | src src/include/table.h:179-189；ghidra 0x61AF9 data_fd2_battle_enemy_data_table | 保留 | |
| item_effect 的內容，含道具類型與使用效果代碼表 | src src/include/table.h:31-49,76-134；ghidra 0x602AD data_fd2_battle_item_effect_table；repo assets/tables/item_effect.md | 修改 | 原本沒提到代碼表，補上 |
| spell_effect 的內容，含範圍代碼 | src src/include/table.h:136-154；ghidra 0x619FD data_fd2_battle_spell_effect_table；repo assets/tables/spell_effect.md | 修改 | 補上範圍代碼 |
| spell_learning 的內容 | src src/include/table.h:325-342；src src/battle/btl_turn.c:1178-1180；ghidra 0x626B3 data_fd2_battle_spell_learning_table | 保留 | |
| job_crit 是各職業的基礎暴擊率 | src src/battle/battle.c:552,1167；ghidra 0x5239B data_fd2_battle_job_crit_rate_table | 修改 | 原寫「job 的暴擊率」並用 class_id；武器特效會再加，所以是基礎值。索引細節留在該文件 |
| job_magic_resist 是各職業承受魔法傷害的比例 | src src/battle/battle.c:322-340 fd2_calc_magic_damage；ghidra 0x51F96 data_fd2_battle_job_magic_resist_table | 修改 | 原寫 `dword[28]` 與 class_id；元素是有號 `int32`，索引用 job_id。型別與索引留在該文件 |
| job_allowed_items 是各職業可以裝備的道具類型，含全表 | src src/include/table.h:311-319；src src/ui_menu/status.c:94-110 fd2_check_job_can_equip_item；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；repo assets/tables/job_allowed_items.md | 修改 | 原寫 `byte[203]`，型別現在是 `job_allowed_items_entry[29]`，留在該文件；補上「含全表」 |
| movement_cost 是各職業走進每一種地形要花的移動力，含全表 | ghidra 0x4E170-0x4E188 fd2_flood_fill_neighbor_step；src src/table/table.c:597-635 fd2_get_movement_cost_table_for_job；ghidra 0x61646 data_fd2_battle_movement_cost_table；repo assets/tables/movement_cost.md | 修改 | 原寫「對 20 種 tile 屬性」，其實是地形類別；改成白話並補「含全表」 |
| class_promotion 是轉職後的職業與移動力加成，含全表 | src src/include/table.h:297-305；src src/ui_menu/promote.c:350-351；ghidra 0x615FE data_fd2_battle_class_promotion_data_table；repo assets/tables/class_promotion.md | 修改 | 補上「含全表」，型別留在該文件 |
| chapter_town_metadata 是城鎮外觀、神秘商店的隱藏熱鍵（含全表）與三家商店的清單格式 | src src/include/table.h:347-360；src src/field/chtrans.c:413,487-488；ghidra 0x6238D data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原以「外觀變體碼 / hotkey」描述，改成白話 |
| chapter_no_town_flag 是各章出戰前有沒有城鎮，含全表 | src src/table/chtab3.c:24-37 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:372；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；repo assets/tables/chapter_no_town_flag.md | 修改 | 原稱「story 章」與「battle 章」；這張表只表示出戰前有沒有城鎮 |

## L36-40 4:d8bad9b181ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CSV 是字模編號與字元的對照，供 `tools/` 的程式解碼 FDTXT.DAT | repo tools/decoders/fdtxt_parser.py:61,81-85；repo tools/cut_content/survey.py:264-267 | 保留 | |
| 欄位是 `glyph_id_hex,character` | repo assets/tables/glyph_id_to_character.csv:1-1 | 保留 | |
| 給人閱讀的版本是 glyph_table.md | repo assets/text/glyph_table.md；run 以自己的腳本逐格比對兩份檔案，1,824 個編號與字元全部相同 | 修改 | 原本沒有指出兩份是同一份對照 |
| 字模的格式與對照的由來 | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原寫 1824 個 16×16 字模與產生方式，正本在字模文件；「pixel-match 產生」也不完整，其中 100 格是依圖形填寫 |

## L42-55 10:1cc09266e7df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文件中的位址都是 Ghidra 的位址，`.object2` 在 0x5xxxx、`.object3` 在 0x6xxxx | ghidra 0x50000-0x556AF, 0x60000-0x634D1 | 保留 | |
| `FD2.EXE` 的 offset 是減 0x200 與減 0xC200 | data FD2.EXE+0x28B8-0x29DC；run 以自己的腳本讀 LE 標頭：資料頁從 0x10E00 起，三個 object 各占 63、4、4 頁，每頁 4096 bytes，13 張表照公式取出的 bytes 都與 FD2.LE 相同 | 保留 | |
| `FD2.LE` 的 offset 是減 0x2AB8 與減 0xEAB8 | data FD2.LE+0x0-0x124；run 以自己的腳本讀 LE 標頭：資料頁從 0xE548 起，13 張表的 bytes 與 FD2.EXE 相同 | 保留 | |
| 道具表的例子 0x602AD、0x540AD、0x517F5 | ghidra 0x602AD data_fd2_battle_item_effect_table；data FD2.EXE+0x540AD-0x540C3；data FD2.LE+0x517F5-0x5180B | 保留 | |
| 暴擊率表的例子 0x5239B、0x5219B、0x4F8E3 | ghidra 0x5239B data_fd2_battle_job_crit_rate_table；data FD2.EXE+0x5219B-0x521B6；data FD2.LE+0x4F8E3-0x4F8FE | 保留 | |
| 95 初版中這些表的內容相同，`.object3` 的表一律加 0x19014，例如道具表在 0x792C1 | ext 95 初版的 FD2.EXE（509,158 bytes，不在 repo）；run 以自己的腳本逐表比對：10 張 `.object3` 的表照這個差取出的 bytes 都與本版相同 | 修改 | 原寫「另一發行版，未複核」；已用 95 初版的執行檔核對 |
| `.object2` 的三張表沒有共同的差：0x76FAA、0x774BC、0x773FB | ext 95 初版的 FD2.EXE（509,158 bytes，不在 repo）offset 0x76FAA、0x774BC、0x773FB；run 以自己的腳本搜尋三張表的全部 bytes，在檔案中各只出現一次 | 修改 | 原寫 `.object2` 一律加 0x25014，並舉暴擊率表在 0x773AF 為例；實際只有魔法傷害比例表符合，暴擊率表在 0x774BC |

## L57-75 17:f72fa4d812c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具表與法術表的縮寫寫在各自的文件 | repo assets/tables/item_effect.md；repo assets/tables/spell_effect.md | 改成連結 | 原本在這裡重複列出兩張表的縮寫，而且道具的 K2、K3 等欄與該文件重複 |
| character_base 各縮寫的欄名 | src src/include/table.h:219-232；repo .claude/skills/fd2-knowledge/data/offsets.md:84-104 | 修改 | 原寫 `class_id`、`mv`、`initial_spells[4]`、`initial_items[6]`；現在是 `job_id`、`move_range`、`initial_spell_bitmap`、`equipped_items` 與 `carried_items` |
| enemy_data 各縮寫的欄名 | src src/include/table.h:179-189；repo .claude/skills/fd2-knowledge/data/offsets.md:255-268 | 修改 | 原寫 `class_id`、`hp`、`exp_reward` 等舊欄名；現在是 `job_id`、`move_range` 與 `_per_level` 結尾的係數欄 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 位址就等於執行期的記憶體位址 | repo tools/fd2_diff/extract_state.py:6-9；repo rebuild_info/link/le_layout.md:226-235 | 刪除 | 原在「位址空間換算」；DOS/4GW 載入時會把各區段搬到別的位址再修正引用，兩者並不相等 |
| 各檔案 offset 的由來（LE 模組從 0x28B8 開始、資料頁從 0xE548 開始） | repo rebuild_info/link/le_layout.md:154,200-203 | 刪除 | 原在「位址空間換算」；正本是 `le_layout.md`，索引只留換算用的差 |
| 魔抗、暴擊、章節分類等小表在 `.object2`，大表在 `.object3` | ghidra 0x51F96, 0x5239B, 0x526B9, 0x602AD | 刪除 | 原在換算表之後；與「看位址是 0x5xxxx 還是 0x6xxxx」重複，而且「章節 intro」是舊名 |
| character_growth 的縮寫直接用 ap_min、ap_max 等 10 個欄名 | src src/include/table.h:275-282 | 刪除 | 原在縮寫表；欄名已改成五個 `stat_growth_range`，這一列也沒有寫任何攻略縮寫 |
| 檔案清單各列的全域名稱、位址、筆數、大小 | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x620A1 data_fd2_battle_character_growth_table；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x619FD data_fd2_battle_spell_effect_table；ghidra 0x626B3 data_fd2_battle_spell_learning_table；ghidra 0x5239B data_fd2_battle_job_crit_rate_table；ghidra 0x51F96 data_fd2_battle_job_magic_resist_table；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；ghidra 0x61646 data_fd2_battle_movement_cost_table；ghidra 0x615FE data_fd2_battle_class_promotion_data_table；ghidra 0x6238D data_fd2_chapter_town_metadata_table；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table | 刪除 | 原在檔案清單；每份文件開頭都有同樣的內容，索引不重複 |
| 商店清單沒有獨立的表，內嵌在 31 bytes 的城鎮紀錄內 | src src/include/table.h:353-360 | 刪除 | 原在文件最後；`chapter_town_metadata.md` 的欄位表已有，檔案清單也已指向它 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| 0x4F8E3 | `FD2.LE` 的檔案 offset，不是 Ghidra 位址 |
