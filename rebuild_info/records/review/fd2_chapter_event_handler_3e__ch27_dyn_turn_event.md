# fd2_chapter_event_handler_3e__ch27_dyn_turn_event

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035898-0003589d | src/field/chevt2.c:711-714 | 行為相同 | `PUSH 0x4`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的 4；沒有保存暫存器、沒有區域變數。本體完全不讀入口 ESP+4 的堆疊參數，對應 src/ 的 `(void)event_arg;`；呼叫者（例如 0x1D88F 推 ESI、0x1D897 `ADD ESP,4`）負責清除參數，與 `void fn(uint32)` 的堆疊呼叫相同 |
| 000358a2-000358ab | src/field/chevt2.c:715 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`，`CMP byte ptr [EAX+0x11],0` 以 byte 寬度讀第 0x11 項與 0 比較，`JNZ 0x358C6` 不是 0 就直接返回；等值比較沒有號性問題，對應 `*(uint8 *)(ptr + 0x11) == 0` 的 if。`signedness.py` 對本函式列出 0 處 |
| 000358ad-000358ba | src/field/chevt2.c:716-717 | 行為相同 | `MOV DL,byte ptr [0x53BEF]` 只讀 `data_fd2_battle_turn_counter`（`int32`）的低 byte，`INC DL` 以 8 位元加 1，`MOV EAX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`，`MOV byte ptr [EAX+3],DL` 寫進 `turn_events[0].turn`（`chapter_battle_setup` +0x03 的 `uint8`）。`(uint8)(counter + 1)` 的結果只取低 8 位元，與先截低 byte 再 8 位元加 1 相同，進位不影響寫入的 byte |
| 000358bd-000358c6 | src/field/chevt2.c:718-720 | 行為相同 | `MOV EAX,[0x53AD5]` 重新讀旗標陣列指標（中間的寫入可能與它重疊，所以編譯器重讀），`MOV byte ptr [EAX+0x11],1` 把第 0x11 項設成 1；0x358C6 的 `RET` 是兩條路徑共用的返回，不清堆疊、沒有回傳值，與 `void` 相同。全函式的全域寫入只有這兩個 byte，沒有其他呼叫、I/O 或亂數抽取 |
