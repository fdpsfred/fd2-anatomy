# params_battle_btl_aisc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 9 筆候選分屬兩個參數位置：

**fd2_ai_score_item_use（0x1567E）的第 2 個參數是行動方的隊伍值（`enum team`）。** 0x15849 `CMP dword ptr [ESP+0x60],0x0` 讀第 2 個參數：為 0 時（0x15854-0x15860）把道具的對象陣營 `target_side`（classify/fd2_ai_score_item_use.tsv 的 M:0001578b:R）反轉（0 → 1、非 0 → 0），非 0 時（0x1578B）原樣取 `target_side`，再當 0x157BF 推給 `fd2_compute_aoe_targets` 的隊伍篩選參數。唯一推立即數的呼叫者 `fd2_enemy_turn_phase_team0` 在 0x1D902-0x1D916 只對 +0x06 `team` 為 0（`TEAM_ENEMY`）的角色走這一段，0x1D918 `PUSH EDX`（EDX 就是剛讀出、已確認為 0 的 `team` byte）推給 `fd2_ai_score_offensive_spell`，緊接著 0x1D922 `PUSH 0x0` 推給 `fd2_ai_score_item_use`，兩者是同一個隊伍值；另一個呼叫者 `fd2_attack_action_dispatch` 原樣轉傳它自己的 `team` 參數（`fd2_enemy_turn_action_dispatcher` 由我方回合以外的兩個階段分別傳 0 與 1）。所以 0x1D922 的 0 寫成 `TEAM_ENEMY`（src/include/common.h 已有的 `enum team`），並把這個參數從 `mode`／`ctx_flag` 改名為 `team`。參數維持 4 byte 的 `uint32`、不加 `/* enum team */` 註明，與 battle.h 中其他 4 byte 隊伍參數（`fd2_attack_action_dispatch`、`fd2_enemy_turn_action_dispatcher` 等的 `uint32 team`）寫法一致；Ghidra 的型別維持 `uint`，只改參數名稱。

**fd2_score_spell_candidate（0x15B77）第 1 個參數是法術編號。** 8 筆候選都是與 `[ESP+0x24]`（第 1 個參數）比較的法術編號：0x15BA0 的 0xD、0x15BE1 的 0xA、0x15C21 的 0x11、0x15CB0 的 0x14（0x15CC6 的 JNZ 沿用同一次比較）、0x15CF9 的 0x15、0x15D30 的 0x16、0x15D71 的 0x1A、0x15D7E 的 0x1B。這些值依 assets/proper_nouns.md 是碎岩術、治療術、魔刃術、解毒術、袪麻術、封咒術、毒擊術、麻庳術的編號，屬於法術編號的列舉。單位清單已有收集法術編號的 `consts_spell_id`，其他單位（base_work_area_geometry、consts_special_attack_multiplier、object2_000514ca、consts_figani_resource）也把法術編號退給它；為了全專案只有一套法術編號常數，本單位把這 8 筆全部退回 `consts_spell_id`，不在這裡另定 enum。

## 型別、長度、邊界與依據

- `fd2_ai_score_item_use` 第 2 個參數：呼叫端 0x1D922 `PUSH 0x0`（dword），callee 0x15849 以 dword 與 0 比較（只看等不等於 0，號性無從區分），維持 `uint32`。值域是 `enum team`，本函式只分「是不是 `TEAM_ENEMY`」兩種情形。
- 不加 `/* enum team */` 的理由：`enum team` 在 Ghidra（/fd2/common/team）是 1 byte，大小由 `runtime_char.team`（+0x06，`uint8`，0x1D902 一帶以 byte 讀取）與 `char_spawn_record.team` 的 `uint8 /* enum team */` 決定；這個參數是 dword（0x1D922 `PUSH 0x0`、0x15849 `CMP dword ptr [ESP+0x60],0x0`，Ghidra 現有 storage `Stack[0x8]:4`、型別 `uint`）。若在參數上註明 `/* enum team */`，ghidra_apply.py 會要把 1 byte 的 enum 套到 4 byte 的參數上而失敗，另建 4 byte 的隊伍型別則會讓同一個 enum 有兩套。所以參數在 src/ 寫成 `uint32 team`（與 battle.h 其他 4 byte 隊伍參數相同，都不註明 enum），值的意義由函式內 `team == TEAM_ENEMY` 與呼叫端的 `TEAM_ENEMY` 表達；Ghidra 的參數型別保持 `uint` 不動。
- `fd2_score_spell_candidate` 第 1 個參數：0x15BA0 等全是有號條件跳躍（JGE／JL），src/ 以 `(int)spell_id` 比較，型別由 `consts_spell_id` 定案時一併決定；本單位不改。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中指名本單位的只有 rebuild_info/records/data/runtime_char.md「## 交出的事項」的「法術編號基準 0x11」：I:00015cbd:1（0x15CBD `ADD EAX,0x11`）的寫法 `offsetof(runtime_char, status_turns) - 0x11` 中的 0x11 是第一個增益法術的編號，要在法術編號常數定案後改用同一個常數。核對 asm：0x15C21 `CMP [ESP+0x24],0x11` 的 JGE 與 0x15CB0 `CMP [ESP+0x24],0x14` 的 JL 夾出 0x11～0x13，0x15CB9-0x15CBD 把法術編號加 0x11 當 `fd2_tally_chars_with_zero_at_field` 的欄位位移，所以 `offsetof(runtime_char, status_turns) - 0x11` 中的 0x11 與 0x15C21 的 0x11 是同一個法術編號（魔刃術）。結論：本單位把 0x15C21、0x15CB0 的法術編號退給 `consts_spell_id`，0x15CBD 的 0x11 也轉交 `consts_spell_id` 與它們一起改寫（見「## 交出的事項」）。

## 重大翻案

- `fd2_ai_score_item_use` 的第 2 個參數在 src/ 叫 `mode`（battle.h）或 `ctx_flag`（btl_aisc.c），實際上是行動方的隊伍值：敵方（0）時把道具的對象陣營反轉，友軍（1）時原樣使用（0x15849-0x15860、0x1D902-0x1D925）。

## 交出的事項

- 給 `consts_spell_id`：fd2_score_spell_candidate 的 8 個法術編號比較值（I:00015ba0:1 的 0xD、I:00015be1:1 的 0xA、I:00015c21:1 的 0x11、I:00015cb0:1 的 0x14、I:00015cf9:1 的 0x15、I:00015d30:1 的 0x16、I:00015d71:1 的 0x1A、I:00015d7e:1 的 0x1B；0x15BA0-0x15D83），本單位退回。另有 I:00015cbd:1（0x15CBD `ADD EAX,0x11`）的字面 0x11 是同一個法術編號 0x11（runtime_char.md 交出的事項已點名），請一起改用法術編號常數；src/battle/btl_aisc.c 檔頭註解的區間說明（`<0xD`、`0xD-0x10` 等）也可一併改寫。
- 給編排者：不在候選中、由本紀錄認領的 key 有 1 筆，請加進本單位的 key 清單：I:00015849:1（fd2_ai_score_item_use，0x15849 `CMP dword ptr [ESP+0x60],0x0`，第 2 個參數與 0 比較）：`TEAM_ENEMY`。

## 套用

1. src/include/battle.h `fd2_ai_score_item_use` 的原型：第 2 個參數名 `mode` 改成 `team`，原型是
   `int fd2_ai_score_item_use(uint32 caster_idx, uint32 team);`（不加 `/* enum team */`，理由見「## 型別、長度、邊界與依據」；回傳 0，0x15876 `XOR EAX,EAX`，沒有道具時經 0x156F0 `TEST EAX,EAX`／0x156F2 `JZ 0x00015878` 以 EAX = 0 返回）
2. src/battle/btl_aisc.c `fd2_ai_score_item_use` 的定義：第 2 個參數名 `ctx_flag` 改成 `team`，定義是
   `int fd2_ai_score_item_use(uint32 caster_idx, uint32 team)`（同樣不加 `/* enum team */`），
   並把函式內唯一使用處 `if (ctx_flag == 0) {` 改成 `if (team == TEAM_ENEMY) {`（0x15849 的比較；這是 I:00015849 的比較值，與 0x1D922 同一個隊伍值，寫成同一個常數）。函式內沒有其他 `ctx_flag`。
3. src/battle/btl_ai.c `fd2_enemy_turn_phase_team0`：把 `fd2_ai_score_item_use(i, 0);` 改成 `fd2_ai_score_item_use(i, TEAM_ENEMY);`（0x1D922；檔中只有這一處 `fd2_ai_score_item_use(i, 0)`）。
4. 法術編號 8 筆不改（退給 consts_spell_id）。
5. 改名只動參數名稱與把字面 0 換成值為 0 的 enum 常數，FD2.EXE 不變。

### 手動

- Ghidra `fd2_ai_score_item_use`（0x1567E）：第 2 個參數（Stack[0x8]:4）由 `ctx_flag` 改名為 `team`；型別保持現有的 `uint`（4 byte），不要套 /fd2/common/team（1 byte），storage 與呼叫慣例不變。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_ai_score_item_use#1 | 0x0 | 1 | TEAM_ENEMY | 0001d902-0001d925, 00015849-00015860 | 行動方的隊伍值：敵方 |
| param:fd2_score_spell_candidate#0 | 0xa | 1 | - | 00015be1 | → consts_spell_id：法術編號 0x0A 碎岩術（STONE_BREAK），需先查目標免疫的攻擊法術區間下界；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0xd | 1 | - | 00015ba0 | → consts_spell_id：法術編號 0x0D 治療術（HEAL），攻擊法術區間的上界；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x11 | 1 | - | 00015c21 | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE），回復法術區間的上界；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x14 | 1 | - | 00015cb0, 00015cc6 | → consts_spell_id：法術編號 0x14 解毒術（CURE_POISON），增益法術區間的上界兼解毒術的比較值；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x15 | 1 | - | 00015cf9 | → consts_spell_id：法術編號 0x15 袪麻術（CURE_PARALYSIS）；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x16 | 1 | - | 00015d30 | → consts_spell_id：法術編號 0x16 封咒術（SILENCE）；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x1a | 1 | - | 00015d71 | → consts_spell_id：法術編號 0x1A 毒擊術（POISON_STRIKE）；法術編號列舉的值 |
| param:fd2_score_spell_candidate#0 | 0x1b | 1 | - | 00015d7e | → consts_spell_id：法術編號 0x1B 麻庳術（PARALYZE）；法術編號列舉的值 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00015849:1 | TEAM_ENEMY | 0x15849 `CMP [ESP+0x60],0x0` 比較的是第 2 個參數（隊伍值），0 與 0x1D922 推入的是同一個 `TEAM_ENEMY`；src/ 改寫成 `team == TEAM_ENEMY`（不在候選中，本紀錄認領） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00015849:1 | TEAM_ENEMY | 0x15849 `CMP [ESP+0x60],0x0` 比較的是第 2 個參數（隊伍值），0 與 0x1D922 推入的是同一個 `TEAM_ENEMY`；src/ 改寫成 `team == TEAM_ENEMY`（不在候選中，本紀錄認領） |
| I:00015ba0:1 | - | → consts_spell_id：法術編號 0x0D 治療術（HEAL），攻擊法術區間的上界；法術編號列舉的值 |
| I:00015be1:1 | - | → consts_spell_id：法術編號 0x0A 碎岩術（STONE_BREAK），需先查目標免疫的攻擊法術區間下界；法術編號列舉的值 |
| I:00015c21:1 | - | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE），回復法術區間的上界；法術編號列舉的值 |
| I:00015cb0:1 | - | → consts_spell_id：法術編號 0x14 解毒術（CURE_POISON），增益法術區間的上界兼解毒術的比較值；法術編號列舉的值 |
| I:00015cf9:1 | - | → consts_spell_id：法術編號 0x15 袪麻術（CURE_PARALYSIS）；法術編號列舉的值 |
| I:00015d30:1 | - | → consts_spell_id：法術編號 0x16 封咒術（SILENCE）；法術編號列舉的值 |
| I:00015d71:1 | - | → consts_spell_id：法術編號 0x1A 毒擊術（POISON_STRIKE）；法術編號列舉的值 |
| I:00015d7e:1 | - | → consts_spell_id：法術編號 0x1B 麻庳術（PARALYZE）；法術編號列舉的值 |
| I:0001d922:0 | TEAM_ENEMY | 行動方的隊伍值：敵方 |
