# fd2_chapter_event_handler_41__ch28_dyn_turn_event

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003599b-000359a0 | src/field/chevt2.c:829-831 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；唯一的堆疊參數 `event_arg` 本體不讀（src/ 以 `(void)event_arg` 表示），cdecl 由呼叫者清除；沒有保存暫存器 |
| 000359a5-000359ae | src/field/chevt2.c:833 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`）；`CMP byte ptr [EAX+0x10],0x0` 是 byte 大小讀第 0x10 項與 0 比較；`JNZ 0x359C7` 不是 0 就直接到 RET，與 `if (...[0x10] == 0)` 一致，相等比較沒有號性問題 |
| 000359b0-000359bb | src/field/chevt2.c:834-835 | 行為相同 | `MOV EAX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`（`chapter_battle_setup *`）；`MOV DL,byte ptr [0x53BEF]` 只讀 `data_fd2_battle_turn_counter`（int32）的低 byte，沒有加 1；`MOV byte ptr [EAX+0x3],DL` 寫進 `turn_events[0].turn`（+0x03，uint8），等於 `(uint8)data_fd2_battle_turn_counter` 的截斷存入 |
| 000359be-000359c3 | src/field/chevt2.c:836 | 行為相同 | 重讀 `[0x53AD5]` 後 `MOV byte ptr [EAX+0x10],0x1`：第 0x10 項寫入 1，之後再進入時在 0x359AE 直接返回 |
| 000359c7-000359c7 | src/field/chevt2.c:837-838 | 行為相同 | `RET`：兩條路徑的共同出口，bare RET 由呼叫者清除參數；EAX 不是回傳值（原型為 void） |
