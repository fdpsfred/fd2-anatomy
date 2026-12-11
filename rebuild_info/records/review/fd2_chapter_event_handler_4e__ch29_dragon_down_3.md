# fd2_chapter_event_handler_4e__ch29_dragon_down_3

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035ed2-00035ed7 | src/field/chevt2.c:1365-1368 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體不讀入口 ESP 以上的堆疊，與 src/ 的 `(void)event_arg` 不讀參數相同；參數是一個 dword 的堆疊參數，由間接呼叫端（`fd2_fire_chapter_turn_events_for_phase` 推 0、`fd2_process_battle_drop_entries` 推 EDI）以 `ADD ESP,4` 清除，與 cdecl 的 `uint32` 參數相同 |
| 00035edc-00035ee5 | src/field/chevt2.c:1369-1370 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`）；`MOV byte ptr [EAX+0x14],0x1` 是 byte 寬度寫入第 0x14 項、值 1，與 `[0x14] = 1` 相同。沒有條件、沒有其他記憶體存取，唯一的副作用是這一次寫入，沒有 I/O 或亂數抽取。`RET` 不清堆疊、沒有回傳值，與 `void` 相同 |
