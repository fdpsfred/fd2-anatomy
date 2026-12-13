# fd2_chapter_event_handler_1f__ch9_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034b5d-00034b62 | src/field/chevt1.c:1330-1332 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。本體與跳入的尾段（0x353D1-0x353D9）都不讀入口 ESP+4 的參數，與 src/ 的 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x1F 項的單一 dword cdecl 參數，由呼叫端清除，尾段的 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00034b67-00034b76 | src/field/chevt1.c:1334-1335 | 行為相同 | `MOV EAX,[0x53AD5]` 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOVZX EAX,byte ptr [EAX+0x10]` 以 byte 零擴展讀第 0x10 項，與 src/ 的 `uint8` 陣列元素傳給 `uint32 spawn_group` 參數時的零擴展相同；推入後 `CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）、`ADD ESP,0x4`，單一參數 cdecl 由呼叫端清除，回傳值（`void`）不使用 |
| 00034b79-00034b8a | src/field/chevt1.c:1336-1338 | 行為相同 | 呼叫後 `MOV EAX,[0x53AD5]` 重新讀指標（callee 可能改動全域，src/ 每次經指標全域存取，同樣重讀），`INC byte ptr [EAX+0x10]` 以 byte 讀改寫同一項，與 `[0x10]++` 對 `uint8` 元素的 8 位元遞增（0xFF 回繞為 0）相同；`PUSH 0x0`、`PUSH 0x0` 夾在讀指標與 INC 之間只是排程，不影響 INC 的位址與值。`CALL 0x135DD`（`fd2_pan_cursor_and_window`）以 X=0（[ESP]）、Y=0（[ESP+4]）呼叫，`ADD ESP,0x8` 清除，對應 `fd2_pan_cursor_and_window(0, 0)` |
| 00034b8d-00034b97 | src/field/chevt1.c:1339 | 行為相同 | `PUSH 0xC8`、`CALL 0x375B2`（CRT `delay`）、`ADD ESP,0x4`：等 200 毫秒，對應 `delay(200)` |
| 00034b9a-00034bb0 | src/field/chevt1.c:1340-1341 | 行為相同 | `PUSH 0x0`（Y）、`PUSH 0xC`（X）、`CALL 0x135DD`、`ADD ESP,0x8` 對應 `fd2_pan_cursor_and_window(0xC, 0)`；接著 `PUSH 0xC8`、`CALL 0x375B2`、`ADD ESP,0x4` 對應 `delay(200)` |
| 00034bb3-00034bc9 | src/field/chevt1.c:1342-1343 | 行為相同 | `PUSH 0xB`（Y）、`PUSH 0xC`（X）、`CALL 0x135DD`、`ADD ESP,0x8` 對應 `fd2_pan_cursor_and_window(0xC, 0xB)`；接著 `PUSH 0xC8`、`CALL 0x375B2`、`ADD ESP,0x4` 對應 `delay(200)` |
| 00034bcc-00034bdd | src/field/chevt1.c:1344-1346 | 行為相同 | `PUSH 0xB`（Y）、`PUSH 0x0`（X）、`CALL 0x135DD`、`ADD ESP,0x8` 對應 `fd2_pan_cursor_and_window(0, 0xB)`。`PUSH 0xC8` 後 `JMP 0x353D1` 進入 `fd2_delay_400ms` 本體內的尾段：`CALL 0x375B2`（`delay`）、`ADD ESP,0x4`、`RET`，等於 `delay(200)` 後返回，呼叫次數、參數與堆疊平衡與 src/ 的最後一個 `delay(200)` 加函式結尾相同 |
