# fd2_chapter_event_handler_08__ch13_first_time

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034dcd-00034dd2 | src/field/chevt1.c:425-426 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；沒有保存任何暫存器、沒有區域變數。唯一的堆疊參數 `char_idx`（事件處理表 0x51B91 第 0x08 項的統一單參數 cdecl，呼叫者傳入行動單位的 runtime_char 槽索引）由呼叫者清除，沒有回傳值 |
| 00034dd7-00034ddc | src/field/chevt1.c:427 | 行為相同 | `CMP dword [ESP+0x4],0x0`／`JNZ 0x34E3A`：以 dword 比較參數與 0，不等於 0 直接跳到 RET，與 `char_idx == 0` 為 `&&` 的第一個條件相同（相等比較沒有號性問題） |
| 00034dde-00034ded | src/field/chevt1.c:428 | 行為相同 | `PUSH dword [ESP+0x4]` 推的是參數本身（不是字面 0），與 src/ 傳 `char_idx` 相同；`CALL 0x1B8A6`（`fd2_count_occupied_inventory_slots`，參數 `uint32 char_idx`）後 `ADD ESP,0x4` 由本函式清除參數（cdecl）；`CMP EAX,0x8`／`JZ 0x34E3A`：回傳的已用格數等於 `INVENTORY_SLOT_COUNT`（8）就跳到 RET，與 `!= INVENTORY_SLOT_COUNT` 為第二個條件相同（相等比較，`int` 回傳值不需轉型） |
| 00034def-00034dfa | src/field/chevt1.c:429 | 行為相同 | `MOV EAX,[0x53AD5]` 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOVZX EAX,byte [EAX+0x10]` 零擴展讀第 0x10 個 byte，`TEST EAX,EAX`／`JNZ 0x34E3A` 不為 0 就跳到 RET，與 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] == 0` 為第三個條件相同；三個條件依序短路求值，與 `&&` 的順序相同 |
| 00034dfc-00034e07 | src/field/chevt1.c:430 | 行為相同 | 由右到左 `PUSH 0x59`（`ITEM_HERO_BADGE`）、`PUSH dword [ESP+0x8]`（推第一個參數後 ESP 為入口 −4，[ESP+8] 即參數 `char_idx`）；`CALL 0x1BB8C`（`fd2_add_item_to_inventory`，參數 `uint32 char_idx, uint32 item_id`）後 `ADD ESP,0x8` 清除兩個參數；回傳值不使用 |
| 00034e0a-00034e2e | src/field/chevt1.c:431-432 | 行為相同 | 由右到左推入 9 個參數：眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 0xB，最後 `PUSH dword [0x53A79]` 以 32 位元推 `data_fd2_current_chapter_text_ptr` 的值（src/ 以 `(uint32)` 轉型原值傳入）；`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數（cdecl）；回傳值不使用 |
| 00034e31-00034e3a | src/field/chevt1.c:433-435 | 行為相同 | `MOV EAX,[0x53AD5]` 在呼叫後重新讀指標全域，`MOV byte [EAX+0x10],0x1` 以 byte 寫入 1，與 `data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 1` 相同；三個條件不成立的路徑都跳到這裡的 bare `RET`，由呼叫者清除參數，EAX 不是回傳值 |
