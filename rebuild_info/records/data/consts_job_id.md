# consts_job_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

職業編號是 `runtime_char` +0x20 `job_id` 的值（0x00–0x1C，共 29 個）。同一個編號也是 `class_promotion_data_entry.job_id`（0x615FE 的轉職表每筆第 1 個 byte，0x31569-0x31573 寫進 +0x20）、`character_base.job_id` 與 `enemy_data.job_id`（出場時原樣複製到 +0x20），以及職業可用道具表、移動消耗表的列索引。本單位把這個空間寫成兩個列舉，放在 `src/include/common.h`（`runtime_char` 所在的共用 header；戰鬥、法術、選單、過場多個子系統都比較這些值），Ghidra category `/fd2/common`。

### enum job_id：編號本身

29 個職業全部列出。0x00–0x1A 的常數名是 `JOB_` 加 assets/proper_nouns.md「職業」的識別字（`JOB_NONE` = 0x00 … `JOB_UNKNOWN` = 0x1A），名稱是對照表的封閉事實（FDTXT.DAT 名稱頁），不需要逐個判斷（唯一的例外是 0x00：它不是職業，名稱頁 0x96 是種族 0x0A「龍」的，所以叫 `JOB_NONE`，依據見 `requests/62-password_screen_and_job_none.md`）；其他單位之後退回的同類常數可以直接取用，不必再改 header。

0x1B 與 0x1C 也是職業編號（依據逐項讀過）：

- 值確實會進入 `runtime_char.job_id`：fd2_init_runtime_char_for_battle 對角色編號 ≥ 0x44 的單位（0x10D99 `CMP …,0x44`／`JL`）以 0x10DA4-0x10DAC 取得敵方資料表的記錄，0x10DDB `MOV DL,byte ptr [EAX+0x1]`、0x10DDE `MOV byte ptr [EBX+0x20],DL` 把 +1 原樣寫進 +0x20。read_memory 0x61AF9（680 byte，68 筆 × 10）：索引 0x41、0x42、0x43（單位 0x85 女村民、0x86 男村民、0x87 卡納恩三世）的 +1 是 0x1B，索引 0x35（單位 0x79 沼澤怪物）的 +1 是 0x1C；其他 64 筆的 +1 都在 0x01–0x1A。
- 角色基礎表也用到 0x1C：read_memory 0x61DA1（768 byte，32 筆 × 24，`character_base`）第 0x1C 筆（達克塞，0x62041 起 `05 1C 0A 2C`）的 +1 是 0x1C（0x62042）；32 筆中只有這一筆大於 0x19（最後兩筆是 0x19）。這個值原樣寫進 `runtime_char.job_id` 的地方有兩處：fd2_init_runtime_char_for_battle 0x10E81 `MOV CL,byte ptr [EDI+0x1]`／0x10E84 `MOV byte ptr [EBP+0x20],CL`，以及 fd2_init_runtime_char_from_base_growth 0x113B4 `MOV AL,byte ptr [EDI+0x1]`／0x113B7 `MOV byte ptr [ESI+0x20],AL`。
- 名稱頁存在：職業名稱頁 = `job_id` + 0x96（`GAME_TEXT_JOB_NAME_BASE`，consts_fdtxt_page.md 列出的 0x1822C-0x1823C 等四處），以 tools/proper_noun_inventory/extract_names.py 解遊戲檔 FDTXT.DAT entry 0：頁 0xB1（0x96 + 0x1B）是兩個全形空白「　　」，頁 0xB2（0x96 + 0x1C）是「？？？」，頁 0xB3、0xB4 是空頁，頁 0xB5 起是道具名稱。所以名稱表其實有 29 頁（0x96–0xB2），對照表只收了前 27 頁。
- 每職業的表都有這兩列，而且內容是實際設定：移動消耗表 0x61646 是 29 列 × 20 byte（580 byte），第 0x1C 列是 `20,20,20,20,1,20,1,…`，與其他列都不同（職業 0x1C 的列，使用者是沼澤怪物（敵方資料表索引 0x35）與達克塞（角色基礎表第 0x1C 筆））；職業可用道具表 0x6188A 是 29 列 × 7 byte，第 0x1B 列全是 0xFF（村民與國王不能裝備），第 0x1C 列是 `07 15 1A`；以 `job_id - 1` 為索引的魔法抗性表（battle.h `[28]`）、會心率表（`[28]`）、腳步聲表（第 0x1C 項是 1..0x1C 的最後一項，src/table/audtab.c 註解）也都涵蓋到 0x1C。

兩個值的常數名（對照表沒有這兩筆，由本紀錄決定，對照表的補充交給第 39 張）：

| 常數 | 值 | 名稱頁 | 使用的單位 | 命名理由 |
| --- | --- | --- | --- | --- |
| `JOB_BLANK` | 0x1B | 0xB1「　　」 | 0x85 女村民、0x86 男村民、0x87 卡納恩三世 | 名稱頁顯示成空白。GLOSSARY「空槽」把名稱頁空白的編號叫 `UNUSED_xx`，但這個編號有三個單位使用，叫 UNUSED 會誤導，所以取字面的 `BLANK` |
| `JOB_UNKNOWN_1C` | 0x1C | 0xB2「？？？」 | 沼澤怪物（單位 0x79，敵方資料表索引 0x35，0x61D0C）與達克塞（角色基礎表第 0x1C 筆，0x62042） | 名稱表正名與 0x1A 同為「？？？」，0x1A 已是 `UNKNOWN`；GLOSSARY 避免 `_2` 這類版本號字尾，所以加上編號字尾（與 `UNUSED_xx`、`PLACEHOLDER_xx` 的編號字尾同一形式）。使用者有兩個單位不影響這個理由：名稱頁仍是「？？？」，名稱不取自任一個使用者 |

本單位候選中以單一職業使用的三個值（全部讀過 asm）：

| 常數 | 值 | 用途與位址 |
| --- | --- | --- |
| `JOB_DRAGON_KNIGHT` | 0x13 | fd2_check_char_is_flying：0x1F1AC 以 MOVZX 讀 +0x20，0x1F1B0 與 0x13 比較，0x1F1B3 相等就跳到 0x1F1C3 回 1（與種族 4／5 並列的條件，0x1F1B5-0x1F1C1） |
| `JOB_MECH` | 0x19 | fd2_cast_status_inflict_spell：0x22D9C 讀 +0x20 到 DL，0x22DAD 零擴展，0x22DB0 與 0x19 比較，0x22DB3 相等就跳到 0x22E16（不擲亂數，直接顯示未命中） |
| `JOB_UNKNOWN` | 0x1A | 同上的第二個相等比較（0x22DB5、0x22DB8） |

### enum job_id_range：編號空間的分界

分界值另放一個列舉，不與 `job_id` 的成員同值並列（Ghidra 的 enum 中同值的兩個名稱只會顯示其中一個；做法與 rebuild_info/records/data/consts_char_id.md 的 `char_id_range` 相同）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `JOB_BASIC_LAST` | 0x08 | 最後一個基礎職業（武者）。`job_id` 有號大於它才進入「等級加 0x1E」的分支：8 個函式的 `CMP reg,0x8`／`JLE`（0x1C9A4-0x1C9A7、0x221D0-0x221D3、0x2279F-0x227A2、0x228E4-0x228E7、0x22A14-0x22A17、0x22B6C-0x22B6F、0x22C8B-0x22C8E、0x19031-0x19034） |
| `JOB_ADVANCED_END` | 0x19 | 進階職業範圍的結尾（不含）：最後一個進階職業是 0x18 武聖，0x19 是機兵。`job_id` 有號小於它才加 0x1E：7 個函式的 `CMP reg,0x19`／`JGE`（0x1C9A9-0x1C9AC、0x221D5-0x221D8、0x227A4-0x227A7、0x228E9-0x228EC、0x22A19-0x22A1C、0x22B71-0x22B74、0x22C90-0x22C93） |
| `JOB_COUNT` | 29 | 職業編號的個數（0x00–0x1C），也就是每職業表的列數：移動消耗表 580 byte ÷ 20 = 29 列（0x61646-0x61889，結尾正好接 0x6188A）、職業可用道具表 203 byte ÷ 7 = 29 列（0x6188A-0x61954，結尾接 0x61955），兩者以 `job_id` 為列索引（0x4E555 `job_id * 0x14 + 0x61646`、0x4E53E `job_id * 7 + 0x6188A`）。沒有任何 asm 候選使用它；值由上面三項封閉事實（敵方資料表的值域、名稱頁、表的列數）決定 |

- 「基礎／進階」的命名依據：轉職表 0x615FE 的 36 筆（read_memory 0x615FE，72 byte）第 1 個 byte 全部落在 9–0x18（09 0A 09 0A 0B 0B 0B 0B 0C 0D 0E 0E 10 0C 0D 10 0A 0F 11 12 15 12 13 13 13 13 14 16 16 16 18 14 16 18 12 17），也就是轉職後的職業正好是 9–0x18 這一段；1–8 是轉職前的職業。知識庫（program_info/spell.md、assets/enemies.md）也把 9–0x18 叫進階職業。
- 兩個邊界一起出現的 7 處是同一條規則：對象的等級（+0x21）在職業 9–0x18 時加 0x1E，再用來算經驗值。加上去的 0x1E 屬 consts_exp_level_rule（見「交出的事項」）。
- 0x19031（fd2_player_inline_action_menu_dispatch）只有下界：`CMP EAX,0x8`／`JLE 0x19039`，沒有與 0x19 的比較，所以在那裡職業 0x19、0x1A 也加 0x1E。這個 8 與其他 7 處的 8 是同一個意義（最後一個基礎職業），留在同一組，寫成 `JOB_BASIC_LAST`。
- common.h 原有的 `#define JOB_ID_MAX 0x1A` 已刪除：src/ 沒有任何使用處，而且最大的職業編號其實是 0x1C；不另立「最大值」常數，範圍由 `JOB_COUNT` 表達。
- `JOB_COUNT` 留在 `job_id_range`，不放進 `enum job_id`：它不是一個職業，與 `JOB_ADVANCED_END` 同樣是編號空間的分界。每職業表的陣列長度宣告（table.h `[29]`、btltab3.c 的定義）維持字面值，不改寫成 `JOB_COUNT`（那些宣告屬 object3_00060000，已套用並通過關卡；本紀錄只修正它們註解中錯誤的「27 個職業加 2 列保留」）。

### 欄位註明

- `runtime_char.job_id`（common.h，uint8）與 `class_promotion_data_entry.job_id`（table.h，uint8）加上 `/* enum job_id */`。
- `fd2_get_job_allowed_items_table_entry(int job_id)` 與 `fd2_get_movement_cost_table_for_job(int job_id)` 的參數不加：Ghidra 的一個 enum 只有一種大小，`job_id` 依欄位是 1 byte，4 byte 的參數無法對應（與 consts_char_id.md 對 uint32 參數的處理相同）。

## 型別、長度、邊界與依據

- 值域 0x00–0x1C，1 byte 放得下。`runtime_char.job_id` 的讀取都是零擴展（MOVZX：0x1C9A0、0x221CC、0x2279B、0x228E0、0x22A10、0x22B68、0x22C87、0x1902D、0x1F1AC；0x22D9C 以 `MOV DL` 讀 1 byte 後 0x22DAD `MOVZX EAX,DL`），維持 uint8。
- 本設計沒有任何宣告成 enum 型別的儲存，版面不受影響。Ghidra 端 `job_id` 依兩個 uint8 欄位的註明建立成 1 byte；`job_id_range` 沒有被任何儲存註明，由腳本取放得下的最小大小。
- 號性：大小比較全部是有號跳躍（JLE／JGE，位址見上表）。`job_id` 是 uint8，與常數比大小時條件跳躍本來就是有號的，常數加不加 `(int)` 指令都相同（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」所列以外的用法）；src/ 中兩種寫法都有。相等比較（0x1F1B3、0x22DB3、0x22DB8 的 JZ）不受常數號性影響，直接寫常數名。
- 邊界的方向照 asm：`CMP x,0x8`／`JLE` 跳過 = `job_id > 8`；`CMP x,0x19`／`JGE` 跳過 = `job_id < 0x19`。src/ 寫成 `job_id > JOB_BASIC_LAST`、`job_id < JOB_ADVANCED_END`，方向與立即數都和 asm 相同。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「交出的事項」：進階職業範圍的邊界 8 與 0x19（0x1C9A4／0x1C9A9 等 8 個函式共 16 筆，加上 0x19031 的 8）。逐筆讀過 asm：實際是 7 個函式各一對邊界（0x1C9A4／0x1C9A9、0x221D0／0x221D5、0x2279F／0x227A4、0x228E4／0x228E9、0x22A14／0x22A19、0x22B6C／0x22B71、0x22C8B／0x22C90，共 14 筆），加上 0x19031 只有下界的 1 筆，寫成 `JOB_BASIC_LAST`、`JOB_ADVANCED_END`。該項的「8 個函式共 16 筆」是筆數誤算：第 8 個函式 fd2_cast_status_inflict_spell 的 0x22DB0（0x19）與 0x22DB5（0x1A）不是範圍邊界，是兩個相等比較（0x22DB3、0x22DB8 的 JZ），寫成 `JOB_MECH`、`JOB_UNKNOWN`；這與第 1 階段紀錄 I:00022db0:1（「職業編號 0x19（機兵）：狀態無效的職業之一」）、runtime_char.md 對這筆的個別決定、知識庫 program_info/spell.md（job_id 0x19／0x1A 不會中狀態）一致，沒有推翻任何既有說法。同一段指令加上去的 30（0x1C9AE 等）屬 consts_exp_level_rule，見「交出的事項」。
- rebuild_info/records/data/runtime_char.md「決定」退回的 0x13（0x1F1B0）：龍騎士，`JOB_DRAGON_KNIGHT`。
- rebuild_info/records/data/enemy_data.md「重大翻案」第 1 項與「交出的事項」的 consts_job_id 一則（0x10DDB-0x10DDE）：同意。讀過 0x10D99-0x10E1D 與 read_memory 0x61AF9 的 68 筆，0x1B（索引 0x41–0x43）與 0x1C（索引 0x35）確實寫進 `runtime_char.job_id`；名稱頁 0xB1、0xB2 與每職業表的第 0x1B、0x1C 列都存在（見「設計」）。`enum job_id` 補上 `JOB_BLANK`、`JOB_UNKNOWN_1C`，`JOB_COUNT` 改為 29（0x00–0x1C），並修正 src/ 中「27 個職業、第 27–28 列保留」的註解（見「套用」）；知識庫與對照表的說法交給第 39 張（見「交出的事項」）。
- rebuild_info/records/data/character_base.md「交出的事項」給 consts_job_id 的一則（0x62042）：同意。read_memory 0x62041 是 `05 1C 0A 2C`，第 0x1C 筆（達克塞）的 `job_id` 是 0x1C；0x61DA1 起 32 筆中只有這一筆大於 0x19。這個值原樣寫進 `runtime_char.job_id`：fd2_init_runtime_char_for_battle 0x10E81 `MOV CL,byte ptr [EDI+0x1]`／0x10E84 `MOV byte ptr [EBP+0x20],CL`，fd2_init_runtime_char_from_base_growth 0x113B4 `MOV AL,byte ptr [EDI+0x1]`／0x113B7 `MOV byte ptr [ESI+0x20],AL`。所以 0x1C 有兩個使用者（沼澤怪物與達克塞），以 `JOB_UNKNOWN_1C` 命名，`JOB_COUNT` 改為 29；該則提到的職業 0x1B（敵方資料表索引 0x41～0x43）與 29 列的每職業表也已在「設計」處理。`character_base.job_id` 註明 `enum job_id` 維持不變，值域現在涵蓋 0x1C。
- rebuild_info/records/data/object3_00060000.md「交出的事項」：`class_promotion_data_entry.job_id`（0x31571-0x31573 寫進 `runtime_char` 的 `job_id`）加 `/* enum job_id */`，已列入「套用」；`data_fd2_battle_job_allowed_items_table`、`data_fd2_battle_movement_cost_table` 的列索引是職業編號，但兩個存取函式的參數是 4 byte 的 int，不加註明（理由見「設計」）。

## 重大翻案

- 知識庫 program_info/spell.md 說行動選單把累計經驗值除以「等級（進階職業再加 30）」，其實那一處只檢查職業編號大於 8、沒有上限，所以職業 0x19 機兵與 0x1A ？？？在那裡也會加 30；其他 7 處（回復、輔助法術）才有「小於 0x19」的上限（0x19031-0x19036 對照 0x1C9A4-0x1C9AE）。
- 職業編號不是 27 個而是 29 個（0x00–0x1C）：女村民、男村民、卡納恩三世的職業是 0x1B（名稱顯示成空白），沼澤怪物（敵方資料表索引 0x35）與達克塞（角色基礎表第 0x1C 筆）的職業是 0x1C（名稱顯示「？？？」），移動消耗表與可用道具表的最後兩列就是這兩個職業的實際設定，不是保留列；推翻 common.h、table.h、src/table/btltab3.c、src/table/table.c 的「27 個職業」與 assets/proper_nouns.md「職業 共 27 筆」（0x10DDB-0x10DDE、0x10E81-0x10E84、0x113B4-0x113B7 複製職業；敵方資料表 0x61AF9 索引 0x35、0x41–0x43 的第 2 個 byte；角色基礎表 0x62042；FDTXT.DAT entry 0 頁 0xB1、0xB2；0x61646 第 0x1C 列）。

## 交出的事項

- **consts_exp_level_rule**：職業 9–0x18 的等級加成 0x1E 在 0x1C9AE、0x221DA、0x227A9、0x228EE、0x22A1E、0x22B76、0x22C95、0x19036 共 8 處；條件已由本紀錄寫成 `job_id > (int)JOB_BASIC_LAST && job_id < (int)JOB_ADVANCED_END`（0x19036 那一處只有前半）。該單位已把 0x1E 寫成 `ADVANCED_JOB_LEVEL_BONUS`（rebuild_info/records/data/consts_exp_level_rule.md），沒有為職業範圍另取常數；兩邊的寫法一致。
- **rest_battle_battle**：普通攻擊的經驗值除數有同一組職業邊界，兩個函式、四筆，都是該單位的必要候選（本單位讀過這兩段 asm）：
  - fd2_execute_attack_damage_calculation：0x1EFF0 `MOVZX EDX,byte ptr [EDI+0x20]`（攻擊方的 `job_id`）、0x1EFF4 `CMP EDX,0x8`／0x1EFF7 `JLE 0x1EFFE`（I:0001eff4:1）、0x1EFF9 `CMP EDX,0x19`／0x1EFFC `JL 0x1F007`（I:0001eff9:1）。src/battle/battle.c 第 968 行 `pAttacker[0x20] > 8 && pAttacker[0x20] < 0x19`。
  - fd2_calculate_combat_hit_outcome：0x2A227 `MOVZX EDX,byte ptr [EBP+0x20]`、0x2A22B `CMP EDX,0x8`／0x2A22E `JLE 0x2A235`（I:0002a22b:1）、0x2A230 `CMP EDX,0x19`／0x2A233 `JL 0x2A23E`（I:0002a230:1）。src/battle/battle.c 第 396 行，原文相同。
  - 兩處的意義與本單位的 7 對邊界相同：職業 9–0x18 就跳到 `ADD byte ptr [ESP+..],0x1E`（0x1F007、0x2A23E）；不在這一段時才落到 0x1EFFE／0x2A235 比較 `char_id` 與 0x1C（達克塞，consts_char_id）。兩個比較都是有號跳躍（JLE、JL），所以沿用 `(int)JOB_BASIC_LAST`、`(int)JOB_ADVANCED_END`：`pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END`。常數已由本單位宣告在 common.h，該單位不必另取名稱，也不必退回本單位。
- **src/ 中同值、本單位沒有讀 asm 的寫法**（推論是職業編號，由擁有該紀錄的單位讀 asm 後沿用 `enum job_id` 的名稱或退回本單位）：src/anim/anicine.c fd2_play_full_combat_cinematic 的 `p_spotlight->job_id != 0x13`、`p_terrain->job_id == 0x13`（`JOB_DRAGON_KNIGHT`，rest_anim_anicine）；傳給 `fd2_get_movement_cost_table_for_job` 的職業（params_table_table；consts_char_id.md 記下 0x18902 用 0x10、0x116C4 用 1，對應 `JOB_GLADIATOR`、`JOB_SWORDSMAN`）。
- **第 36 張（逐函式改寫）**：
  - src/spell/spelleff.c 多個函式標頭註解的「intermediate class (9..0x18)」改成 advanced job 與常數名；fd2_cast_status_inflict_spell 標頭的「boss/immune class (0x19 or 0x1A)」改成 機兵／？？？ 兩個職業。
  - src/ui_menu/status.c fd2_item_command_menu_dispatch 標頭註解的「job_id 0x18 (Magician)」是錯的：那裡比較的是 `char_id` 0x18 希爾法（consts_char_id.md，0x1BDCC-0x1BDD3），不是職業。
  - src/battle/battle.c fd2_check_char_is_flying 標頭的「job_id==0x13」改成常數名。
- **第 39 張（知識庫翻新）**：職業編號有 29 個（0x00–0x1C）。(1) tools/proper_noun_inventory/data/proper_nouns.tsv 補 `job 1B BLANK`（名稱頁 0xB1「　　」；女村民、男村民、卡納恩三世使用）與 `job 1C UNKNOWN_1C`（名稱頁 0xB2「？？？」；沼澤怪物（敵方資料表索引 0x35）與達克塞（角色基礎表第 0x1C 筆）使用），extract_names.py 的職業表 `("job", 0x96, 0x1B, 0x00)` 筆數改成 0x1D，重新產生 assets/proper_nouns.md（「職業（job_id）共 29 筆」）；(2) GLOSSARY.md「空槽」的定義要排除「名稱頁空白但有單位使用」的編號（職業 0x1B 叫 `BLANK`），「？？？」一條補上職業 0x1C 也顯示 ？？？、識別字 `UNKNOWN_1C`；(3) 知識庫中說職業只有 0x00–0x1A、或把每職業表最後兩列說成保留的地方（例如 assets/jobs.md、assets/enemies.md 的村民與沼澤怪物職業欄、角色資料中達克塞的職業、fd2-knowledge skill 的「job IDs (00h-1Ah)」）改成 0x00–0x1C。依據：0x10DDB-0x10DDE、0x10E81-0x10E84、0x113B4-0x113B7、0x61AF9 索引 0x35／0x41–0x43、0x62042、FDTXT.DAT entry 0 頁 0xB1／0xB2、0x61646 與 0x6188A 的第 0x1B、0x1C 列。
- **第 39 張（知識庫翻新）**：program_info/spell.md 行動選單節流的說明改成「職業編號大於 8 就加 30（沒有上限）」（0x19031-0x19036）。同一份文件「狀態施加」一段已有「job_id 0x19／0x1A 不會中狀態」的規則（0x22DB0-0x22DB8），內容不必改，只把「boss/免疫職」的稱呼改成職業名 機兵（`JOB_MECH`）／？？？（`JOB_UNKNOWN`）。

## 套用

前一版設計已套用（common.h 的 `enum job_id`／`enum job_id_range`、各處常數名都已在 src/）。這次只做下列修改：加兩個列舉成員、改一個列舉值與幾段註解；這些常數在 src/ 沒有使用處，FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。

### 1. src/include/common.h

`enum job_id` 的最後一行

```c
    JOB_UNKNOWN          = 0x1A  /* ？？？ */
};
```

改成

```c
    JOB_UNKNOWN          = 0x1A, /* ？？？ */
    JOB_BLANK            = 0x1B, /* name page is two full-width spaces; 女村民, 男村民, 卡納恩三世 */
    JOB_UNKNOWN_1C       = 0x1C  /* ？？？ (沼澤怪物, 達克塞) */
};
```

`enum job_id_range` 的

```c
    JOB_COUNT        = 27     /* number of job ids (0x00-0x1A) */
```

改成

```c
    JOB_COUNT        = 29     /* number of job ids (0x00-0x1C) = rows of the per-job tables */
```

### 2. src/include/dialog.h

`GAME_TEXT_JOB_NAME_BASE` 行尾註解 `/* job name page = job_id + base (0x96-0xB0) */` 改成 `/* job name page = job_id + base (0x96-0xB2) */`。

### 3. src/include/table.h

第 412 行 `data_fd2_battle_job_allowed_items_table[29]` 宣告的行尾註解 `/* 0x6188A  29 rows (27 logical jobs + 2 reserved) */` 改成 `/* 0x6188A  one row per job id (JOB_COUNT) */`。

### 4. src/table/btltab3.c

- data_fd2_battle_movement_cost_table 的區塊註解（第 426–430 行）

  ```c
   * &table[job_id*0x14]; job_id range is 0..0x1A (27 logical jobs, rows
   * 0..26). The physical symbol allocates 29 rows (580 bytes) ending
   * exactly at 0x6188A where data_fd2_battle_job_allowed_items_table
   * begins; rows 27..28 are reserved/extra slots past the accessor range.
  ```

  改成

  ```c
   * &table[job_id*0x14]; job_id range is 0..0x1C (JOB_COUNT = 29 rows, one
   * per job id). The table ends exactly at 0x6188A where
   * data_fd2_battle_job_allowed_items_table begins. Row 0x1C (JOB_UNKNOWN_1C,
   * used by 沼澤怪物 and 達克塞) is the only row that is 20 on tile classes
   * 0..3.
  ```

- data_fd2_battle_job_allowed_items_table 的區塊註解（第 496–499 行）

  ```c
   * job_id range is 0..0x1A (27 logical jobs, rows 0..26). The physical symbol
   * allocates 29 rows (203 bytes) ending exactly at 0x61955 where
   * data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 begins; rows 27..28
   * are reserved/extra slots past the accessor range.
  ```

  改成

  ```c
   * job_id range is 0..0x1C (JOB_COUNT = 29 rows, one per job id). The table
   * ends exactly at 0x61955 where
   * data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 begins.
  ```

- 兩張表最後兩列的行尾註解 `/* job 27 */`、`/* job 28 */`（第 474、475、529、530 行）不改。

### 5. src/table/table.c

- fd2_get_job_allowed_items_table_entry 標頭註解第 131 行 `(0..0x1A; 27 jobs). The caller scans the first 6 bytes for a matching` 改成 `(0..0x1C; JOB_COUNT jobs). The caller scans the first 6 bytes for a matching`。
- fd2_get_movement_cost_table_for_job 標頭註解第 146 行 `job index 0..0x1A (27 jobs), but callers may substitute a movement-class` 改成 `job index 0..0x1C (JOB_COUNT jobs), but callers may substitute a movement-class`。

### 6. tests/ 與驗證

`JOB_COUNT`、`JOB_BLANK`、`JOB_UNKNOWN_1C` 在 src/、tests/ 都沒有使用處，tests/ 不需修改。建置後以 `tools/data_design/apply.py gate` 判定，預期 `identical`。

Ghidra：`enum job_id` 的兩個新成員與 `job_id_range.JOB_COUNT` 的新值由 ghidra_apply.py 依 header 套用；沒有手動項目。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.job_id | 0x8 | 8 | JOB_BASIC_LAST | 00019031, 00019034, 0001c9a4, 0001c9a7, 000221d0, 000221d3, 0002279f, 000227a2, 000228e4, 000228e7, 00022a14, 00022a17, 00022b6c, 00022b6f, 00022c8b, 00022c8e | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| m:f:runtime_char.job_id | 0x19 | 8 | JOB_ADVANCED_END | 0001c9a9, 0001c9ac, 000221d5, 000221d8, 000227a4, 000227a7, 000228e9, 000228ec, 00022a19, 00022a1c, 00022b71, 00022b74, 00022c90, 00022c93 | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| m:f:runtime_char.job_id | 0x13 | 1 | JOB_DRAGON_KNIGHT | 0001f1ac, 0001f1b0, 0001f1b3 | job_id 等於 0x13 就回 1 |
| m:f:runtime_char.job_id | 0x1a | 1 | JOB_UNKNOWN | 00022db5, 00022db8 | job_id 等於 0x1A 就不擲亂數、顯示未命中 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022db0:1 | JOB_MECH | 0x22DB0 `CMP EAX,0x19` 後 0x22DB3 是 JZ（相等比較），不是範圍邊界：職業機兵不會中狀態法術 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00019031:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:0001c9a4:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:0001c9a9:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:0001f1b0:1 | JOB_DRAGON_KNIGHT | job_id 等於 0x13 就回 1 |
| I:000221d0:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000221d5:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:0002279f:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000227a4:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:000228e4:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:000228e9:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022a14:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022a19:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022b6c:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022b71:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022c8b:1 | JOB_BASIC_LAST | 八筆都是 job_id 與 8 的有號比較（JLE 跳過等級加 0x1E），src/ 寫 (int)JOB_BASIC_LAST；0x19031 只有這個下界 |
| I:00022c90:1 | JOB_ADVANCED_END | 七筆是 job_id 與 0x19 的有號比較（JGE 跳過等級加 0x1E），src/ 寫 (int)JOB_ADVANCED_END；第八筆 I:00022db0:1 是相等比較，另見個別決定 |
| I:00022db0:1 | JOB_MECH | 0x22DB0 `CMP EAX,0x19` 後 0x22DB3 是 JZ（相等比較），不是範圍邊界：職業機兵不會中狀態法術 |
| I:00022db5:1 | JOB_UNKNOWN | job_id 等於 0x1A 就不擲亂數、顯示未命中 |
