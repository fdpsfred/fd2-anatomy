# fd2_chapter_event_handler_1b__ch8_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000349d9-000349de | src/field/chevt1.c:1147-1149 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；堆疊參數 `event_arg` 由呼叫者清除（cdecl），本體與借用的尾段都沒有讀它，src/ 以 `(void)event_arg` 表示 |
| 000349e3-000349ec | src/field/chevt1.c:1151 | 行為相同 | 由右到左 `PUSH 2`、`PUSH 8` 後 `CALL 0x135DD`（`fd2_pan_cursor_and_window`），第 1 個參數目標 X 為 8、第 2 個參數目標 Y 為 2，與 `fd2_pan_cursor_and_window(8, 2)` 相同；cdecl 由本函式以 `ADD ESP,0x8` 清除兩個參數；回傳值不使用 |
| 000349ef-000349f6 | src/field/chevt1.c:1152 | 行為相同 | `PUSH 0x64` 後 `CALL 0x375B2`（CRT `delay`），等待 100 毫秒；`ADD ESP,0x4` 清除參數；回傳值不使用 |
| 000349f9-00034a04 | src/field/chevt1.c:1153 | 行為相同 | `PUSH dword [0x53BEF]` 直接推入 `data_fd2_battle_turn_counter`（int32）的 32 位元值，沒有截斷或擴展，與以 int32 傳給 uint32 參數 `spawn_group` 的轉換相同（位元不變）；`CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`），`ADD ESP,0x4` 清除；回傳值不使用 |
| 00034a07-00034a09 | src/field/chevt1.c:1154-1155 | 行為相同 | `PUSH 0x64` 後 `JMP 0x353D1`，進入 `fd2_delay_400ms` 尾段的 `CALL delay`／`ADD ESP,0x4`／`RET`，跳過該函式自己的 `PUSH 0x190`，所以等待的是這裡推入的 100 毫秒；尾段清除這個參數後以 bare RET 回到本函式的呼叫者，堆疊與直接寫 `delay(100)` 後返回相同；EAX 不是回傳值 |
