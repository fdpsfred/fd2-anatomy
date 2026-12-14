# fd2_chapter_event_handler_49__ch29_dragon_down_1

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035c23-00035c2d | src/field/chevt2.c:1108-1113 | 行為相同 | `PUSH 0x4`、`CALL 0x36CD7`（`__CHK`）是編譯器序言的堆疊探測，由建置選項產生；沒有保存暫存器。0x35C2D `JMP 0x35AAE` 進入 `fd2_chapter_event_handler_44__ch28_dialog_with_state` 的尾段（此時 ESP 是本函式入口值）：`MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`）、`MOV byte ptr [EAX+0x12],1` 以 byte 寬度寫入第 0x12 項、`RET` 回到本函式的呼叫端，與 src/ 的 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x12] = 1;` 相同；借用尾段是編譯器合併相同指令序列的結果。唯一的堆疊參數 `event_arg`（事件處理表 0x51B91 第 0x49 項 0x51CB5，`fd2_process_battle_drop_entries` 推入、呼叫端以 `ADD ESP,4` 清除）沒有被讀取，src/ 以 `(void)event_arg;` 表示；沒有條件、I/O 或亂數抽取，EAX 留著指標值但呼叫端不使用，與 `void` 相同 |
