# fd2_chapter_event_handler_39__ch26_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000354dd-000354e2 | src/field/chevt2.c:466-468 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；堆疊參數 `event_arg` 由呼叫者清除（cdecl），本體與借用的尾段都沒有讀它，src/ 以 `(void)event_arg` 表示 |
| 000354e7-000354f2 | src/field/chevt2.c:470 | 行為相同 | `PUSH dword [0x53BEF]` 直接推入 `data_fd2_battle_turn_counter`（int32）的 32 位元值，沒有截斷或擴展，與以 int32 傳給 uint32 參數 `spawn_group` 的轉換相同（位元不變）；`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`），`ADD ESP,0x4` 清除；回傳值不使用 |
| 000354f5-000354f9 | src/field/chevt2.c:471-473 | 行為相同 | 由右到左 `PUSH 0`、`PUSH 9` 後 `JMP 0x353C4`，進入 `fd2_chapter_event_handler_36__ch24_reinforcement` 最後一次平移的 `CALL 0x135DD`（`fd2_pan_cursor_and_window`），第 1 個參數目標 X 為 9、第 2 個參數目標 Y 為 0，與 `fd2_pan_cursor_and_window(9, 0)` 相同；0x353C9 `ADD ESP,0x8` 清除兩個參數，接著落入 `fd2_delay_400ms`（0x353CC `PUSH 0x190`、`CALL 0x375B2` CRT `delay`、`ADD ESP,0x4`、`RET`），等待 400 毫秒，與 `delay(400)` 相同；尾段以 bare RET 回到本函式的呼叫者，堆疊與直接呼叫後返回相同；EAX 不是回傳值 |
