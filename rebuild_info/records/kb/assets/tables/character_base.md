# assets/tables/character_base.md

判斷者：agent
commit：c530ae994

## L3-5 3:46d0766cad3b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x61DA1，32 筆，每筆 24 bytes，共 768 bytes | ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x4E4EE-0x4E4FB fd2_get_char_base_entry | 保留 | |
| 內容是 32 名角色的種族、職業與初始能力 | ghidra 0x112EE-0x11422 fd2_init_runtime_char_from_base_growth；src src/table/btltab3.c:638-671 data_fd2_battle_character_base_table | 修改 | 原文沒有說明這張表是什麼，補上 |
| 型別是 `character_base[32]`，struct 在 table.h，資料在 btltab3.c | ghidra /fd2/table/character_base；ghidra 0x61DA1 data_fd2_battle_character_base_table；src src/include/table.h:219-232 character_base；src src/table/btltab3.c:638 data_fd2_battle_character_base_table | 修改 | 原寫 Ghidra 型別是 `char_base_entry[32]`，實際名稱是 `character_base[32]`；補上資料所在的檔案 |
| 表後緊接 0x620A1 的成長表 | ghidra 0x620A1 data_fd2_battle_character_growth_table | 修改 | 新增，與其他表的寫法一致 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x55BA1-0x55EA0 | 保留 | |

## L7-7 1:3b08e7b18b45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各角色的數值見 `assets/characters.md` | repo assets/characters.md | 改成連結 | 原本是文末的一節，只寫路徑；改成連結並移到開頭 |

## L11-24 14:352caca2e7a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0 種族、+1 職業 | ghidra 0x113AF-0x113B7 fd2_init_runtime_char_from_base_growth；ghidra 0x10E78-0x10E84 fd2_init_runtime_char_for_battle；src src/include/table.h:220-221 | 修改 | 職業欄原寫 `class_id`，實際欄名是 `job_id` |
| +2 是加入隊伍時的等級 | ghidra 0x112EE-0x112F2, 0x113BA-0x113BE fd2_init_runtime_char_from_base_growth；ghidra 0x10D8A-0x10D8E, 0x10F9D-0x10FA5 fd2_init_runtime_char_for_battle | 修改 | 原寫「出場時等級」；在戰場上出場時的等級取自出場紀錄，這一欄只在加入隊伍時使用 |
| +3、+5 是 1 級時的 HP、MP | ghidra 0x112F6-0x1131B fd2_init_runtime_char_from_base_growth；ghidra 0x10E42-0x10E65 fd2_init_runtime_char_for_battle | 修改 | 原寫「基礎 HP」「基礎 MP」；成長乘的是等級減 1，所以欄位的值就是 1 級的值 |
| +7 是移動力，與等級無關 | ghidra 0x11404-0x11407 fd2_init_runtime_char_from_base_growth；ghidra 0x10EA7-0x10EAA fd2_init_runtime_char_for_battle | 修改 | 欄名由 `mv` 改成 `move_range` |
| +8 是 4 bytes 的位元陣列，每個位元代表一項法術 | ghidra 0x11399-0x113A3 fd2_init_runtime_char_from_base_growth；ghidra 0x1D7D7-0x1D802 fd2_grant_spell_to_char；src src/include/table.h:226 | 修改 | 原寫欄名 `initial_spells`，是 4 個法術編號、0 表示沒有；實際上整段複製成已學會法術的位元陣列 |
| +12 的 2 件是已裝備的道具，放進第 0、1 格 | ghidra 0x1134D-0x1135E fd2_init_runtime_char_from_base_growth；src src/include/table.h:227 | 修改 | 原寫 `initial_items[6]`，6 件都是「初始裝備」；實際分成 2 件裝備與 4 件攜帶 |
| +14 的 4 件是沒有裝備的道具，放進第 2～5 格，0xFF 是空格 | ghidra 0x11361-0x1138F fd2_init_runtime_char_from_base_growth；src src/include/table.h:228 | 修改 | 同上，由 `initial_items` 拆出來的 `carried_items` |
| +18、+20、+22 是還沒有加上等級成長的 AP、DP、DX，AP、DP 不含裝備 | ghidra 0x1131F-0x11333, 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth；ghidra 0x10E69-0x10EB9 fd2_init_runtime_char_for_battle；src src/include/common.h:686-687 | 修改 | 原寫「基礎攻擊力」「基礎防禦力」「基礎敏捷 / 迴避」；改用遊戲的能力名稱並說明是哪一個時候的值 |

## L26-27 2:b18876412581

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略本縮寫與欄名的對應 | src src/include/table.h:219-232；repo .claude/skills/fd2-knowledge/data/offsets.md:84-104 | 保留 | 由 `assets/tables/_index.md` 移來 |

## L29-34 4:9426af6e5ea3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 2 bytes 的能力欄位是無號 16 位元，低位在前 | ghidra 0x11301, 0x11315, 0x1131F, 0x11327, 0x1132F fd2_init_runtime_char_from_base_growth | 保留 | 原本在表格中逐欄註明，合併成一句 |
| 第 n 個 byte 的位元 b 是法術 n × 8 + b，能表示 0x00～0x1F | ghidra 0x1D7D7-0x1D802 fd2_grant_spell_to_char；src src/spell/spellsel.c:35-63 fd2_build_usable_spell_list | 修改 | 新增；原文把這 4 bytes 當成法術編號 |
| 角色資料的位元陣列有 5 bytes，加入時第 5 個清為 0 | ghidra 0x11399-0x113AB fd2_init_runtime_char_from_base_growth；src src/include/common.h:38,676 | 修改 | 新增 |
| 索菲亞的 `00 40 40 00` 是回復術與封咒術 | ghidra 0x61EB1-0x61EB4 data_fd2_battle_character_base_table；src src/include/common.h:620,628 | 修改 | 新增的範例；索爾沒有法術，看不出位元的讀法 |
| 兩件裝備一律標成已裝備，不檢查 0xFF；32 筆都有道具 | ghidra 0x1134D-0x1135E fd2_init_runtime_char_from_base_growth；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table | 修改 | 原寫 6 格都以 0xFF 表示空格；32 筆的 +12、+13 逐一看過，沒有 0xFF |
| 第 6、7 格在加入時是空的 | ghidra 0x11391-0x11395 fd2_init_runtime_char_from_base_growth | 修改 | 新增 |

## L38-45 6:177fdd7a2a06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引是角色編號 0x00～0x1F，存取函式不檢查範圍 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry；ghidra 0x112CE-0x112D2 fd2_init_runtime_char_from_base_growth；ghidra 0x10E28-0x10E2C fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫，補上 |
| 只有兩個函式經存取函式讀這張表 | ghidra 0x112D2 fd2_init_runtime_char_from_base_growth；ghidra 0x10E2C fd2_init_runtime_char_for_battle；ghidra 0x4E4F5 fd2_get_char_base_entry | 修改 | 原文只寫出場的 0x10C50，漏了角色加入隊伍的 0x112A5。Ghidra 的交叉參照只有這兩個呼叫 |
| 加入隊伍的函式讀全部欄位 | ghidra 0x112EE-0x11407 fd2_init_runtime_char_from_base_growth | 修改 | 新增 |
| 出場函式的等級、法術與道具取自出場紀錄，其他欄位取自本表 | ghidra 0x10D8A-0x10D8E, 0x10E4E-0x10EAA, 0x10F06-0x10F4B, 0x10F7F-0x10F8D fd2_init_runtime_char_for_battle | 修改 | 原寫出場時由本表建立整個單位，沒有區分這三項 |
| 編號 0x44 以上改用敵方資料表 | ghidra 0x10D99-0x10DAC fd2_init_runtime_char_for_battle；src src/include/common.h:527 | 保留 | |

## L47-49 3:2d548f577a5f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式都把同一名角色的最小成長加到能力上 | ghidra 0x112DE-0x1131B, 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth；ghidra 0x10E36-0x10EB9 fd2_init_runtime_char_for_battle | 保留 | |
| 公式見 `battle.md` | repo program_info/battle.md | 改成連結 | 原文在這裡重複寫出 HP／MP 與 AP／DP／DX 的公式，並說完整公式在 `characters.md`；正本是 `battle.md`「出場數值 pipeline」 |
| 以出場紀錄的內容留在隊伍中的角色見 `characters.md` | repo assets/characters.md | 改成連結 | 新增；只看本表會以為這些角色的等級、道具與法術就是表中的值 |

## L53-66 12:941f4414218f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索爾的 24 bytes | ghidra 0x61DA1-0x61DB8 data_fd2_battle_character_base_table；data FD2.EXE+0x55BA1-0x55BB8 | 保留 | |
| 各欄的值：種族 1、職業 1、等級 1、HP 42、MP 0、移動力 4、沒有法術、AP／DP／DX 都是 0 | ghidra 0x61DA1-0x61DB8 data_fd2_battle_character_base_table；src src/include/common.h:536,585 | 修改 | 數值不變，欄名改成實際的欄名 |
| 裝備短劍與皮甲，攜帶藥草，其餘三格是空的 | ghidra 0x61DAD-0x61DB2 data_fd2_battle_character_base_table；src src/include/common.h:119,251,311 | 修改 | 原寫「短劍 / item 0x84 / item 0xC0 + 3 空 slot」，都算裝備；補上名稱並分成裝備與攜帶 |
| 1 級加入時 AP 6、DP 4、DX 2、HP 42 | ghidra 0x620A1-0x620AB data_fd2_battle_character_growth_table；ghidra 0x112F6-0x1131B, 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth | 修改 | 原寫「基礎全 0，實際靠 LV × growth + 裝備」，改成實際算出的值 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引 0 的前 4 個 byte 可以當定位用的特徵 | ghidra 0x61DA1 data_fd2_battle_character_base_table | 刪除 | 原在第一段；表的位址已經確定，不需要靠特徵尋找 |
| 各欄的攻略縮寫 | repo assets/tables/_index.md | 刪除 | 原在欄位表；縮寫的對照集中在 `_index.md` 的「攻略縮寫 ↔ table.h 正式欄名」 |
