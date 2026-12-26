# assets/tables/job_allowed_items.md

判斷者：agent
commit：3489a5f25

## L3-7 4:d97fb4e29437

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object3` 的 0x6188A，29 筆 × 7 bytes = 203 bytes，最後 1 byte 在 0x61954 | ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；src src/include/table.h:316-323 | 保留 | |
| Ghidra 型別是 `job_allowed_items_entry[29]` | ghidra 0x6188A data_fd2_battle_job_allowed_items_table；ghidra /fd2/table/job_allowed_items_entry | 修改 | 原寫 `byte[203]`；Ghidra 現在用 7 bytes 的 struct |
| struct 定義與資料所在的檔案 | src src/include/table.h:316-319；src src/table/btltab3.c:419 data_fd2_battle_job_allowed_items_table | 修改 | 原文沒有寫，補上 |
| 緊接著是 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` | ghidra 0x61955 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 | 保留 | |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x5568A-0x55754 | 保留 | |
| 索引是 `job_id`，0x00..0x1C 都是有效的職業，不必減 1；暴擊率與魔法抗性的表要減 1 | ghidra 0x1C1E2-0x1C1E8 fd2_check_job_can_equip_item；ghidra 0x4E541-0x4E551 fd2_get_job_allowed_items_table_entry；src src/include/common.h:534-564；ghidra 0x1C792, 0x1C7AB fd2_calc_magic_damage；src src/table/btltab.c:232-240 | 修改 | 原寫職業只有 0..0x1A，最後兩筆是保留；0x1B（村民、卡納恩三世）與 0x1C（達克塞、沼澤怪物）都有單位使用 |

## L11-14 4:7afe21be10db

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0 是 6 個道具類型，0xFF 是沒用到的格 | ghidra /fd2/table/job_allowed_items_entry；ghidra 0x1C201-0x1C211 fd2_check_job_can_equip_item；ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table | 保留 | |
| +6 每一筆都是 0x01，沒有程式讀 | ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；ghidra 0x1C206-0x1C209 fd2_check_job_can_equip_item | 修改 | 原稱「row marker」；沒有程式讀它，看不出是標記，只寫值與沒有讀取端 |
| `reserved_06` 的條目見 C088 | repo cut_content/items.md | 改成連結 | 新增的連結 |

## L18-18 1:6ccb0e664283

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類型代碼包含哪些道具見 `item_effect.md` | repo assets/tables/item_effect.md | 改成連結 | 原本指到 `assets/items.md`；各類型的道具對照表在 `item_effect.md` 的「道具類型」 |

## L20-50 31:8eb1020e3986

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 29 個職業各自可以裝備的類型 | compare 職業 | 修改 | 原本只舉前三筆，其餘寫見 `assets/jobs.md`，但那份文件沒有這項資料；改成在這裡列出全部 29 筆 |
| 類型的中文種類名稱，與 `item_effect.md` 用的相同 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；data FDTXT.DAT[0]；src src/include/table.h:76-94 | 修改 | 原文只列代碼；依每個類型的道具名稱寫出種類，只有一件道具的類型直接用那件道具的名稱 |
| 0x14 以下列在武器，0x15 以上列在防具 | src src/include/table.h:97-100；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 修改 | 原文沒有區分，新增 |

## L52-55 4:7248e5c9403d

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有道具的類型是 0x02，所以盜賊依這張表沒有武器可以裝備；刀類都是 0x01 | ghidra 0x618BB-0x618C1 data_fd2_battle_job_allowed_items_table；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；data FDTXT.DAT[0] | 修改 | 原文沒有提到，新增；逐筆讀過 215 件道具的類型，沒有一件是 2 |
| 沒有角色是盜賊，也沒有角色會轉職成盜賊 | ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table | 修改 | 新增；角色表 32 筆與轉職表 36 筆的職業都沒有 0x07 |
| 0x0E..0x14 與 0x1C..0x1F 不在任何職業的清單中 | ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；data FDTXT.DAT[0] | 修改 | 新增 |
| 達克塞的職業是 0x1C | ghidra 0x62042 data_fd2_battle_character_base_table；src src/include/common.h:563 | 修改 | 原寫這一筆是保留的位置；它是達克塞實際使用的資料 |
| 沒有道具的武器類型見 C068b | repo cut_content/items.md | 改成連結 | 新增的連結 |
| 盜賊的裝備規定用不到，見 C068a | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L59-61 3:5fcb96dc29f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_check_job_can_equip_item` 經存取函式讀，是唯一的讀取端 | ghidra 0x4E54B fd2_get_job_allowed_items_table_entry；ghidra 0x1C1E8 fd2_check_job_can_equip_item | 保留 | |
| 存取函式回傳 `job_id` 那一筆的指標，不檢查範圍 | ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry；src src/table/table.c:571-573 fd2_get_job_allowed_items_table_entry | 修改 | 補上不檢查範圍 |
| 以道具的 `type` 依序比對 6 格，相同回傳 1，否則回傳 0 | ghidra 0x1C1F6-0x1C21F fd2_check_job_can_equip_item；src src/ui_menu/status.c:93-110 fd2_check_job_can_equip_item | 修改 | 原寫迴圈上界是 `5 < type_iter`；asm 是 `CMP EAX,6`／`JGE`，改用一般說法 |
| `type` 沒有 0xFF，沒用到的格不會符合 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 修改 | 新增；215 件道具的類型都在 0x01..0x22 |

## L63-67 4:d10c59b96bf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有裝備選單與商店購買兩處呼叫 | ghidra 0x1C060 fd2_equip_unequip_inventory_menu；ghidra 0x2F120 fd2_run_buy_item_menu | 保留 | |
| 裝備選單由戰場與城鎮共用 | ghidra 0x1BFC6 fd2_item_command_menu_dispatch；ghidra 0x2F8B5 fd2_run_equip_member_menu | 修改 | 新增 |
| 選了不能裝備的道具時沒有反應 | ghidra 0x1C060-0x1C06A fd2_equip_unequip_inventory_menu；src src/ui_menu/status.c:959 fd2_equip_unequip_inventory_menu | 修改 | 新增 |
| 買裝備時只列出能裝備的隊員，一個都沒有就不能買 | ghidra 0x2F0FA-0x2F1AB, 0x2F30F-0x2F327 fd2_run_buy_item_menu；src src/ui_menu/shop.c:332-363 fd2_run_buy_item_menu | 修改 | 原文只寫購買會經過這項檢查，補上結果 |
| `type` 在 0x20 以上的商品不檢查 | ghidra 0x2F10A-0x2F110, 0x2F12D-0x2F133 fd2_run_buy_item_menu | 修改 | 原寫「消費道具的使用路徑不經此檢查」；改成說明購買時略過檢查的條件 |
| 購買流程見 `town_menu.md` | repo program_info/town_menu.md | 保留 | |

## L69-70 2:84358bf1ad5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 登上戰場與加入隊伍時，裝備直接標成已裝備，不查這張表 | ghidra 0x10F06-0x10F31 fd2_init_runtime_char_for_battle；ghidra 0x1134D-0x1135E fd2_init_runtime_char_from_base_growth；ghidra 0x1C1E8 fd2_check_job_can_equip_item | 修改 | 新增；避免把這張表當成所有單位裝備的限制 |
| 角色資料表給哈諾短劍，但戰士的清單沒有刀劍，卸下後不能再裝回去 | ghidra 0x61DB9-0x61DD0 data_fd2_battle_character_base_table；ghidra 0x61898-0x6189E data_fd2_battle_job_allowed_items_table；ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x1C060-0x1C06A fd2_equip_unequip_inventory_menu | 修改 | 新增的例子 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三筆的 byte 內容 | ghidra 0x6188A-0x6189E data_fd2_battle_job_allowed_items_table | 刪除 | 原在「entry sample」；內容沒錯，但全部 29 筆已列成表，不必再舉例 |
| 逐職業可裝備清單見 `assets/jobs.md` | repo assets/jobs.md | 刪除 | 原在「全 29 rows」；那份文件反而連到這裡，兩邊互指而沒有資料，改由這份文件列出 |

## 比對 職業

```toml
kind = "table"
basis = "table.h 的 struct job_allowed_items_entry；fd2_check_job_can_equip_item 以 job_id 為索引、比對 6 個 item_types（0x1C1E2-0x1C211）。職業名稱是 FDTXT 第 0 筆第 job_id + 0x96 頁（0x1822C-0x18235）。0x14 以下是武器，其餘是防具，0xFF 是空格。只有一件道具的類型用那件道具的名稱，其他類型的名稱由判斷者依道具名稱寫在 values"
heading = "各職業可以裝備的類型"

[source]
symbol = "data_fd2_battle_job_allowed_items_table"

[columns]
"編號" = 'f"0x{i:02X}"'
"職業" = 'text(0x96 + i).strip() or "（空白）"'
"武器" = '"、".join((v["kind"].get(f"{t:02X}") or text(0xB5 + [x.type for x in table("data_fd2_battle_item_effect_table")].index(t))) + f" 0x{t:02X}" for t in e.item_types if t <= 0x14) or "—"'
"防具" = '"、".join(v["kind"][f"{t:02X}"] + f" 0x{t:02X}" for t in e.item_types if 0x14 < t < 0xFF) or "—"'

[values]
kind = { 01 = "刀劍", 02 = "沒有道具的類型", 03 = "槍矛", 04 = "斧鎚", 05 = "弓", 06 = "棍杖", 07 = "爪與指環", 08 = "機械手臂", 15 = "布衣類", 16 = "皮甲類", 17 = "鎖甲與鱗甲", 18 = "鎧甲", 19 = "袍", 1A = "武道服類", 1B = "機械裝甲" }
```
