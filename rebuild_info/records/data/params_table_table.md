# params_table_table
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `fd2_get_movement_cost_table_for_job`（0x4E555，src/table/table.c）第 1 個參數的常數，共 12 筆必要候選，分布在 7 個函式。callee 的本體只有 0x4E558 `MOV EAX,[EBP+0x8]`、0x4E55B `MOV EDX,0x14`、0x4E560 `MUL EDX`、0x4E562 `LEA EDX,[0x61646]`、0x4E568 `ADD EAX,EDX`：以參數當 `data_fd2_battle_movement_cost_table`（580 byte = 29 列 × 0x14 byte，`JOB_COUNT` 列）的列號，回傳該列位址。所以參數就是職業編號（`enum job_id`），每個呼叫點傳的常數都是「借用哪一個職業的移動消耗列」，而不是另一套「移動類別」編號。

本單位不新增定義，全部沿用 HEAD 的 src/include/common.h 中已審核通過的 `enum job_id`（consts_job_id）：

| 值 | 常數 | 呼叫點（指令位址，函式）與用法 |
| --- | --- | --- |
| 0x00 | `JOB_DRAGON` | 0x15699 fd2_ai_score_item_use（回傳值沒用到，0x156A7 起 EAX 被覆寫）、0x159A5 fd2_ai_score_offensive_spell（0x159AF 存到 [ESP+0x3C]）、0x14852 fd2_compute_aoe_targets（0x1485C 推入當 0x4E040 fd2_init_movement_range_floodfill 的第 1 個參數）：都以龍這一列當範圍洪水填充的消耗表。龍這一列 20 個地形類別的消耗全是 1（read_memory 0x61646），所以範圍擴散不受地形阻擋 |
| 0x13 | `JOB_DRAGON_KNIGHT` | 0x142E1 fd2_ai_score_physical_attack、0x14BC7 fd2_ai_walk_to_target_tile、0x14167 fd2_ai_seek_optimal_position、0x188F2 fd2_player_action_menu_loop、0x116D6 fd2_wait_for_action_target_input：`fd2_check_char_status_immunity`（0x1F183）回傳非 0 時以龍騎士這一列取代自己的職業（0x142DD `TEST EAX,EAX`／0x142DF `JZ` 後 0x142E1 `MOV EAX,0x13`；0x14163-0x14167、0x14BC3-0x14BC7、0x188EE-0x188F2、0x116D2-0x116D6 同型）。龍騎士這一列（0x61646 + 0x13 × 0x14）除地形類別 5 的消耗是 0x14 外全是 1 |
| 0x01 | `JOB_SWORDSMAN` | 0x14175 fd2_ai_seek_optimal_position、0x14BD5 fd2_ai_walk_to_target_tile（runtime_char +0x08 `char_id` 為 0x1C 時，0x1416C／0x14BCC 讀 +0x08、0x14170／0x14BD0 `CMP EAX,0x1c`），0x116C4 fd2_wait_for_action_target_input（+0x07 `form_id` 為 0x1C 時，0x116BA-0x116C2）：達克塞改用劍士這一列 |
| 0x10 | `JOB_GLADIATOR` | 0x18902 fd2_player_action_menu_loop（0x188F9 讀 +0x07 `form_id`、0x188FD `CMP EAX,0x1c`、0x18900 `JNZ`）：達克塞改用鬥士這一列 |

每組成員的第 1 階段說明（records.tsv 的 target、note）都一致寫成「職業編號 X（某職業）：改用它的移動消耗列」或「以第 1 個參數傳給 fd2_get_movement_cost_table_for_job」，沒有與多數不同的成員；12 筆每筆都讀過呼叫點的 asm（get_assembly_context），值都經由 `PUSH`（0x14852、0x15699、0x159A5 是 `PUSH 0x0`；其餘是先寫進暫存器、再 0x142EC `PUSH EAX`、0x1417A `PUSH ESI`、0x14BDA `PUSH ESI`、0x18907 `PUSH EBX`、0x116DB `PUSH EAX`）成為唯一的參數，緊接 `CALL 0x4e555`。

列 1 與列 0x10 的內容和一般地面職業相同（表內位移 0x14 起與 0x140 起，都是 `01 14 01 02 02 14 01…`）；達克塞自己的職業列（0x1C，地形類別 0～3、5 消耗 0x14）不被使用。這是表的內容，名稱仍以職業取，因為 asm 是以職業編號查表。

## 型別、長度、邊界與依據

- 不新增型別或常數，不改任何儲存型別。`fd2_get_movement_cost_table_for_job` 的參數維持 `int job_id`，不加 enum 註解：callee 以 32 位元載入（0x4E558），HEAD 中同表的其他存取函式（`fd2_get_job_allowed_items_table_entry` 等）也沒有加註，consts_job_id 已決定 `enum job_id` 在 Ghidra 的大小，4 byte 的參數不套用它。
- 號性與摺疊：四個常數都是 0x00～0x13 的非負值。呼叫端的暫存變數型別不變（btl_aisc.c `movement_class`、btl_aitg.c `mvclass`／`movement_class` 是 `uint32`，input.c `job` 是 `uint8`，對應 0x116C4／0x116D6 的 `MOV BL,imm8`；menu.c `movement_class`），enum 常數換掉字面後值不變，Watcom 9.5a 產生同一個立即數，FD2.EXE 應逐 byte 不變。
- 依據：callee 0x4E555-0x4E56B；呼叫點 0x14852-0x1485D、0x15699-0x156A7、0x159A5-0x159AF、0x142DD-0x142ED、0x14153-0x1417B、0x14BB6-0x14BDB、0x188E1-0x18908、0x116BA-0x116DC；表內容 read_memory 0x61646（580 byte）。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. rebuild_info/records/data/object3_00060000.md「交出的事項」給 params_table_table 那一則（I:000159a5:0，0x159A5）：成立。0x159A5 `PUSH 0x0`、0x159A7 `CALL 0x4e555`、0x159AF `MOV [ESP+0x3C],EAX`，是職業編號 0，本單位寫成 `JOB_DRAGON`（「決定」值 0x0 那一組）。
2. rebuild_info/records/data/consts_job_id.md「交出的事項」中「傳給 `fd2_get_movement_cost_table_for_job` 的職業（params_table_table；0x18902 用 0x10、0x116C4 用 1）」：成立。0x18902 `MOV EBX,0x10`／0x18907 `PUSH EBX`／0x18908 `CALL 0x4e555` 是 `JOB_GLADIATOR`；0x116C4 `MOV BL,0x1`、0x116D8 `MOVZX EAX,BL`、0x116DB `PUSH EAX`、0x116DC `CALL 0x4e555` 是 `JOB_SWORDSMAN`；同一參數的 0x0、0x13 也一併改用 `enum job_id`。
3. rebuild_info/records/data/consts_promotion.md「交出的事項」給 params_table_table 那一則（I:0004e493:1，fd2_get_class_promotion_data_entry 0x4E493 `SUB EAX,0x20`）：該 key 已由 consts_promotion 認領成 `PROMOTED_FORM_BASE`，而且不在本單位目前的候選中（records.tsv 沒有它），本單位不寫它的列，不重複認領。
4. rebuild_info/records/data/consts_char_id.md「交出的事項」提到 src/battle/btl_aitg.c 兩處 `pChar[8] == 0x1C`（0x14170、0x14BD0 的 `CMP EAX,0x1c`）：那兩個 0x1C 是角色編號，不是本單位的參數常數，也不在本單位候選中；本單位的套用只換同一行中指定給職業變數的值，不碰 `0x1C`。

## 重大翻案

- src/table/table.c `fd2_get_movement_cost_table_for_job` 的標頭說呼叫端可以改傳「movement-class value: 0x13 (flying) or 0x10 (special unit)」，其實沒有另一套移動類別編號：callee 只把參數乘 0x14 當職業列號（0x4E55B-0x4E568），0x13、0x10、1、0 都是職業編號，呼叫端是借用龍騎士、鬥士、劍士、龍那一列的移動消耗（0x142E1、0x18902、0x116C4、0x14852）。

## 交出的事項

無。

## 套用

src/ 修改只把字面值換成 `enum job_id` 的常數名並改一段註解，不新增定義，FD2.EXE 應逐 byte 不變。`enum job_id` 已在 HEAD 的 src/include/common.h，下列各檔都經由 `fd2.h` 取得（btl_aisc.c、btl_aitg.c、input.c、menu.c 所在子系統已在使用 common.h 的常數）。行號是 HEAD 的行號，以引號中的原文定位；每項只替換引號中指定的那一段，同一行的其他文字（例如 `pChar[8] == 0x1C`）不動，讓其他單位對同一行的替換互不重疊。

1. `src/battle/btl_aisc.c`：
   - fd2_ai_score_offensive_spell 第 261 行 `fd2_get_movement_cost_table_for_job(0);` → `fd2_get_movement_cost_table_for_job(JOB_DRAGON);`
   - fd2_ai_score_item_use 第 361 行 `fd2_get_movement_cost_table_for_job(0);` → `fd2_get_movement_cost_table_for_job(JOB_DRAGON);`
   - fd2_ai_score_physical_attack 第 510 行 `movement_class = 0x13;` → `movement_class = JOB_DRAGON_KNIGHT;`
2. `src/battle/btl_aitg.c`：
   - fd2_ai_walk_to_target_tile 第 434 行 `mvclass = 0x13;` → `mvclass = JOB_DRAGON_KNIGHT;`
   - fd2_ai_walk_to_target_tile 第 435 行中的 `mvclass = 1;` → `mvclass = JOB_SWORDSMAN;`（只換這一段）
   - fd2_compute_aoe_targets 第 587 行 `fd2_get_movement_cost_table_for_job(0);` → `fd2_get_movement_cost_table_for_job(JOB_DRAGON);`
   - fd2_ai_seek_optimal_position 第 696 行 `movement_class = 0x13;` → `movement_class = JOB_DRAGON_KNIGHT;`
   - fd2_ai_seek_optimal_position 第 698 行 `movement_class = 1;` → `movement_class = JOB_SWORDSMAN;`
3. `src/input/input.c` fd2_wait_for_action_target_input：
   - 第 617 行 `job = 1;` → `job = JOB_SWORDSMAN;`
   - 第 621 行 `job = 0x13;` → `job = JOB_DRAGON_KNIGHT;`
4. `src/ui_menu/menu.c` fd2_player_action_menu_loop：
   - 第 364 行 `movement_class = 0x13;` → `movement_class = JOB_DRAGON_KNIGHT;`
   - 第 367 行 `movement_class = 0x10;` → `movement_class = JOB_GLADIATOR;`
5. `src/table/table.c` fd2_get_movement_cost_table_for_job 標頭註解，第 145～147 行
   ```
    * for job_id (one cost byte per tile attribute class). job_id is normally a
    * job index 0..0x1C (JOB_COUNT jobs), but callers may substitute a movement-class
    * value: 0x13 (flying) or 0x10 (special unit). The returned pointer is then
   ```
   換成
   ```
    * for job_id (one cost byte per tile attribute class). job_id is a job index
    * 0..0x1C (JOB_COUNT jobs); callers that borrow another job's row still pass
    * a job id (JOB_DRAGON_KNIGHT, JOB_GLADIATOR, JOB_SWORDSMAN or JOB_DRAGON).
    * The returned pointer is then
   ```
   第 148 行（`handed to the flood-fill ...`）與其他行不動。
6. 不改的地方：src/include/table.h 的函式宣告（參數維持 `int job_id`）；第 153 行的 `0x14`（列長，不是本單位的必要候選）；各檔中與 `0x1C` 比較的角色編號。
7. tests/ 沒有以這些字面值呼叫這些函式，不需要改。FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_get_movement_cost_table_for_job#0 | 0x13 | 5 | JOB_DRAGON_KNIGHT | 000142dd-000142ed, 00014163-0001417b, 00014bc3-00014bdb, 000188ee-00018908, 000116d2-000116dc, 0004e558-0004e568 | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| param:fd2_get_movement_cost_table_for_job#0 | 0x0 | 3 | JOB_DRAGON | 00014852-0001485d, 00015699-000156a7, 000159a5-000159af, 0004e558-0004e568 | 職業編號 0 龍：取龍的移動消耗列（全為 1）當範圍洪水填充的消耗表 |
| param:fd2_get_movement_cost_table_for_job#0 | 0x1 | 3 | JOB_SWORDSMAN | 00014170-0001417b, 00014bd0-00014bdb, 000116bf-000116dc, 0004e558-0004e568 | 職業編號 1 劍士：達克塞借用劍士的移動消耗列 |
| param:fd2_get_movement_cost_table_for_job#0 | 0x10 | 1 | JOB_GLADIATOR | 000188f9-00018908, 0004e558-0004e568 | 職業編號 0x10 鬥士：達克塞借用鬥士的移動消耗列 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000116c4:1 | JOB_SWORDSMAN | 職業編號 1 劍士：達克塞借用劍士的移動消耗列 |
| I:000116d6:1 | JOB_DRAGON_KNIGHT | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| I:00014167:1 | JOB_DRAGON_KNIGHT | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| I:00014175:1 | JOB_SWORDSMAN | 職業編號 1 劍士：達克塞借用劍士的移動消耗列 |
| I:000142e1:1 | JOB_DRAGON_KNIGHT | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| I:00014852:0 | JOB_DRAGON | 職業編號 0 龍：取龍的移動消耗列（全為 1）當範圍洪水填充的消耗表 |
| I:00014bc7:1 | JOB_DRAGON_KNIGHT | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| I:00014bd5:1 | JOB_SWORDSMAN | 職業編號 1 劍士：達克塞借用劍士的移動消耗列 |
| I:00015699:0 | JOB_DRAGON | 職業編號 0 龍：取龍的移動消耗列（全為 1）當範圍洪水填充的消耗表 |
| I:000159a5:0 | JOB_DRAGON | 職業編號 0 龍：取龍的移動消耗列（全為 1）當範圍洪水填充的消耗表 |
| I:000188f2:1 | JOB_DRAGON_KNIGHT | 職業編號 0x13 龍騎士：免疫判定成立時借用龍騎士的移動消耗列 |
| I:00018902:1 | JOB_GLADIATOR | 職業編號 0x10 鬥士：達克塞借用鬥士的移動消耗列 |
