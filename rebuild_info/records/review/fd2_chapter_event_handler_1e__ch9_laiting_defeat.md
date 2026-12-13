# fd2_chapter_event_handler_1e__ch9_laiting_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034a7a-00034a84 | src/field/chevt1.c:1266-1271 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存迴圈要用的 callee-saved 暫存器，0x34B5B `POP EBX` 還原。本體不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x1E 項的單一 dword cdecl 參數，由呼叫端清除，0x34B5C 的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00034a85-00034aa5 | src/field/chevt1.c:1273-1275 | 行為相同 | `MOV EDX,0xC` 後 `JMP` 到 0x34AA2 先比較：`CMP EDX,0x22`、`JL` 是有號、不含等號的比較，對應 `int32 i` 的 `i < 0x22`，起值 0xC 小於界限，迴圈正好執行 0x16 次（角色槽 0xC～0x21），不會是 0 次。本體以 `SHL 2`、`LEA EBX,[EDX+EAX]`、`SHL 4` 算出 i×0x50（`runtime_char` 大小），每圈重新讀 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`），以 byte 立即數 0 寫入元素 +0x34（`ai_class`），對應 `data_fd2_battle_runtime_char_array_ptr[i].ai_class = AI_CLASS_ATTACK_SEEK_ADVANCE`；整個 byte 被覆蓋，寫前不讀原值 |
| 00034aa7-00034ac5 | src/field/chevt1.c:1277-1280 | 行為相同 | `MOV DL,[0x53BEF]` 讀 `data_fd2_battle_turn_counter` 的低 byte，`INC DL` 以 8 bit 加 1，寫到 `[0x53A55]`（`data_fd2_tile_event_data_table_ptr`）指向的區塊 +3，即 `turn_events[0].turn`；再重讀回合計數低 byte、`ADD DL,2`，寫到 +6（`turn_events[1].turn`）。src/ 的 `(uint8)(data_fd2_battle_turn_counter + 2)` 取低 8 bit，與 8 bit 加法的結果相同；兩次都重新讀指標與計數，寫入順序與 src/ 相同 |
| 00034ac8-00034aea | src/field/chevt1.c:1282-1289 | 行為相同 | 讀一次 `[0x53A45]` 後 `ADD EAX,0x370`（0xB×0x50）得 `p[0xB]` 的位址，之後依序寫：+0x05 `flags` byte 0、+0x06 `team` byte 1（`TEAM_NPC`）、+0x07 `form_id` byte 6（`CHAR_LAITEN`）、+0x08 `char_id` byte 6（`CHAR_LAITEN`）、+0x31 `drop.kind` byte 0xFF（`DROP_NONE`）、+0x34 `ai_class` byte 0x80（`AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_SEEK_ADVANCE`）、+0x40 `hp_current` word 1。位移、寬度、值與順序都與 src/ 的 7 個指派相同，指標只讀一次對應區域變數 `p` |
| 00034af0-00034b14 | src/field/chevt1.c:1291-1292 | 行為相同 | 由右到左推入 `fd2_display_dialog_scene` 的 9 個參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、2（段落編號）、`[0x53A79]`（`data_fd2_current_chapter_text_ptr`），`CALL 0x15F84`，`ADD ESP,0x24` 由呼叫端清除；回傳值不使用，與 src/ 的呼叫相同 |
| 00034b17-00034b1e | src/field/chevt1.c:1293 | 行為相同 | `PUSH 0x1`、`CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）、`ADD ESP,0x4`：單一堆疊參數 1，呼叫端清除，回傳值不使用；1 是出場群組（callee 只建立出場紀錄 `spawn_group` 等於它的角色），依 `param_fd2_load_chapter_portraits_and_dump_tmp` 的決定保留字面值 |
| 00034b21-00034b45 | src/field/chevt1.c:1294-1295 | 行為相同 | 與 0x34AF0 段相同的 9 個參數，只有段落編號是 3；`CALL 0x15F84`、`ADD ESP,0x24`，回傳值不使用 |
| 00034b48-00034b48 | src/field/chevt1.c:1297 | 行為相同 | `MOV dword ptr [0x53EC8],0`：`data_fd2_battle_pending_xp_credit`（`int32`）整個 dword 寫 0，與 src/ 相同 |
| 00034b52-00034b5c | src/field/chevt1.c:1298-1299 | 行為相同 | 讀 `[0x53AD5]`（`data_fd2_field_map_tile_event_consumed_flags_ptr`，`uint8 *`）後以 byte 立即數 2 寫 +0x10，對應 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 2`；之後 `POP EBX`、`RET`，沒有回傳值 |
