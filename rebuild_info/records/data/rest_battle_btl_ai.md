# rest_battle_btl_ai
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/battle/btl_ai.c` 中沒有其他單位列為候選的 8 筆立即數，分屬兩個函式：fd2_enemy_turn_action_dispatcher 的兩個「找不到角色」比較與一個撿取種類界限，fd2_execute_ai_item_use 的四個範圍代碼基底與一個加亮起點。本單位沒有全域、沒有 Ghidra 項目。設計只新增一個 enum，其餘沿用 HEAD 中已有的常數：

**1. 角色槽索引的「沒有角色」哨兵（新增 `enum char_idx_sentinel`，放在 `src/include/battle.h`）。** fd2_find_char_by_id_or_template（0x12C60）在戰鬥角色陣列中找 `char_id`（+8）相符且沒有陣亡的角色，找到時 0x12CAC `MOV EAX,ESI` 回傳槽索引；沒找到（含只找到陣亡者、或走到名冊後備路徑）時一律 0x12CE1 `MOV EAX,0xffffffff` 回傳 −1。同檔的 fd2_find_char_at_cursor_pos（0x12C0D）也是找到時 0x12C53 `MOV EAX,ESI` 回傳槽索引、找不到時 0x12C58 `MOV EAX,0xffffffff`。槽索引從 0 起，−1 不是任何槽，是兩個函式共用的「沒有角色」值。dispatcher 在 0x13B89 與 0x13DB1 以 `CMP EAX,-0x1`／JZ 檢查它（類別 3 跳到 0x13B05 的前進、類別 9 跳到 0x13AF3 的類別 0 攻擊）。命名 `CHAR_IDX_NONE = -1`。

```c
/* Character slot index that names no unit: fd2_find_char_by_id_or_template
 * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
enum char_idx_sentinel {
    CHAR_IDX_NONE = -1
};
```

**2. 範圍代碼的直線基底（沿用 HEAD 的 `RANGE_CODE_STRAIGHT_BASE`，`src/include/common.h` `enum range_code`）。** fd2_execute_ai_item_use 在 0x150C2 `MOV AL,[ESI+0x10]` 讀道具的 `cast_range`（fd2_get_item_effect_entry 回傳指標 +0x10），0x150C5 存進 [ESP+0x20]。0x150CC `CMP EAX,0xf`／0x150CF JLE（代碼 < 0x10 走 fd2_compute_aoe_targets），否則 0x150D3 `SUB EAX,0x10` 當直線步數推給 fd2_scan_chars_along_line_with_team_filter（0x150F1）；0x15145 重讀同一個 byte 後 0x1514A `CMP EAX,0x10`／0x1514D JGE 分出游標平移與直線演出；0x151E7 `SUB byte ptr [ESP+0x20],0x10` 就地把代碼改成步數，0x151F7、0x1523A 兩次 MOVZX 讀出當倍率。四處是同一個基底，params_battle_btl_aitg 已定名（HEAD 已有）。

**3. 撿取種類的界限（沿用 HEAD 的 `DROP_EVENT`，`src/include/common.h` `enum drop_kind`）。** 0x13CCE `MOVZX EDX,byte ptr [EAX+0x53]` 從格事件表讀出撿取項目的種類，0x13CDD `CMP EDX,0x2`／0x13CE0 JGE 0x13D00：種類有號小於 2（`DROP_ITEM`、`DROP_GOLD`）才在 0x13CE6 寫進 `drop.kind`（+0x31）、0x13CEC 寫進 `drop.param`（+0x32），種類 0 再由 0x13CF0-0x13CF2 交給 fd2_add_item_to_inventory。2 就是 `drop_kind` 的 `DROP_EVENT`，條件是「種類在 `DROP_EVENT` 之前」，寫成 `ai_param1 < DROP_EVENT`：種類零擴展後存進 AI 參數 1 的堆疊槽（0x13CD2），src/ 以同一個 `int` 區域變數 `ai_param1` 存放。

**4. 加亮的起點（沿用 HEAD 的 `VGA_DAC_LEVEL_COUNT`，`src/include/gfx.h` `enum vga_dac`）。** 0x151B7 `MOV EBX,0x40`，0x151BE `PUSH EBX` 成為 fd2_set_vga_palette_range_with_add（0x11DF2，0x151C6 呼叫，前兩個參數 0、0xFF）的第 3 個參數「亮度增量」，0x151D8 DEC、0x151D9-0x151DB `TEST`／JGE 遞減到 0（含）：從整個色盤加到全白（增量 0x40 讓每個分量都截到 0x3F）漸回原色。這就是 rest_gfx_palette 定義的分量級數 `VGA_DAC_LEVEL_COUNT`。

## 型別、長度、邊界與依據

- `enum char_idx_sentinel` 有負值成員。兩處使用都是與 `int found` 的相等比較（0x13B89、0x13DB1 `CMP EAX,-0x1`／JZ），沒有號性問題，不必轉型。
- `RANGE_CODE_STRAIGHT_BASE`：`range_code` 是 `uint8`，與 int 的 enum 常數比較時提升成 int，所以是有號比較。0x150CC 的 `CMP EAX,0xf`／JLE 寫成 `range_code > RANGE_CODE_STRAIGHT_BASE - 1`（直線掃描在前）；0x150D3 的步數寫成 `range_code - RANGE_CODE_STRAIGHT_BASE`，與比較同型別，編譯器沿用 0x150C9 的 EAX；0x1514A 的 JGE 寫成 `range_code < RANGE_CODE_STRAIGHT_BASE`；0x151E7 的就地 byte SUB 寫成 `range_code -= RANGE_CODE_STRAIGHT_BASE`，之後 0x151F7、0x1523A 以 `(uint32)range_code` 讀出當倍率。四處都以組語逐條比對確認與原版相同。
- `DROP_EVENT`：0x13CE0 是有號 JGE，src/ 寫成 `ai_param1 < DROP_EVENT`，左邊是 `int`，所以是有號比較；與有號數比較的 enum 常數不必轉型（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。
- `VGA_DAC_LEVEL_COUNT` 是指定給 `int brighten`（0x151B7 是 32 位元 `MOV EBX,0x40`），不需轉型；迴圈條件 `brighten >= 0` 不動。
- 這些常數都不是儲存位置的取值集合（found 是槽索引、range_code 是範圍代碼、brighten 是數量），不加 `/* enum */` 註解；fd2_find_char_by_id_or_template 的回傳值主要是槽索引，也不加。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 是空的）。已 commit 的設計紀錄的「交出的事項」中指名本單位的有五項，逐項讀 asm 核對：

- `params_battle_btl_aitg`「## 交出的事項」（I:000150cc:1、I:000150d3:1、I:0001514a:1、I:000151e7:1，0x150CC-0x150D3、0x1514A、0x151E7）：成立，四筆都是道具 `cast_range` 的直線基底，I:000150cc:1 寫成 `RANGE_CODE_STRAIGHT_BASE - 1`，其餘三筆寫成 `RANGE_CODE_STRAIGHT_BASE`（「## 設計」第 2 項）。依據：000150c2, 000150cc, 000150d3, 00015145, 0001514a, 000151e7
- `item_effect`「## 交出的事項」給 rest_battle_btl_ai 的一項（同上四個 key）：成立，同上；AI 對道具走直線掃描（0x150F1）是 asm 事實，與本設計無衝突。依據：000150cc, 000150f1
- `runtime_char`「## 交出的事項」（I:00013cdd:1，0x13CDD）：成立，寫成 `(int)pickup_kind < (int)DROP_EVENT`（「## 設計」第 3 項）。`object2_00053a4d` 第 4 項說同一個 key 由本單位處理，也一致。依據：00013cce, 00013cdd, 00013ce0, 00013ce6, 00013cec
- `rest_gfx_palette`「## 交出的事項」（I:000151b7:1，0x151B7）：成立，寫成 `VGA_DAC_LEVEL_COUNT`（「## 設計」第 4 項）。依據：000151b7, 000151be, 000151c6, 000151d8-000151db
- `spell_effect`「## 交出的事項」給 rest_battle_btl_ai、rest_battle_btl_aisc 的一項（fd2_execute_ai_offensive_spell 0x15311 的函式標頭以 `pSpell[6]` 描述欄位、把 +6 說成「AOE flag」；0x15338-0x1534B）：成立。0x1532F `MOV ESI,EAX` 保存 fd2_get_spell_effect_entry 的回傳指標；0x15331 `CMP dword ptr [ESP+0x44],0x0`／0x15336 JNZ 依第 2 個參數 `ctx_flag` 分路：為 0 時 0x15338 `MOVZX EAX,byte ptr [EAX+0x6]`、0x1533C `TEST EAX,EAX`，值為 0 得 0x15340 `MOV EDI,0x1`，否則 0x15347 `XOR EDI,EDI`；不為 0 時 0x1534B `MOVZX EDI,byte ptr [EAX+0x6]` 直接取用。EDI 在 0x15368 第一個推入，是 0x15381 呼叫 fd2_compute_aoe_targets（0x14818，共推 6 個參數到 0x15375-0x1537B）的第 6 個參數，也就是隊伍篩選值。所以 +6 是 `target_side`、EDI 是隊伍篩選值，不是「AOE flag」；src/ 函式本體已寫成 `pSpell->target_side == TEAM_FILTER_ENEMY ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY`，只有標頭文字（第 234-236 行）與區域變數名 `aoe_flag` 仍是舊說法。這是函式標頭與區域變數名稱，不是本單位候選的寫法（本單位 8 筆候選都不在這個函式），比照 rest_battle_btl_aisc 的做法交給第 36 張逐函式改寫標頭與 plate（見「## 交出的事項」）。依據：0001532f, 00015331, 00015336, 00015338, 0001533c, 00015340, 00015347, 0001534b, 00015368, 00015381

## 重大翻案

無

## 交出的事項

- 給 `rest_battle_btl_turn`：fd2_find_char_at_cursor_pos 與 fd2_find_char_by_id_or_template 的「找不到」回傳值（0x12C58、0x12CE1 `MOV EAX,0xffffffff`，本單位讀過 asm），即 `src/battle/btl_turn.c` 兩個函式結尾的 `return -1;`，請寫成 `return CHAR_IDX_NONE;`（本單位新增的 `enum char_idx_sentinel`，定義的整段見「## 套用」第 1 步；該單位若在本單位 commit 前套用，照第 1 步的條件插入同一段）。
- 給 `rest_dialog_dialog`：`src/dialog/dialog.c` opcode −0x11／−0x12 處理中 `portrait_flip = (found == -1) ? ...` 的兩個 −1 是 fd2_find_char_by_id_or_template 的同一個回傳值，請沿用 `CHAR_IDX_NONE`（本單位沒有讀那兩處的 asm，位址由該單位核對）。
- 給 `fd2_find_char_at_cursor_pos` 回傳值的各使用單位（`src/battle/btl_aitg.c` 第 274 行、`src/ui_menu/menu.c`、`src/ui_menu/menucfg.c`、`src/gfx/rndstat.c`、`src/ui_menu/status.c` 中與 −1 的比較，所屬單位由編排者對照）：同一個「沒有角色」值，可沿用 `CHAR_IDX_NONE`；本單位沒有讀那些位置的 asm。
- 給第 36 張（逐函式改寫）：`src/battle/btl_ai.c` fd2_execute_ai_offensive_spell（0x15311）的函式標頭第 234-236 行（`ctx_flag selects how the spell's AOE field pSpell[6] is read ...`）改用欄位名 `target_side`，並說明 `ctx_flag == 0` 時傳「與 target_side 相反的隊伍篩選值」、否則直接傳 `target_side`，作為 fd2_compute_aoe_targets 的第 6 個參數（隊伍篩選值）；區域變數 `aoe_flag` 一併改成與 rest_battle_btl_aisc 相同的 `team_filter`，Ghidra 的 plate 與區域變數名同步對齊（0x15338-0x1534B、0x15368、0x15381，來源 spell_effect.md「## 交出的事項」）。本單位不在套用時改：本單位的候選都不在這個函式，這是逐函式改寫的範圍。

## 套用

src/ 修改只加一個常數並以同值的常數換字面值，FD2.EXE 應逐 byte 不變。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到（或不只一處）就停下回報 blocked。

1. `src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

   ```c
   /* Character slot index that names no unit: fd2_find_char_by_id_or_template
    * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
   enum char_idx_sentinel {
       CHAR_IDX_NONE = -1
   };
   ```

2. `src/battle/btl_ai.c` fd2_execute_ai_item_use：
   - 第 358 行 `    if ((uint32)range_class < 0x10) {` 改成 `    if ((uint32)range_class < RANGE_CODE_STRAIGHT_BASE) {`（0x150CC）。
   - 第 370 行 `            (uint32)range_class - 0x10, 0);` 改成 `            (uint32)range_class - RANGE_CODE_STRAIGHT_BASE, 0);`（0x150D3）。
   - 第 377 行 `    if ((uint32)range_class < 0x10) {` 改成 `    if ((uint32)range_class < RANGE_CODE_STRAIGHT_BASE) {`（0x1514A）。第 358 行與第 377 行原文相同，兩行都要改。
   - 第 391 行 `        for (fade_i = 0x40; fade_i >= 0; fade_i--) {` 改成 `        for (fade_i = VGA_DAC_LEVEL_COUNT; fade_i >= 0; fade_i--) {`（0x151B7）。
   - 第 399 行 `            (uint32)(uint8)(range_class - 0x10) *` 改成 `            (uint32)(uint8)(range_class - RANGE_CODE_STRAIGHT_BASE) *`（0x151E7）。
   - 第 414 行 `            (uint32)(uint8)(range_class - 0x10);` 改成 `            (uint32)(uint8)(range_class - RANGE_CODE_STRAIGHT_BASE);`（0x151E7，同一個就地減法的第二次讀出）。
3. `src/battle/btl_ai.c` fd2_enemy_turn_action_dispatcher：
   - 第 593 行 `        if (found == -1) goto seek_advance;` 改成 `        if (found == CHAR_IDX_NONE) goto seek_advance;`（0x13B89）。
   - 第 634 行 `            if ((int)pickup_kind < 2) {` 改成 `            if ((int)pickup_kind < (int)DROP_EVENT) {`（0x13CDD）。
   - 第 672 行 `        if (found == -1) goto case_0_attack;` 改成 `        if (found == CHAR_IDX_NONE) goto case_0_attack;`（0x13DB1）。
4. tests/ 沒有使用這些字面值所在的寫法，不必改。函式標頭（第 322-323 行）的 0x10 說明不動。

Ghidra：新的 `enum char_idx_sentinel` 由 `ghidra_apply.py` 依 battle.h 建在 `/fd2/battle`；沒有全域與標籤要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:ret:fd2_get_item_effect_entry+0x10 | 0x10 | 3 | RANGE_CODE_STRAIGHT_BASE | 000150c2, 000150d3, 00015145, 0001514a, 000151e7 | 道具 cast_range 範圍代碼的直線基底：減去得步數、或比較分出兩條路徑 |
| ret:fd2_find_char_by_id_or_template | 0xffffffff | 2 | CHAR_IDX_NONE | 00012ce1, 00013b89, 00013db1 | 找不到活著的角色時的回傳值 −1，不是任何槽索引 |
| local:fd2_execute_ai_item_use:fade_iter_or_xy | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 000151b7, 000151be, 000151c6, 000151d8-000151db | 加亮的起點：分量級數，增量 0x40 使每個分量截到 0x3F |
| m:b:ret:fd2_get_item_effect_entry+0x10 | 0xf | 1 | RANGE_CODE_STRAIGHT_BASE - 1 | 000150c2, 000150cc, 000150cf | CMP 0xF／JLE 即「代碼 < 0x10」；src/ 寫成 range_code > RANGE_CODE_STRAIGHT_BASE - 1（有號，直線掃描在前） |
| m:f:drop_record.kind | 0x2 | 1 | DROP_EVENT | 00013cce, 00013cdd, 00013ce0, 00013ce6 | 種類在 DROP_EVENT 之前（道具、金錢）才撿起；src/ 寫成 ai_param1 < DROP_EVENT（ai_param1 是 int，撿取時存放種類） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00013b89:1 | CHAR_IDX_NONE | 找不到活著的角色時的回傳值 −1，不是任何槽索引 |
| I:00013cdd:1 | DROP_EVENT | 種類在 DROP_EVENT 之前（道具、金錢）才撿起；src/ 寫成 ai_param1 < DROP_EVENT（ai_param1 是 int，撿取時存放種類） |
| I:00013db1:1 | CHAR_IDX_NONE | 找不到活著的角色時的回傳值 −1，不是任何槽索引 |
| I:000150cc:1 | RANGE_CODE_STRAIGHT_BASE - 1 | CMP 0xF／JLE 即「代碼 < 0x10」；src/ 寫成 range_code > RANGE_CODE_STRAIGHT_BASE - 1（有號，直線掃描在前） |
| I:000150d3:1 | RANGE_CODE_STRAIGHT_BASE | 道具 cast_range 範圍代碼的直線基底：減去得步數、或比較分出兩條路徑 |
| I:0001514a:1 | RANGE_CODE_STRAIGHT_BASE | 道具 cast_range 範圍代碼的直線基底：減去得步數、或比較分出兩條路徑 |
| I:000151b7:1 | VGA_DAC_LEVEL_COUNT | 加亮的起點：分量級數，增量 0x40 使每個分量截到 0x3F |
| I:000151e7:1 | RANGE_CODE_STRAIGHT_BASE | 道具 cast_range 範圍代碼的直線基底：減去得步數、或比較分出兩條路徑 |
