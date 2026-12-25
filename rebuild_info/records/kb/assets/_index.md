# assets/_index.md

判斷者：agent
commit：0702a0b8a

## L3-6 3:e16391450235

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾是遊戲內容：角色、單位、道具、法術、職業、種族的名稱與數值，以及遊戲文字 | repo assets/characters.md；repo assets/enemies.md；repo assets/items.md；repo assets/spells.md；repo assets/jobs.md；repo assets/races.md；repo assets/text/_index.md | 修改 | 原分成「可讀數值正典、橋接層資料表、章節與文字」三層；資料表也有以它為準的數值，章節不在這個資料夾，所以不再這樣分 |
| 程式如何使用資料、資源檔格式各在哪裡 | repo program_info/_index.md；repo resource_info/_index.md | 修改 | 原以「玩家視角、程式視角、檔案視角」描述，放在文末；改成白話並加連結 |
| 各章的敵人、寶物、商店、事件與對話在 chapters/ | repo chapters/_index.md；repo chapters/chapter_04.md | 修改 | 原寫成本資料夾底下的 `chapters/` 子資料夾並重述它的內容；它在 repo 的最上層，改成一個連結 |

## L12-17 6:baa55fbba114

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| characters.md 的內容 | repo assets/characters.md:1-209 | 修改 | 原寫「32 角色、出場屬性、升級成長、法術習得」；補上加入的時機與條件，成長是依形態列出 |
| enemies.md 的內容：種族、職業、移動力，每等級的能力與經驗值係數 | repo assets/enemies.md:1-100；src src/include/table.h:179-189；ghidra 0x61AF9 data_fd2_battle_enemy_data_table | 修改 | 原以 HP/MP/AP/DP/DX/EX 縮寫描述，沒有提到種族、職業與移動力 |
| items.md 的內容 | repo assets/items.md:1-308 | 修改 | 原寫「效果一覽」；實際有數值、使用效果、買價、各類型最強的裝備與玩家拿不到的道具 |
| spells.md 的內容 | repo assets/spells.md:1-133 | 修改 | 原只列分類，改寫它列出的內容 |
| jobs.md 的內容：魔法抗性、暴擊率、復活單價、角色與單位、轉職物品、職業的影響 | repo assets/jobs.md:1-99；src src/include/common.h:534-573 | 修改 | 原寫「27 職業：魔抗 / 暴擊率 / 轉職物品」；職業編號有 29 個，數量不在索引重複，內容補齊 |
| races.md 的內容 | repo assets/races.md:1-50 | 修改 | 原寫「race_id 與種族名稱的對照」；現在也列出角色、單位與種族的影響 |

## L21-23 3:60b04bc5c63c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| names.md 是名稱表與對白、結局、攻略本寫法的對照 | repo assets/names.md:1-27 | 修改 | 原寫「角色譯名異名收斂」，還列「各 KB 用字」；該文件只對照遊戲文字與攻略本的寫法 |
| proper_nouns.md 是中文名與英文識別字的對照表 | repo assets/proper_nouns.md:1-480 | 修改 | 原附總數與「待修正清單」；數量與欄位說明在該檔，不在索引重複 |
| 由工具產生，正本與產生方式寫在該檔開頭 | repo tools/proper_noun_inventory/render_table.py:1-20；repo assets/proper_nouns.md:9 | 修改 | 原本沒有提醒這份檔案不可直接修改 |
| 命名規則見 GLOSSARY.md | repo GLOSSARY.md | 保留 | |

## L27-28 2:6e970444810e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tables/ 是執行檔中主要資料表的位址、欄位、索引方式與讀取的函式 | repo assets/tables/_index.md | 改成連結 | 原逐一列舉各張表，還寫「story/battle 章別分派」與「城鎮 metadata」；逐表說明的正本是 `tables/_index.md`，那張表記的是各章出戰前有沒有城鎮 |
| 可裝備的道具類型、地形移動花費、轉職路線等數值以 tables/ 為準 | repo assets/tables/job_allowed_items.md；repo assets/tables/movement_cost.md；repo assets/tables/class_promotion.md；ghidra 0x6188A data_fd2_battle_job_allowed_items_table；ghidra 0x61646 data_fd2_battle_movement_cost_table；ghidra 0x615FE data_fd2_battle_class_promotion_data_table | 修改 | 原寫「只放 struct／位址／邊界，數值一律引用正典檔」；這幾張表的全部數值就在 tables/ |
| text/ 是不屬於各章對話的文字全文，以及字模編號與文字的對照表 | repo assets/text/_index.md；repo assets/text/global_text.md；repo assets/text/endgame_text.md；repo assets/text/glyph_table.md | 修改 | 原寫「entry 0 全遊戲共用文字庫、結局與序章文字、glyph lookup table」，改成白話 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可讀數值唯一寫在 assets/*.md，tables/ 只引用 | repo assets/tables/_index.md；repo assets/tables/movement_cost.md | 刪除 | 原在「數值正典」開頭；可裝備類型、移動花費、轉職資料的全表都在 tables/ |
| 跨章機制（結局分歧、條件招募、獎勵鏈）與 30 章對照總表見 chapters/_index.md | repo chapters/_index.md | 刪除 | 原在「chapters/」一節；那是 `chapters/_index.md` 自己的內容，這裡留連結就夠 |
