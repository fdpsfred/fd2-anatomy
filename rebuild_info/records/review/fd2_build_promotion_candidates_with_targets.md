# fd2_build_promotion_candidates_with_targets

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031793-00031798 | src/ui_menu/promote.c:444-446 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述 |
| 0003179d-000317a8 | src/ui_menu/promote.c:444-450 | 行為相同 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,8` 配置 count（[ESP+4]，byte）與 char_idx（[ESP]，int32）；入口 +4 的 out_chars 載入 EBP、入口 +8 的 out_target_forms 載入 EDI。cdecl、兩個參數都在堆疊（`watcom_abi.md`），唯一呼叫者 0x31396-0x313A5 推入兩個區域緩衝區的位址並自行 `ADD ESP,8` |
| 000317ac-000317b8 | src/ui_menu/promote.c:452-453 | 行為相同 | count 寫 0（byte）、char_idx 寫 0（dword），`JMP` 到迴圈的測試；迴圈「遞增排在測試之前」的排列由本體中的 `continue` 產生（`original_compiler.md` 對照表），與原版相同 |
| 000317ba-000317c6 | src/ui_menu/promote.c:453 | 行為相同 | `INC dword ptr [ESP]` 遞增 char_idx；讀出後與 0x53BFB（`data_fd2_shared_menu_party_member_count`，int32）`CMP`、有號 `JGE` 到 0x31853 結束。src/ 的 char_idx 與人數都是 int，比較有號；人數為 0 或負時迴圈 0 次，回傳 0 |
| 000317cc-000317de | src/ui_menu/promote.c:454-455 | 行為相同 | idx*5 再 SHL 4 得 idx*0x50（`sizeof(runtime_char)`），每圈重新讀 0x53A45（`data_fd2_battle_runtime_char_array_ptr`）加上去得 unit（ESI）；`MOVZX EBX,byte ptr [ESI+0x7]` 讀 `runtime_char.form_id` 零擴展成 int 的 form_id |
| 000317e2-000317e9 | src/ui_menu/promote.c:456-458 | 行為相同 | `MOVZX` 讀 [ESI+0x21] `runtime_char.level`，`CMP EAX,0x14`（`PROMOTION_MIN_LEVEL`）、有號 `JL` 回到遞增。level 零擴展後是 0～255，有號比較與 src/ 中 uint8 提升成 int 的比較相同 |
| 000317eb-000317ee | src/ui_menu/promote.c:459-461 | 行為相同 | `CMP EBX,0x12`（`PROMOTABLE_FORM_COUNT`）、有號 `JGE` 回到遞增。src/ 的 form_id 是 int、與 enum 常數比較，條件跳躍同樣是有號；值是零擴展的 0～255，有號與無號結果相同 |
| 000317f0-000317f3 | src/ui_menu/promote.c:462-464 | 行為相同 | `CMP EBX,7`（`CHAR_LANCELOT`）、`JZ` 回到遞增；相等比較，號性無關 |
| 000317f5-000317fd | src/ui_menu/promote.c:465 | 行為相同 | `MOVZX` 讀 count 當索引，char_idx 的低 byte 寫入 out_chars（EBP）第 count 個元素；src/ 的 `(uint8)char_idx` 同樣只存低 byte |
| 00031800-00031808 | src/ui_menu/promote.c:466 | 行為相同 | `MOV DL,BL`、`ADD DL,0x20`（`PROMOTED_FORM_BASE`）以 8 位元相加，`LEA ESI,[EDI+EAX]` 得 &out_target_forms[count] 並寫入；ESI 留到 0x31827 再用。form_id < 0x12，和不會溢出 byte |
| 0003180a-00031821 | src/ui_menu/promote.c:467-469 | 行為相同 | `MOVZX` 讀 0x526A7（`data_fd2_ui_per_basic_portrait_class_change_key_item_id_table`）第 form_id 個元素零擴展，推入當第 2 個參數，`PUSH dword ptr [ESP+4]`（推入一個之後即 char_idx）當第 1 個參數，呼叫 fd2_find_inventory_slot_with_item（0x31860，cdecl，`ADD ESP,8` 自行清除）；回傳的 int 與 -1（`INVENTORY_SLOT_NOT_FOUND`）`CMP`、`JZ` 跳過覆寫。表值 0xFF 的形態也照樣以 0xFF 搜尋，src/ 相同 |
| 00031823-00031827 | src/ui_menu/promote.c:470 | 行為相同 | `MOV AL,BL`、`ADD AL,0x32`（`PROMOTED_FORM_KEY_ITEM_BASE`），寫回 ESI 所指的同一格（count 是沒有取位址的區域變數，呼叫不會改變它，ESI 由 callee 保存） |
| 00031829-0003183f | src/ui_menu/promote.c:472-474 | 行為相同 | `CMP EBX,9`（`CHAR_YUNI`）、`JNZ` 到 count 遞增；相等時推入 0x5A（`ITEM_SPIRIT_PACT_SEAL`）與 char_idx 呼叫 fd2_find_inventory_slot_with_item，`ADD ESP,8`，回傳值與 -1 比較、`JZ` 跳過 |
| 00031841-00031846 | src/ui_menu/promote.c:475 | 行為相同 | 重讀零擴展的 count，byte 寫 0x34（`CHAR_YUNI_SUMMONER`）到 out_target_forms（EDI）第 count 個元素 |
| 0003184a-0003184e | src/ui_menu/promote.c:478 | 行為相同 | `INC byte ptr [ESP+4]`：count 以 8 位元遞增（255 加 1 繞回 0，src/ 的 uint8 相同），`JMP` 回到 char_idx 遞增 |
| 00031853-0003185f | src/ui_menu/promote.c:480-481 | 行為相同 | `MOVZX EAX,byte ptr [ESP+4]` 把 count 零擴展到 EAX 回傳，`ADD ESP,8`、還原四個暫存器、`RET`（cdecl 不清參數）。src/ 回傳型別是 int、`return count;` 由 uint8 零擴展，與原版相同；呼叫者 0x313A3-0x313A8 以整個 EAX 使用（`MOV ESI,EAX`、`TEST EAX,EAX`） |
