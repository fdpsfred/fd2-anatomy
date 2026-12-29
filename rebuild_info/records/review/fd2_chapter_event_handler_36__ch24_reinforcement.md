# fd2_chapter_event_handler_36__ch24_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003535d-00035362 | src/field/chevt2.c:354-356 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器；堆疊參數 `event_arg` 由呼叫者清除（cdecl），本體與落入的 fd2_delay_400ms 都沒有讀它，src/ 以 `(void)event_arg` 表示 |
| 00035367-00035372 | src/field/chevt2.c:358 | 行為相同 | `PUSH dword [0x53BEF]` 直接推入 `data_fd2_battle_turn_counter`（int32）的 32 位元值，沒有截斷或擴展，與以 int32 傳給 uint32 參數 `spawn_group` 的轉換相同（位元不變）；`CALL 0x10B4E`（`fd2_place_spawn_group_and_dump_tmp`），`ADD ESP,0x4` 清除；回傳值不使用 |
| 00035375-0003537e | src/field/chevt2.c:360 | 行為相同 | 由右到左 `PUSH 4`、`PUSH 0` 後 `CALL 0x135DD`（`fd2_pan_cursor_and_window`），第 1 個參數目標 X 為 0、第 2 個參數目標 Y 為 4，與 `fd2_pan_cursor_and_window(0, 4)` 相同；cdecl 由本函式以 `ADD ESP,0x8` 清除；回傳值不使用 |
| 00035381-0003538b | src/field/chevt2.c:361 | 行為相同 | `PUSH 0x190` 後 `CALL 0x375B2`（CRT `delay`），等待 400 毫秒；`ADD ESP,0x4` 清除；回傳值不使用 |
| 0003538e-00035397 | src/field/chevt2.c:362 | 行為相同 | `PUSH 0x16`、`PUSH 0` 後 `CALL 0x135DD`，目標 X 0、目標 Y 0x16，與 `fd2_pan_cursor_and_window(0, 0x16)` 相同；`ADD ESP,0x8` 清除 |
| 0003539a-000353a4 | src/field/chevt2.c:363 | 行為相同 | `PUSH 0x190`、`CALL 0x375B2`（`delay`）、`ADD ESP,0x4`，等待 400 毫秒 |
| 000353a7-000353b0 | src/field/chevt2.c:364 | 行為相同 | `PUSH 0x18`、`PUSH 0x1A` 後 `CALL 0x135DD`，目標 X 0x1A、目標 Y 0x18，與 `fd2_pan_cursor_and_window(0x1A, 0x18)` 相同；`ADD ESP,0x8` 清除 |
| 000353b3-000353bd | src/field/chevt2.c:365 | 行為相同 | `PUSH 0x190`、`CALL 0x375B2`（`delay`）、`ADD ESP,0x4`，等待 400 毫秒 |
| 000353c0-000353c9 | src/field/chevt2.c:366-368 | 行為相同 | `PUSH 2`、`PUSH 0x1A` 後 0x353C4 `CALL 0x135DD`，目標 X 0x1A、目標 Y 2，與 `fd2_pan_cursor_and_window(0x1A, 2)` 相同；0x353C9 `ADD ESP,0x8` 清除後沒有 RET，直接落入 0x353CC 的 fd2_delay_400ms 本體（`PUSH 0x190`、`CALL delay`、`ADD ESP,0x4`、不帶清除量的 `RET`），所以第四次等待 400 毫秒並返回本函式的呼叫者，堆疊與 src/ 的 `delay(400)` 後返回相同；EAX 不是回傳值。fd2_chapter_event_handler_39__ch26_reinforcement 以 JMP 進入 0x353C4，不影響本函式的行為 |
