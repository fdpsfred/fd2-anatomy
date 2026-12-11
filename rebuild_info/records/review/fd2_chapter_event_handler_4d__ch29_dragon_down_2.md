# fd2_chapter_event_handler_4d__ch29_dragon_down_2

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035ebe-00035ec3 | src/field/chevt2.c:1335-1337 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體不讀入口 ESP 以上的堆疊，與 src/ 的 `(void)event_arg` 不讀參數相同；參數是一個 dword 的堆疊參數，由間接呼叫端（`fd2_fire_chapter_turn_events_for_phase` 推 0、`fd2_process_battle_drop_entries` 推 EDI）以 `ADD ESP,4` 清除，與 cdecl 的 `uint32` 參數相同 |
| 00035ec8-00035ed1 | src/field/chevt2.c:1339-1340 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`）；`MOV byte ptr [EAX+0x13],0x1` 是 byte 寬度寫入索引 0x13，對應 `uint8` 陣列元素 `[0x13] = 1`。沒有條件、沒有迴圈、沒有呼叫，唯一的副作用是這一次全域寫入，沒有 I/O 或亂數抽取。`RET` 不清堆疊、沒有回傳值，與 `void` 相同 |
