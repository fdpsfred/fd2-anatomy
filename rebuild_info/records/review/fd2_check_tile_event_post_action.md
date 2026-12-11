# fd2_check_tile_event_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013a44-00013a4e | src/battle/btl_turn.c:243-249 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`SUB ESP,0x8` 配置 8 byte 的 `tile_info tile`（`ASSERT_SIZE(tile_info, 8)`），沒有其他放在堆疊的區域變數；函式以 cdecl 從堆疊取 3 個參數，沒有回傳值，沒有保存任何暫存器（只用 EAX、EDX；`watcom_abi.md`） |
| 00013a51-00013a61 | src/battle/btl_turn.c:251 | 行為相同 | `MOV EAX,ESP` 取得 `tile` 的位址當第 3 個引數先推入，再推入 world_y（入口 +8，推了 1 個之後是 [ESP+0x14]）與 world_x（入口 +4，推了 2 個之後同樣是 [ESP+0x14]），由右到左；呼叫 fd2_read_tile_attribute_at_pos（0x12E38），呼叫者以 `ADD ESP,0xc` 清除 3 個引數，與原型 `(uint32 x, uint32 y, tile_info *info)` 相同 |
| 00013a64-00013a69 | src/battle/btl_turn.c:253-254 | 行為相同 | [ESP+4] 是 `tile.attr.flags`（`tile_info.attr` 在 +4、`tile_attribute.flags` 在 +0），`TEST byte,0x60` 是 `TILE_ATTR_PICKUP_MASK`；任一位元為 1 時 `JNZ` 跳到結尾 0x13A9B，不讀紀錄、不寫全域，與 src/ 的提早 `return` 相同；byte 的位元測試沒有號性問題 |
| 00013a6b-00013a72 | src/battle/btl_turn.c:255-257 | 行為相同 | [ESP+2] 是 `tile.tile_event`（uint16），`MOVZX` 零擴展成 32 位元存進 `tile_event`（uint32）；`TEST EAX,EAX`／`JZ` 在事件編號 0 時跳到結尾，與 `tile_event == 0` 時 `return` 相同 |
| 00013a74-00013a83 | src/battle/btl_turn.c:261-265 | 行為相同 | `DEC EAX` 是 `tile_event--`；`ADD EAX,EAX` 乘上 `sizeof(tile_step_event)`（2），讀全域指標 `data_fd2_tile_event_data_table_ptr`（0x53A55）加上去；+0x33 是 `chapter_battle_setup.step_events` 的位移（`ASSERT_OFFSET(chapter_battle_setup, step_events, 0x33)`），`MOVZX EDX,byte [EAX+0x33]` 讀 `handler_idx`（+0），`MOVZX EAX,byte [EAX+0x34]` 讀 `trigger`（+1），兩個都零擴展成 uint32 區域變數，在比較之前都讀出，與 src/ 先讀兩個欄位再判斷相同；事件編號 1～31（5 bit）減 1 後不會變成負數，索引沒有號性問題；只讀不寫 |
| 00013a87-00013a93 | src/battle/btl_turn.c:266-267 | 行為相同 | `CMP EDX,0xff`／`JZ`：`handler_idx` 等於 `CHAPTER_EVENT_HANDLER_NONE` 時跳到結尾；`CMP EAX,[ESP+0x14]`／`JNZ`：`event_trigger` 與第 3 個參數 trigger（`SUB ESP,0x8` 之後入口 +0xC 在 [ESP+0x14]）不相等時跳到結尾；兩個都是 32 位元相等比較，沒有號性問題，`&&` 的短路順序相同 |
| 00013a95-00013a9e | src/battle/btl_turn.c:268-270 | 行為相同 | 兩個條件都成立時把 `handler_idx` 以 dword 寫進 `data_fd2_chapter_pending_event_handler_idx`（0x51A8F，uint32），這是唯一的副作用；`ADD ESP,0x8` 釋放 `tile`，`RET` 不帶堆疊調整，參數由呼叫者清除 |
