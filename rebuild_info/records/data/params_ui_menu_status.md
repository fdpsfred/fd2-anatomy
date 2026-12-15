# params_ui_menu_status
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 7 筆必要候選是傳給 src/ui_menu/status.c 四個背包函式的參數常數，分成兩類：

**1. 道具編號（6 筆）：不屬於本單位，退回提議新增的 `consts_item_id`。** 下面每一筆都是推入後成為背包函式的「道具編號」參數，逐筆讀過 asm：

- 0x3182E `PUSH 0x5a`、0x31830 `PUSH dword ptr [ESP+0x4]`、0x31834 `CALL 0x31860`（`fd2_find_inventory_slot_with_item`）：0x5A 在 [ESP+8]，是第 2 個參數（要找的道具）；前面 0x31829 `CMP EBX,0x9` 只在形態 9（悠妮）時才查。
- 0x31516 `PUSH 0x5a` 後 0x31518 `JMP 0x3152D`，在 0x3152E 呼叫同一個 `fd2_find_inventory_slot_with_item`：同樣是第 2 個參數，之前 0x3150F `CMP dword ptr [ESP+0x40],0x34` 判斷目標形態是悠妮的召喚師。
- 0x356F4 `PUSH 0xd0`、0x356F9 `PUSH dword ptr [ESP+0x10]`、0x356FD `CALL 0x31860`：第 2 個參數，第 26 章渥德加入事件要求的道具。
- 0x34DFC `PUSH 0x59`、0x34DFE `PUSH dword ptr [ESP+0x8]`、0x34E02 `CALL 0x1BB8C`（`fd2_add_item_to_inventory`）：第 2 個參數（放進背包的道具）。
- 0x22F9A `PUSH 0xc6`、0x22F9F `CALL 0x1C220`（`fd2_give_item_to_first_player_char`）、0x22FA4 `ADD ESP,0x4`：唯一參數（給予的道具）。
- 0x24222 `PUSH 0x64`、0x24224 `CALL 0x1C220`、0x24229 `ADD ESP,0x4`：唯一參數。

依 assets/proper_nouns.md，這些值是道具 0x59 勇者徽章（`HERO_BADGE`）、0x5A 精靈契印（`SPIRIT_PACT_SEAL`）、0x64 天空之鑰（`SKY_KEY`）、0xC6 力量藥水（`POWER_POTION`）、0xD0 控制中樞（`CONTROL_CORE`）。依 src_conventions.md「命名」，有 ID 的專有名詞寫成類別前綴 `ITEM_` 加對照表識別字（例如 `ITEM_SPIRIT_PACT_SEAL`），應該集中在一個道具編號的列舉中，與 `consts_char_id`、`consts_job_id`、`consts_spell_id` 的分工相同。單位清單（workspace/data_design/plan/units.tsv、.scratch/src-ghidra-refine-run/data_units.tsv）沒有道具編號的單位，src/include/ 也沒有道具編號的列舉（table.h 只有 `ITEM_TYPE_*`、`ITEM_SPECIAL_*` 與 `ITEM_COUNT`），所以這 6 筆都退回 `new:consts_item_id`，不在本單位為背包函式另定一套名稱。這與 base_work_area_geometry 把法術編號退回 `new:consts_spell_id` 的做法一致。consts_promotion.md 也已判定 0x3182E、0x31516 的 0x5A 是道具精靈契印，沒有認領。

**2. `fd2_remove_inventory_slot_at`（0x1B8E7）的 7：`INVENTORY_SLOT_COUNT - 1`。** 0x1B8F2-0x1B906 算出角色紀錄位址 EBX = 陣列基底 [0x53A45] + 角色索引 × 0x50；0x1B908 `MOV EAX,0x7`、0x1B90D `SUB EAX,dword ptr [ESP+0xc]`（格號）、0x1B911 `ADD EAX,EAX` 得到 (7 − 格號) × 2，0x1B913 最先推入，是 0x1B924 `CALL 0x373C4`（memmove）的第 3 個參數 n；目的是 0x1B920 的「格位址 + 0xA」（第 slot 格），來源是 0x1B91C 的「+ 0xC」（第 slot+1 格）。背包有 `INVENTORY_SLOT_COUNT`（8）格，每格 2 byte、從 +0x0A 開始，0x1B92C `MOV byte ptr [EBX+0x18],0x80` 寫的正是 +0x0A + 7 × 2 的最後一格。所以 7 是最後一格的索引，(7 − 格號) 是第 slot 格之後的格數。src/ 寫成 `(INVENTORY_SLOT_COUNT - 1 - slot) * sizeof(inventory_slot)`。乘數 2 是 `sizeof(inventory_slot)`，0x1B911 以 `ADD EAX,EAX` 產生，不是立即數，不在候選中。

本單位不新增任何型別或常數，只沿用 common.h 已有的 `INVENTORY_SLOT_COUNT`。

## 型別、長度、邊界與依據

- `INVENTORY_SLOT_COUNT` 是 common.h 的 enum 常數（值 8），`INVENTORY_SLOT_COUNT - 1 - slot` 與 `7 - slot` 是同一個常數運算式，Watcom 會折成相同的 `MOV EAX,0x7`／`SUB`，預期 FD2.EXE 不變。
- `slot` 是 `uint32`（0x1B90D 以 dword 讀 [ESP+0xc]），運算式的型別與號性不變。格號 0～7 時 n 為 14～0；格號超過 7 的行為與原版相同（本設計不改值）。
- 道具編號的 6 筆退回後由 consts_item_id 決定名稱與寬度；本單位不改它們在 src/ 的字面寫法。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。在已 commit 與同批的設計紀錄的「## 交出的事項」中以 params_ui_menu_status、本單位候選的 key 與位址搜尋，沒有交給本單位的項目；consts_promotion.md 提到 0x3182E、0x31516 的 0x5A 是道具精靈契印、該單位沒有認領，與本單位的判定（「## 設計」第 1 項，0x3182E-0x31834、0x31516-0x3152E）一致，一併退回 `new:consts_item_id`。

## 重大翻案

無

## 交出的事項

- 給編排者：提議新增單位 `consts_item_id`（道具編號的列舉，成員名 `ITEM_` 加 assets/proper_nouns.md 的識別字）。本單位退回 6 筆：I:0003182e:0、I:00031516:0（0x5A `ITEM_SPIRIT_PACT_SEAL`，0x3182E、0x31516）、I:000356f4:0（0xD0 `ITEM_CONTROL_CORE`，0x356F4）、I:00034dfc:0（0x59 `ITEM_HERO_BADGE`，0x34DFC）、I:00022f9a:0（0xC6 `ITEM_POWER_POTION`，0x22F9A）、I:00024222:0（0x64 `ITEM_SKY_KEY`，0x24222）。括號內的名稱是依命名規則推出的建議，由該單位定案。

## 套用

不依賴其他未 commit 的單位。src/ 的修改只把字面值換成值相同的常數運算式，預期 FD2.EXE 逐 byte 不變（`apply.py gate` 應為 identical）；若 FD2.EXE 改變，還原這一項並回報 blocked。行號以本紀錄寫成時的 HEAD 為準，已移動時以引號中的原文定位。

1. `src/ui_menu/status.c`（`fd2_remove_inventory_slot_at`）：第 543 行 `            (7 - slot) * 2);` 改成 `            (INVENTORY_SLOT_COUNT - 1 - slot) * 2);`（0x1B908）。第 544 行 `rc[char_idx].inventory[7].flags = SLOT_EMPTY;` 由 runtime_char 的決定處理，本單位不動。status.c 已經透過 common.h 看得到 `INVENTORY_SLOT_COUNT`（第 544 行用的 `SLOT_EMPTY` 與它同在 common.h），不必加 include。
2. src/include/ 不改；函式標頭註解不改。
3. tests/：tests/ 沒有引用這個運算式，不必改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_find_inventory_slot_with_item#1 | 0x5a | 2 | - | 0003182e, 00031834, 00031516, 0003152e | → new:consts_item_id：道具編號 0x5A 精靈契印（SPIRIT_PACT_SEAL），要找的道具；單位清單沒有道具編號列舉的單位 |
| param:fd2_add_item_to_inventory#1 | 0x59 | 1 | - | 00034dfc, 00034e02 | → new:consts_item_id：道具編號 0x59 勇者徽章（HERO_BADGE），放進背包的道具；單位清單沒有道具編號列舉的單位 |
| param:fd2_find_inventory_slot_with_item#1 | 0xd0 | 1 | - | 000356f4, 000356fd | → new:consts_item_id：道具編號 0xD0 控制中樞（CONTROL_CORE），要找的道具；單位清單沒有道具編號列舉的單位 |
| param:fd2_give_item_to_first_player_char#0 | 0x64 | 1 | - | 00024222, 00024224 | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），給予的道具；單位清單沒有道具編號列舉的單位 |
| param:fd2_give_item_to_first_player_char#0 | 0xc6 | 1 | - | 00022f9a, 00022f9f | → new:consts_item_id：道具編號 0xC6 力量藥水（POWER_POTION），給予的道具；單位清單沒有道具編號列舉的單位 |
| param:fd2_remove_inventory_slot_at#1 | 0x7 | 1 | INVENTORY_SLOT_COUNT - 1 | 0001b908, 0001b90d, 0001b911, 0001b924, 0001b92c | 背包最後一格的索引；(7 − 格號) × 2 是 memmove 搬移的 byte 數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001b908:1 | INVENTORY_SLOT_COUNT - 1 | 背包最後一格的索引；(7 − 格號) × 2 是 memmove 搬移的 byte 數 |
| I:00022f9a:0 | - | → new:consts_item_id：道具編號 0xC6 力量藥水（POWER_POTION），給予的道具；單位清單沒有道具編號列舉的單位 |
| I:00024222:0 | - | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），給予的道具；單位清單沒有道具編號列舉的單位 |
| I:00031516:0 | - | → new:consts_item_id：道具編號 0x5A 精靈契印（SPIRIT_PACT_SEAL），要找的道具；單位清單沒有道具編號列舉的單位 |
| I:0003182e:0 | - | → new:consts_item_id：道具編號 0x5A 精靈契印（SPIRIT_PACT_SEAL），要找的道具；單位清單沒有道具編號列舉的單位 |
| I:00034dfc:0 | - | → new:consts_item_id：道具編號 0x59 勇者徽章（HERO_BADGE），放進背包的道具；單位清單沒有道具編號列舉的單位 |
| I:000356f4:0 | - | → new:consts_item_id：道具編號 0xD0 控制中樞（CONTROL_CORE），要找的道具；單位清單沒有道具編號列舉的單位 |
