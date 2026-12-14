# fd2_chapter_event_handler_4a__ch29_dyn_turn_event

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035c32-00035c37 | src/field/chevt2.c:1147-1149 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存暫存器、沒有區域變數。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x4A 項 0x51CB9 的統一單參數 cdecl）本體沒有讀取（`(void)event_arg`），由呼叫者清除，沒有回傳值 |
| 00035c3c-00035c4f | src/field/chevt2.c:1151-1152 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`，`MOVZX EAX,byte ptr [EAX+0x10]` 零擴展第 0x10 項，`PUSH EAX` 當出場群組（src/ 的 `(uint32)` 轉型），再推 tile y 0x1D、tile x 0xA；`CALL 0x35822`（`fd2_cinematic_chapter_portrait_dump_with_white_flash`，參數 `int, int, uint32`）後 `ADD ESP,0xc` 由本函式清除（cdecl）；回傳值不使用 |
| 00035c52-00035c5e | src/field/chevt2.c:1154 | 行為相同 | 呼叫後重新 `MOV EAX,[0x53AD5]`、`MOVZX EAX,byte ptr [EAX+0x10]` 讀同一項（callee 可能改寫，src/ 也重新讀），`CMP EAX,0x7`／`JZ 0x35992`：等於 7 時跳過排定、直接到遞增尾段，與 `!= 7` 的相等比較相同 |
| 00035c64-00035c74 | src/field/chevt2.c:1155-1159 | 行為相同 | `MOV DL,byte ptr [0x53BEF]` 只讀 `data_fd2_battle_turn_counter` 的低 byte、`INC DL` 以 8 位元加 1，`MOV EAX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`、`MOV byte ptr [EAX+0x3],DL` 寫 `turn_events[0].turn`（`chapter_battle_setup` +3），與 src/ 的 `(uint8)(data_fd2_battle_turn_counter + 1)` 相同（截斷後只有低 byte 參與）；`JMP 0x35992` 進 `fd2_chapter_event_handler_40__ch27_mech_defeat_seq` 的遞增尾段（`MOV EAX,[0x53AD5]`、`INC byte ptr [EAX+0x10]`、`RET`，ESP 是入口值），即第 1159 行的 `[0x10]++`（`uint8` 元素，8 位元遞增）與函式結束；兩條路徑都經過遞增，與 src/ 相同 |
