# rest_field_chevt1
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的種子是 `src/field/chevt1.c` 中沒有其他單位列為候選的紀錄，共 6 筆必要候選（其中 I:00034883:1 由 `object2_00053a81` 退回本單位）。本單位不新增 struct、陣列、列舉、常數或全域，只決定這 6 個立即數的寫法：

- **背包格數 8（I:00034dea:1，`fd2_chapter_event_handler_08__ch13_first_time`）改寫成 `INVENTORY_SLOT_COUNT`。** 0x34DE2 `CALL 0x1B8A6`（`fd2_count_occupied_inventory_slots`）的回傳值在 0x34DEA `CMP EAX,0x8`、0x34DED `JZ 0x34E3A` 直接跳到 RET，不給道具。被呼叫的函式在 0x1B8CE `CMP EAX,0x8`／0x1B8D1 `JGE` 逐格走完 8 格背包（0x1B8D3-0x1B8D8 以格號×2 + 0xA 取 `runtime_char.inventory` 的一格），0x1B8DB `TEST byte ptr [EDX],0x80` 不是空格才 0x1B8E0 `INC EBX`，所以回傳值是 0～8 的已用格數，等於 8 就是背包已滿。這個 8 與 common.h 的 `INVENTORY_SLOT_COUNT`（runtime_char.md 定義，值 8）是同一個量。比較是相等比較（JZ），不需要 `(int)` 轉型。
- **第 5 章存活掃描的角色槽 7 與 0x25（I:0003475d:1、I:00034765:1，`fd2_chapter_event_handler_13__ch5_boss_defeat`）保留字面。** 0x3475D `MOV EBX,0x7`、0x34765 `CMP EBX,0x25`／0x34768 `JGE 0x3477D`（有號、不含），每圈 0x3476A `PUSH EBX` 傳給 0x3476B `CALL 0x3453E`（`fd2_check_char_is_dead`）當角色槽索引。範圍 7～0x24 與同函式 0x34728-0x3472E 傳給 `fd2_set_combat_aux_block_byte_d_low4_for_char_range` 的 7、0x24（含）是同一段敵方角色槽，由第 5 章出場資料的順序決定。runtime_char.md 對 `fd2_set_combat_aux_block_byte_d_low4_for_char_range` 的角色槽參數一律保留字面（「章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱」），本單位沿用同一決定。
- **第 9 章清除範圍的結束界限 0x22（I:00034aa2:1，`fd2_chapter_event_handler_1e__ch9_laiting_defeat`）保留字面。** 0x34A85 `MOV EDX,0xC` 起、0x34AA1 `INC EDX`、0x34AA2 `CMP EDX,0x22`／0x34AA5 `JL`（有號、不含），迴圈內 0x34A8C-0x34A9C 以 EDX×0x50 + 0x34 寫 `runtime_char.ai_class` 為 0；是第 9 章劇情指定的角色槽 0xC～0x21，理由同上。
- **第 6 章隊長被擊倒演出的回合門檻 0xF（I:00034883:1，`fd2_chapter_event_handler_17__ch6_captain_defeat`）保留字面。** 0x34883 `CMP dword ptr [0x53BEF],0xF`、0x3488A `JGE 0x35C22`（有號）在回合數大於等於 15 時直接跳到 RET，略過後續演出；15 是第 6 章劇情指定的回合數，只在這裡使用，沒有可重用的名稱。
- **第 9 章寫進格事件旗標第 0x10 項的值 2（I:00034b57:1，`fd2_chapter_event_handler_1e__ch9_laiting_defeat`）保留字面。** 0x34B52 `MOV EAX,[0x53AD5]`、0x34B57 `MOV byte ptr [EAX + 0x10],0x2`。這一格在第 9 章不是布林：`fd2_chapter_event_handler_1f__ch9_reinforcement` 在 0x34B67-0x34B6C 以 `MOVZX` 讀出、0x34B70 `PUSH EAX` 後 0x34B71 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）當頭像組編號載入，0x34B82 `INC byte ptr [EAX + 0x10]` 再加 1。本函式自己在 0x34B17-0x34B19 已載入頭像組 1，所以 2 是下一次援軍要載入的頭像組編號。頭像組編號是各章劇情資料的編號，`fd2_load_chapter_portraits_and_dump_tmp` 的其他呼叫也都寫字面（例如 0x34890 `PUSH 0x2`、0x34B17 `PUSH 0x1`），保留字面 2。

## 型別、長度、邊界與依據

不新增任何型別。`INVENTORY_SLOT_COUNT` 是 common.h 的 enum 常數（common.h 第 37 行，值 8），chevt1.c 透過 `fd2.h` 已看得到；`fd2_count_occupied_inventory_slots` 宣告在 ui_menu.h 第 241 行，回傳 `int`，與 enum 常數做相等比較，Watcom 產生的 `CMP EAX,0x8` 不變，預期 FD2.EXE identical。其餘 5 筆保留字面，不改程式碼。

## 後續事項

無。followups.tsv 沒有分派給本單位的後續事項。已 commit 的設計紀錄中提到 rest_field_chevt1 的只有 `object2_00053a81.md` 的「## 決定」與「## 紀錄對應」把 I:00034883:1（0x34883）退回本單位，已在上面的設計中處理（保留字面 0xF）；沒有紀錄在「## 交出的事項」中交給本單位的項目。

## 重大翻案

- src/field/chevt1.c 中 `fd2_chapter_event_handler_1e__ch9_laiting_defeat` 的註解說寫進格事件旗標第 0x10 格的 2 是「用不同於其他處理函式的 1 的值把觸發消耗掉」，實際上這一格在第 9 章是援軍頭像組的計數：0x34B57 寫入 2 之後，`fd2_chapter_event_handler_1f__ch9_reinforcement` 在 0x34B6C 讀出它當 `fd2_load_chapter_portraits_and_dump_tmp` 的頭像組編號（0x34B71），並在 0x34B82 加 1；本函式在 0x34B17 已載入頭像組 1，所以 2 是下一批援軍的頭像組。

## 交出的事項

無

## 套用

1. `src/field/chevt1.c`（`fd2_chapter_event_handler_08__ch13_first_time`，0x34DEA）：第 440 行
   `        if (fd2_count_occupied_inventory_slots(stepping_char_id) != 8 &&`
   改成
   `        if (fd2_count_occupied_inventory_slots(stepping_char_id) != INVENTORY_SLOT_COUNT &&`
2. `src/field/chevt1.c` 同一函式的註解第 418 行
   ` * fd2_count_occupied_inventory_slots(0) != 8 (the count of the lord's used`
   改成
   ` * fd2_count_occupied_inventory_slots(0) != INVENTORY_SLOT_COUNT (the count of the lord's used`
3. `src/field/chevt1.c`（`fd2_chapter_event_handler_1e__ch9_laiting_defeat` 的註解）第 1291-1292 行
   ```
    *   - Consume tile-event slot 0x10 with value 2 (distinct from the "1"
    *     written by the other handlers).
   ```
   改成
   ```
    *   - Set byte [0x10] of the tile-event consumed-flags block to 2: in
    *     chapter 9 that byte is the reinforcement portrait-set counter read
    *     by fd2_chapter_event_handler_1f__ch9_reinforcement (this handler
    *     already loaded portrait set 1, so set 2 is the next batch).
   ```
4. 其餘 5 筆（I:0003475d:1、I:00034765:1、I:00034aa2:1、I:00034883:1、I:00034b57:1）保留字面，不改程式碼。tests/ 沒有要改的地方。

### 手動

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_chapter_event_handler_13__ch5_boss_defeat:char_idx | 0x7 | 1 | 7 | 0003475d, 0003476a, 0003476b, 0003472c | 保留字面：第 5 章劇情指定的敵方角色槽起點，與 0x3472C 的範圍起點相同；沿用 runtime_char.md 對角色槽的決定 |
| local:fd2_chapter_event_handler_13__ch5_boss_defeat:char_idx | 0x25 | 1 | 0x25 | 00034765, 00034768, 0003472a | 保留字面：第 5 章敵方角色槽終點 0x24 的下一格（有號 JGE、不含） |
| local:fd2_chapter_event_handler_1e__ch9_laiting_defeat:iVar2 | 0x22 | 1 | 0x22 | 00034a85, 00034aa1, 00034aa2, 00034aa5 | 保留字面：第 9 章劇情指定的角色槽 0xC～0x21 的結束界限（有號 JL、不含） |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x2 | 1 | 2 | 00034b57, 00034b6c, 00034b71, 00034b82 | 保留字面：第 9 章下一批援軍的頭像組編號，劇情資料 |
| m:g:data_fd2_battle_turn_counter | 0xf | 1 | 0xF | 00034883, 0003488a, 00035c22 | 保留字面：第 6 章劇情指定的回合門檻（有號 JGE） |
| ret:fd2_count_occupied_inventory_slots | 0x8 | 1 | INVENTORY_SLOT_COUNT | 00034dea, 00034ded, 0001b8ce, 0001b8db | 背包格數：回傳值是 0～8 的已用格數，等於 8 表示背包已滿（相等比較） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0003475d:1 | 7 | 保留字面：第 5 章劇情指定的敵方角色槽起點，與 0x3472C 的範圍起點相同；沿用 runtime_char.md 對角色槽的決定 |
| I:00034765:1 | 0x25 | 保留字面：第 5 章敵方角色槽終點 0x24 的下一格（有號 JGE、不含） |
| I:00034883:1 | 0xF | 保留字面：第 6 章劇情指定的回合門檻（有號 JGE） |
| I:00034aa2:1 | 0x22 | 保留字面：第 9 章劇情指定的角色槽 0xC～0x21 的結束界限（有號 JL、不含） |
| I:00034b57:1 | 2 | 保留字面：第 9 章下一批援軍的頭像組編號，劇情資料 |
| I:00034dea:1 | INVENTORY_SLOT_COUNT | 背包格數：回傳值是 0～8 的已用格數，等於 8 表示背包已滿（相等比較） |
