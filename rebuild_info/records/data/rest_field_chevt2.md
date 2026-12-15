# rest_field_chevt2
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的種子是 `src/field/chevt2.c` 中沒有其他單位列為候選的紀錄，共 24 筆必要候選（其中 9 筆由 `object2_00053a81` 退回、2 筆同時由 `base_work_area_geometry` 退回）。本單位沒有全域、沒有 Ghidra 項目，不新增 struct、陣列、列舉或常數；兩筆改用 HEAD 已有的常數，一筆退回，其餘保留字面：

- **背包格數 8（I:0003554b:1，`fd2_chapter_event_handler_3a__ch26_pickup`）改寫成 `INVENTORY_SLOT_COUNT`。** 0x35543 `CALL 0x1B8A6`（`fd2_count_occupied_inventory_slots`）的回傳值在 0x3554B `CMP EAX,0x8`、0x3554E `JNZ 0x35598`；相等時顯示 0x35567 `PUSH 0x1e0`（`GAME_TEXT_BAG_FULL`）的背包已滿對話。被呼叫函式回傳 0～8 的已用格數（已審核的 `rest_field_chevt1` 以 0x1B8CE、0x1B8DB 確認），8 就是 common.h 的 `INVENTORY_SLOT_COUNT`，與 `rest_field_chevt1` 對 0x34DEA 的決定相同。相等比較，不需要 `(int)` 轉型。
- **道具名稱頁基底 0xB5（I:000355bb:1，同函式）改寫成 `GAME_TEXT_ITEM_NAME_BASE`。** 0x355B6 `MOVZX EAX,byte ptr [ESP+EAX+0x8]` 從本機道具 ID 表取出道具 ID，0x355BB `ADD EAX,0xb5`、0x355C0 寫進 `data_fd2_dialog_last_action_text_id_param`，接著 0x355DC `PUSH 0x1a6`（`GAME_TEXT_CHEST_ITEM_FOUND`，「打開寶箱得到〈內嵌頁〉」）在 0x355E7 顯示；所以 0xB5 + 道具 ID 是內嵌的道具名稱頁，與已審核的 `consts_fdtxt_page` 定的 `GAME_TEXT_ITEM_NAME_BASE`（dialog.h，值 0xB5）同義。src/ 的 `src/field/chevt2.c` 第 563 行正是該紀錄交出事項點名、要求擁有者讀 asm 後沿用的位置。加法的運算元是 enum 常數，codegen 不變。
- **`fd2_find_inventory_slot_with_item` 的找不到值 −1（I:00035705:1，`fd2_chapter_event_handler_3d__ch26_ward_recruit`）退回 `rest_ui_menu_status`。** 0x356FD `CALL 0x31860` 後 0x35705 `CMP EAX,-0x1`、0x35708 `JNZ 0x3574D`；這是 callee 定義的回傳值，已審核的 `rest_field_chend2` 對同一個值（0x241C5、0x24211）也退回定義它（0x318A3）的函式所在單位，本單位沿用同一去處，讓同一個回傳值只在一處命名。
- **其餘 21 筆保留字面。** 它們都是單一章節劇情資料決定的數，各自只在一處（或同一函式的一對位置）使用，沒有跨章可重用的集合；與已審核的 `rest_field_chevt1`（第 6 章回合門檻 0xF、第 9 章旗標值 2 保留字面）、`params_field_chevt2`（出場群組值保留字面）、`runtime_char`（第 29 章候選角色槽數 3 在 0x35DDB 保留字面、`fd2_set_combat_aux_block_byte_d_low4_for_char_range` 的角色槽參數保留字面）的決定一致：
  - 回合門檻：0x35195 `CMP dword ptr [0x53BEF],0x2`／0x3519C `JNZ`（第 21 章只在回合 2 顯示對話）；0x35236 `CMP dword ptr [0x53BEF],0x3`／0x3523D `JNZ 0x35A2E`（第 22 章只在回合 3 顯示對話）。
  - 第 23 章的基準回合 0xE：0x352EC `MOV AL,[0x53BEF]`、0x352F1 `SUB AL,0xe`、0x352F3 `ADD AL,AL`、0x352F8 推入成為 0x352FD `CALL 0x35822` 的出場群組；0x3530A 同樣減 0xE、0x3530E `INC AL`，0x35313 推入後落入 0x35318 的 CALL。兩處是同一個基準回合，只在這個函式。
  - 格事件旗標第 0x10 項在不同章節有不同意義，比較或寫入的值都是該章劇情的數：第 27 章是擊倒計數（0x358F9 讀出，0x358FD `CMP EAX,0x1`、0x3595D `CMP EAX,0x2`，相等時 0x35918、0x35979 把同一個 EAX 當對話段落推入）；第 29 章是出場群組值（0x35D4D `MOV byte ptr [EAX+0x10],0x4`，0x35C41 讀出、0x35C45 推入 0x35C4A `CALL 0x35822`，0x35C5B `CMP EAX,0x7`／0x35C5E `JZ` 在群組 7 不再排定下一回合）；第 30 章是階段值（0x35FC8 `ADD EAX,0x2` 得到對話段落，0x35FFD、0x3602F `MOV EDX,0x18`／`SUB EDX,EAX` 得到角色槽，0x36016 `CMP EAX,0x4`／0x36019 `JZ 0x36078` 走最後階段，0x3604F `ADD EAX,0x19`、0x3606A `ADD EAX,0x1A` 得到兩名同行角色的角色槽）。
  - 第 29 章大事件的預備階段終值：0x35D74 `MOVZX EBX,byte ptr [EBX+0x11]`、0x35D78 `CMP EBX,0x4`、0x35D7B `JZ 0x35DA5`。
  - 對話段落迴圈：0x35E18 `MOV byte ptr [ESP],0x3` 初值，0x35E4C 讀出、0x35E50 `CMP EBX,0x6`／0x35E53 `JLE`，0x35E3A `PUSH EBX` 當 `fd2_display_dialog_scene` 的段落編號；src/ 寫成 `page = 3; page <= 6`（照原版的 `CMP EBX,0x6`／`JLE`），`fd2_display_dialog_scene` 的段落編號在 src/ 一律寫字面。
  - 迴圈上限：0x3562D `MOVZX EAX,BL`、0x35630 `CMP EAX,0x5`／0x35633 `JL`，迴圈本體 0x35627 把格事件旗標第 i 項設成 1，i 是格事件編號，不是道具 ID 表的索引（表以 0x355AF 讀到的地形類別為索引），所以不寫成道具表的長度；5 是第 26 章可拾取格的格事件數。0x357C8 `CMP EBX,0x3B`／0x357CB `JL`，EBX 是 0x357B3 推入 `fd2_blit_indexed_sprite` 的精靈索引，0x3B 是 FDOTHER.DAT 資源 0x2D（`FDOTHER_WARD_JOIN_ANIM`）的畫格數，只用在這個迴圈。
  - 候選角色槽數 3：0x35F19 `MOV ECX,0x3`／0x35F23 `IDIV ECX`、0x35F3E `MOV EBX,0x3`／0x35F48 `IDIV EBX`，餘數加上 0x35F12 讀出的旗標第 0x15 項；與 0x35DDB `SUB AL,0x3` 是同一個數，`runtime_char` 已對 0x35DDB 決定保留字面，本單位三處一致保留字面。

## 型別、長度、邊界與依據

- 不新增型別。`INVENTORY_SLOT_COUNT`（common.h，`enum` 常數，值 8）與 `GAME_TEXT_ITEM_NAME_BASE`（dialog.h，值 0xB5）都已存在，chevt2.c 經 `fd2.h` 看得到。
- `fd2_count_occupied_inventory_slots(char_idx) == INVENTORY_SLOT_COUNT`：回傳 `int`，相等比較，`CMP EAX,0x8`／`JNZ` 不變；`(uint32)item_ids[tile_event] + GAME_TEXT_ITEM_NAME_BASE` 仍是 32 位元加法 `ADD EAX,0xb5`。預期 FD2.EXE identical。
- 保留字面的 21 筆不改程式碼；其中 0x35E50 的值是 6，src/ 以 `page <= 6` 寫同一個上限（有號 `JLE`）。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中提到本單位的：

- `object2_00053a81`「## 決定」把 I:00035195:1、I:00035236:1、I:000352f1:1、I:0003530a:1、I:00035fc8:1、I:00035ffd:1、I:0003602f:1、I:0003604f:1、I:0003606a:1 退回本單位（0x35195、0x35236、0x352F1、0x3530A、0x35FC8、0x35FFD、0x3602F、0x3604F、0x3606A）：讀 asm 核對後全部保留字面，理由見「## 設計」。
- `base_work_area_geometry`「## 交出的事項」與「## 決定」把 0x35FFD、0x3602F 的 0x18 退回本單位：核對 0x35FFD-0x36005、0x3602F-0x36038，是第 30 章依階段值算出的角色槽基準，不是幾何，保留字面。
- `object2_00053a81`「## 交出的事項」把 `fd2_chapter_event_handler_52__ch30_major_cinematic` 標頭「downstream scheduler」的說法交給第 36 張（0x35F7E）：屬於註解改寫，維持由第 36 張處理，本單位不重複套用。
- `consts_fdtxt_page`「## 交出的事項」點名 `src/field/chevt2.c` 第 563 行的 `+ 0xB5`：讀 0x355B6-0x355E7 後確認同義，沿用 `GAME_TEXT_ITEM_NAME_BASE`（見「## 設計」）。

## 重大翻案

- `src/field/chevt2.c` 中 `fd2_chapter_event_handler_3a__ch26_pickup` 的標頭說 `table[idx] + 0xB5` 是「道具的精靈編號」，其實是道具名稱的文字頁：0x355C0 寫進 `data_fd2_dialog_last_action_text_id_param` 後，0x355DC 的文字頁 0x1A6 把它當內嵌頁顯示道具名稱。
- `fd2_chapter_event_handler_4a__ch29_dyn_turn_event` 與 `fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger` 的標頭把第 29 章格事件旗標第 0x10 項叫做「8 階段的頭像計數、以 chapter id 播頭像」，其實它是出場群組值：0x35C41-0x35C4A 把它交給 `fd2_cinematic_chapter_portrait_dump_with_white_flash` 當出場群組，4b 在 0x35D4D 寫入 4，4a 每次加 1（0x35997），到 7 時 0x35C5B 不再排定下一回合（0x35C64-0x35C71 被跳過）。推論（依 src/ 註解，本單位沒有讀章節出場資料）：第 29 章回合事件第 0 項只由 4b 在 0x35D5C 排定，所以 4a 實際用到的群組只有 4～7。

## 交出的事項

- 給第 36 張（逐函式改寫）：`src/field/chevt2.c` 中 `fd2_chapter_event_handler_34__ch23_portrait_cutscene` 標頭（第 205-211 行）的「portrait id／pair」、`fd2_chapter_event_handler_4a__ch29_dyn_turn_event` 標頭（第 1156-1160 行）的「8-stage rotating portrait／chapter id = the current stage value」與 `fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger` 標頭（第 1224-1225 行）的「prime handler_4A's 8-stage counter to 4」改成出場群組（spawn group）的說法；依據 0x352EC-0x352FD、0x35305-0x35318、0x35C41-0x35C4A、0x35C5B、0x35D4D。`params_field_chevt2` 已把 callee 參數 `portrait_set_id` 的改名交給同一張票。

## 套用

1. `src/field/chevt2.c`（`fd2_chapter_event_handler_3a__ch26_pickup`，0x3554B）：第 553 行
   `    if (usable_slots == 8) {`
   改成
   `    if (usable_slots == INVENTORY_SLOT_COUNT) {`
2. `src/field/chevt2.c` 同一函式（0x355BB）：第 566 行
   `            (uint32)item_id_table[tile_attr] + 0xB5;`
   改成
   `            (uint32)item_id_table[tile_attr] + GAME_TEXT_ITEM_NAME_BASE;`
3. `src/field/chevt2.c` 同一函式的標頭第 517 行
   ` * publish the picked-up item sprite id (table[idx] + 0xB5) for the dialog, show`
   改成
   ` * publish the picked-up item's name page (table[idx] + GAME_TEXT_ITEM_NAME_BASE) for the dialog, show`
4. 其餘 21 筆保留字面，不改程式碼；I:00035705:1 退回 `rest_ui_menu_status`，第 670 行的 `0xFFFFFFFF` 本單位不動。tests/ 沒有要改的地方。FD2.EXE 預期 identical。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x4 | 3 | 4 | 00035d4d, 00035c41, 00035c45, 00035c4a, 00035c5b | 保留字面：第 29 章寫進格事件旗標第 0x10 項的出場群組值 4（4a 下一次載入的群組），劇情資料 |
| local:fd2_chapter_event_handler_4f__ch29_dyn_turn_event:in_EAX | 0x3 | 2 | 3 | 00035f19, 00035f23, 00035f3e, 00035f48, 00035ddb | 保留字面：第 29 章從最後三個角色槽中挑選的候選數（IDIV 除數），與 0x35DDB 的 3 一致，runtime_char 已對 0x35DDB 保留字面 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x2 | 2 | 2 | 000358f9, 0003595d, 00035960, 00035979 | 保留字面：第 27 章擊倒計數 2（第 3 次擊倒時演出段落 2），劇情資料 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x18 | 2 | 0x18 | 00035ffd, 00036002, 00036005, 0003602f, 00036034, 00036038 | 保留字面：第 30 章依階段值算出的角色槽基準（角色槽 = 0x18 − 階段值），劇情決定的角色槽 |
| m:g:data_fd2_battle_turn_counter | 0xe | 2 | 0x0E | 000352ec, 000352f1, 000352f3, 000352fd, 00035305, 0003530a, 0003530e, 00035318 | 保留字面：第 23 章的基準回合（出場群組 =（回合 − 0xE）× 2，第二次再加 1），劇情資料 |
| local:fd2_chapter_event_handler_3a__ch26_pickup:bVar2 | 0x5 | 1 | 5 | 0003562d, 00035630, 00035633, 00035627 | 保留字面：第 26 章可拾取格的格事件數（把旗標 0～4 設成已觸發），不是道具 ID 表的索引 |
| local:fd2_chapter_event_handler_3d__ch26_ward_recruit:uVar1 | 0x3b | 1 | 0x3B | 000357a3, 000357b3, 000357c8, 000357cb | 保留字面：FDOTHER.DAT 資源 0x2D 的畫格數，只用在這個迴圈 |
| local:fd2_chapter_event_handler_4c__ch29_major_cinematic:bStack_8 | 0x3 | 1 | 3 | 00035e18, 00035e1c, 00035e3a | 保留字面：第 29 章頁迴圈的第一個對話段落，段落編號在 src/ 一律寫字面 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x1 | 1 | 1 | 000358f9, 000358fd, 00035900, 00035918 | 保留字面：第 27 章擊倒計數 1（第 2 次擊倒時演出段落 1），劇情資料 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x7 | 1 | 7 | 00035c57, 00035c5b, 00035c5e, 00035c64 | 保留字面：第 29 章最後一個出場群組，劇情資料 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x19 | 1 | 0x19 | 0003604d, 0003604f, 00036052, 00036053 | 保留字面：第 30 章階段 0 第一名同行角色的角色槽（角色槽 = 階段值 × 2 + 0x19） |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x1a | 1 | 0x1A | 00036068, 0003606a, 0003606d, 0003606e | 保留字面：第 30 章階段 0 第二名同行角色的角色槽（角色槽 = 階段值 × 2 + 0x1A） |
| m:b:ptr:stack+? | 0xb5 | 1 | GAME_TEXT_ITEM_NAME_BASE | 000355b6, 000355bb, 000355c0, 000355dc, 000355e7 | 道具名稱頁 = 道具 ID + 0xB5，當文字頁 0x1A6 的內嵌頁 |
| m:g:data_fd2_battle_turn_counter | 0x2 | 1 | 2 | 00035195, 0003519c | 保留字面：第 21 章只在回合 2 顯示對話，劇情資料 |
| m:g:data_fd2_battle_turn_counter | 0x3 | 1 | 3 | 00035236, 0003523d | 保留字面：第 22 章只在回合 3 顯示對話，劇情資料 |
| ret:fd2_count_occupied_inventory_slots | 0x8 | 1 | INVENTORY_SLOT_COUNT | 00035543, 0003554b, 0003554e, 00035567 | 背包格數：回傳值是 0～8 的已用格數，等於 8 表示背包已滿（相等比較） |
| ret:fd2_find_inventory_slot_with_item | 0xffffffff | 1 | - | 000356fd, 00035705, 00035708 | → rest_ui_menu_status：fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1，由定義這個回傳值（0x318A3）的函式所在單位命名，與 rest_field_chend2 的退回一致 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00035d78:1 | 4 | 保留字面：第 29 章格事件旗標第 0x11 項的預備階段終值，等於 4 才播放主鏡頭（0x35D74-0x35D7B），與同組的出場群組值意義不同 |
| I:00036016:1 | 4 | 保留字面：第 30 章最後一個階段值，等於 4 時走 0x36078 的分支（0x36016-0x36019），與同組的出場群組值意義不同 |
| I:00035fc8:1 | 2 | 保留字面：第 30 章階段 0 對應的對話段落（段落 = 階段值 + 2，0x35FC4-0x35FD2），與同組的擊倒計數意義不同 |
| I:00035e50:1 | 6 | 保留字面：第 29 章頁迴圈的最後一個段落 6；原版是有號 JLE 6（0x35E4C-0x35E53），src/ 寫成 page <= 6（寫成 page < 7 時編成 CMP 7／JL） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00035195:1 | 2 | 保留字面：第 21 章只在回合 2 顯示對話，劇情資料 |
| I:00035236:1 | 3 | 保留字面：第 22 章只在回合 3 顯示對話，劇情資料 |
| I:000352f1:1 | 0x0E | 保留字面：第 23 章的基準回合（出場群組 =（回合 − 0xE）× 2，第二次再加 1），劇情資料 |
| I:0003530a:1 | 0x0E | 保留字面：第 23 章的基準回合（出場群組 =（回合 − 0xE）× 2，第二次再加 1），劇情資料 |
| I:0003554b:1 | INVENTORY_SLOT_COUNT | 背包格數：回傳值是 0～8 的已用格數，等於 8 表示背包已滿（相等比較） |
| I:000355bb:1 | GAME_TEXT_ITEM_NAME_BASE | 道具名稱頁 = 道具 ID + 0xB5，當文字頁 0x1A6 的內嵌頁 |
| I:00035630:1 | 5 | 保留字面：第 26 章可拾取格的格事件數（把旗標 0～4 設成已觸發），不是道具 ID 表的索引 |
| I:00035705:1 | - | → rest_ui_menu_status：fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1，由定義這個回傳值（0x318A3）的函式所在單位命名，與 rest_field_chend2 的退回一致 |
| I:000357c8:1 | 0x3B | 保留字面：FDOTHER.DAT 資源 0x2D 的畫格數，只用在這個迴圈 |
| I:000358fd:1 | 1 | 保留字面：第 27 章擊倒計數 1（第 2 次擊倒時演出段落 1），劇情資料 |
| I:0003595d:1 | 2 | 保留字面：第 27 章擊倒計數 2（第 3 次擊倒時演出段落 2），劇情資料 |
| I:00035c5b:1 | 7 | 保留字面：第 29 章最後一個出場群組，劇情資料 |
| I:00035d4d:1 | 4 | 保留字面：第 29 章寫進格事件旗標第 0x10 項的出場群組值 4（4a 下一次載入的群組），劇情資料 |
| I:00035d78:1 | 4 | 保留字面：第 29 章格事件旗標第 0x11 項的預備階段終值，等於 4 才播放主鏡頭（0x35D74-0x35D7B），與同組的出場群組值意義不同 |
| I:00035e18:1 | 3 | 保留字面：第 29 章頁迴圈的第一個對話段落，段落編號在 src/ 一律寫字面 |
| I:00035e50:1 | 6 | 保留字面：第 29 章頁迴圈的最後一個段落 6；原版是有號 JLE 6（0x35E4C-0x35E53），src/ 寫成 page <= 6（寫成 page < 7 時編成 CMP 7／JL） |
| I:00035f19:1 | 3 | 保留字面：第 29 章從最後三個角色槽中挑選的候選數（IDIV 除數），與 0x35DDB 的 3 一致，runtime_char 已對 0x35DDB 保留字面 |
| I:00035f3e:1 | 3 | 保留字面：第 29 章從最後三個角色槽中挑選的候選數（IDIV 除數），與 0x35DDB 的 3 一致，runtime_char 已對 0x35DDB 保留字面 |
| I:00035fc8:1 | 2 | 保留字面：第 30 章階段 0 對應的對話段落（段落 = 階段值 + 2，0x35FC4-0x35FD2），與同組的擊倒計數意義不同 |
| I:00035ffd:1 | 0x18 | 保留字面：第 30 章依階段值算出的角色槽基準（角色槽 = 0x18 − 階段值），劇情決定的角色槽 |
| I:00036016:1 | 4 | 保留字面：第 30 章最後一個階段值，等於 4 時走 0x36078 的分支（0x36016-0x36019），與同組的出場群組值意義不同 |
| I:0003602f:1 | 0x18 | 保留字面：第 30 章依階段值算出的角色槽基準（角色槽 = 0x18 − 階段值），劇情決定的角色槽 |
| I:0003604f:1 | 0x19 | 保留字面：第 30 章階段 0 第一名同行角色的角色槽（角色槽 = 階段值 × 2 + 0x19） |
| I:0003606a:1 | 0x1A | 保留字面：第 30 章階段 0 第二名同行角色的角色槽（角色槽 = 階段值 × 2 + 0x1A） |
