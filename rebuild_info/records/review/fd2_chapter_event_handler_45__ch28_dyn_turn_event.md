# fd2_chapter_event_handler_45__ch28_dyn_turn_event

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035ab8-00035abd | src/field/chevt2.c:971-972 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。重建版的探測量同為 4 |
| 00035ac2-00035ada | src/field/chevt2.c:973 | 行為相同 | `MOV EDX,[ESP+0x4]` 以 32 位元讀第 1 個堆疊參數 `char_idx`（入口 ESP+4，cdecl，由呼叫者清除；章節事件處理表的呼叫點如 0x1712C、0x1D88F 推入角色索引，0x1A858 推入 0）；`MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EDX,EAX`、`SHL EDX,0x4` 把它乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），32 位元乘法、溢位截斷，與 src/ 的 `uint32` 索引相同；`MOV EAX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45）；`CMP byte ptr [EDX+EAX+0x6],0x0` 以 byte 讀 `team`（+0x06）與 `TEAM_ENEMY`（0）比較，`JZ 0x35B04` 在相等時直接返回，是 `team != TEAM_ENEMY` 為假時整個 if 不做。不檢查索引範圍與指標是否為 0，src/ 也不檢查 |
| 00035adc-00035ae5 | src/field/chevt2.c:974 | 行為相同 | `MOV EAX,[0x53AD5]` 以 32 位元讀 data_fd2_field_map_tile_event_consumed_flags_ptr（fixup 指向 0x53AD5）；`CMP byte ptr [EAX+0x11],0x0`、`JNZ 0x35B04`：第 0x11 byte 不是 0 就返回，src/ 的 `[0x11] == 0` 是 `&&` 的第 2 項，只在第 1 項成立時才讀，短路順序相同。比較只問等不等於 0，沒有號性差別 |
| 00035ae7-00035aeb | src/field/chevt2.c:975 | 行為相同 | 沿用 EAX 裡同一個指標值（src/ 在兩次讀取之間沒有寫入，編譯器不重讀，行為相同）；`CMP byte ptr [EAX+0x12],0x0`、`JZ 0x35B04`：第 0x12 byte 等於 0 就返回，是 `&&` 的第 3 項 `[0x12] != 0`。本函式不寫第 0x12 byte |
| 00035aed-00035af8 | src/field/chevt2.c:976-977 | 行為相同 | `MOV EAX,[0x53A55]` 讀 data_fd2_tile_event_data_table_ptr（fixup 指向 0x53A55）；`MOV DL,byte ptr [0x53BEF]` 只讀 data_fd2_battle_turn_counter（int32）的低 byte，`MOV [EAX+0x9],DL` 寫成 byte：+0x09 = `turn_events` 的 +0x03 加第 2 項 × 3（`chapter_turn_event` 大小 3，`ASSERT_SIZE` 固定）的 `turn`（+0）。src/ 的 `(uint8)data_fd2_battle_turn_counter` 取低 8 bit，值與只讀低 byte 相同；沒有加 1 |
| 00035afb-00035b00 | src/field/chevt2.c:978 | 行為相同 | `MOV EAX,[0x53AD5]` 在寫過回合事件表之後重讀 data_fd2_field_map_tile_event_consumed_flags_ptr（中間有記憶體寫入，編譯器保守重讀；指標本身沒被改，值相同），`MOV byte ptr [EAX+0x11],0x1` 把第 0x11 byte 寫成 1。全函式的副作用只有這兩個 byte 寫入，先寫回合事件表、後寫旗標，src/ 順序相同；沒有呼叫、I/O 與亂數抽取 |
| 00035b04-00035b04 | src/field/chevt2.c:979-980 | 行為相同 | 三個條件不成立時的跳躍目標與成立時的落點共用同一個 `RET`，不帶清除量（cdecl，`watcom_abi.md`）；沒有回傳值，原型是 void |
