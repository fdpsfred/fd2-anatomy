# fd2_chapter_event_handler_51__ch30_boss_defeat_pump

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035f6f-00035f74 | src/field/chevt2.c:1471-1473 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。第 1 個堆疊參數（入口 ESP+4，cdecl，由呼叫者清除；章節事件處理表的呼叫點 0x1AC19 推 EDI、0x1A858 推 0、0x19510 推 EBP）本體完全不讀，src/ 以 `(void)event_arg` 表示。重建版的探測量同為 4 |
| 00035f79-00035f7e | src/field/chevt2.c:1475 | 行為相同 | `MOV EAX,[0x53AD5]` 以 32 位元讀 data_fd2_field_map_tile_event_consumed_flags_ptr（fixup 指向 0x53AD5，型別 `uint8 *`）；`INC byte ptr [EAX+0x10]` 把第 0x10 byte（第 30 章的階段計數）就地加 1，8 位元環繞，沒有任何條件。src/ 的 `[0x10]++` 對 `uint8` 元素做同樣的讀改寫，編成同一條 `INC byte ptr`；沒有讀旗標以外的記憶體，也不檢查指標是否為 0 |
| 00035f81-00035f8e | src/field/chevt2.c:1476-1477 | 行為相同 | `MOV DL,byte ptr [0x53BEF]` 只讀 data_fd2_battle_turn_counter（int32）的低 byte，`INC DL` 以 8 位元加 1；`MOV EAX,[0x53A55]` 讀 data_fd2_tile_event_data_table_ptr（fixup 指向 0x53A55），`MOV byte ptr [EAX+0x3],DL` 寫成 byte：+0x03 = `turn_events`（+0x03）第 0 項（`chapter_turn_event` 大小 3，`ASSERT_SIZE` 固定）的 `turn`（+0）。src/ 的 `(uint8)(data_fd2_battle_turn_counter + 1)` 取 32 位元和的低 8 bit，等於低 byte 加 1 後 8 位元環繞，值相同。寫入順序先階段計數、後回合事件表，src/ 順序相同；兩次寫入之間沒有呼叫 |
| 00035f91-00035f91 | src/field/chevt2.c:1478 | 行為相同 | `RET` 不帶清除量（cdecl，`watcom_abi.md`）；沒有回傳值，原型是 void。全函式的副作用只有這兩個 byte 寫入，沒有呼叫（`__CHK` 以外）、I/O 與亂數抽取 |
