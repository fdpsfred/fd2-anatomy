# fd2_chapter_event_handler_43__ch28_arm_turn_event

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035a2f-00035a34 | src/field/chevt2.c:906-909 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體不讀入口 ESP 以上的堆疊，與 src/ 的 `(void)event_arg` 不讀參數相同；參數是一個 dword 的堆疊參數，由間接呼叫端（`fd2_fire_chapter_turn_events_for_phase` 推 0、`fd2_process_battle_drop_entries` 推 EDI）以 `ADD ESP,4` 清除，與 cdecl 的 `uint32` 參數相同 |
| 00035a39-00035a47 | src/field/chevt2.c:910-912 | 行為相同 | `MOV EAX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`（`chapter_battle_setup *`）；`MOV DL,byte ptr [0x53BEF]` 只讀 `data_fd2_battle_turn_counter`（`int32`）的低 byte，對應 `(uint8)` 轉型；`MOV byte ptr [EAX+0x6],DL` 是 byte 寬度寫入 `turn_events[1].turn`（`turn_events` 在 +0x03、每項 3 byte，第 1 項 +0x06、`turn` 在項內 +0）。沒有條件、沒有加減，唯一的副作用是這一次全域寫入，沒有 I/O 或亂數抽取。`RET` 不清堆疊、沒有回傳值，與 `void` 相同 |
