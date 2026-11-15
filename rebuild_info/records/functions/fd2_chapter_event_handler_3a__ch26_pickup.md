# fd2_chapter_event_handler_3a__ch26_pickup

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：踩到格事件的角色索引（`runtime_char` 陣列索引），用來讀該角色的 `portrait_id`，並傳給 fd2_count_usable_inventory_slots 與 fd2_add_item_to_inventory 當角色索引。依據：0003551e, 00035531, 0003553f, 0003560c
- 沒有回傳值的用途：兩個分支最後都在 0x3563A 清除框架後 RET，EAX 是 fd2_close_status_screen_with_slide_out 或 fd2_tick_tile_event_animations 留下的值。依據：0003558e, 00035593, 00035635, 0003563a, 00035640

## 手寫組語函式
- 否：入口是 `PUSH 0x44` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX／ESI／EDI、SUB ESP 配置框架，區域陣列初始化用 MOVSD＋MOVSB 是編譯器的結構複製寫法，其餘是一般 cdecl 呼叫與 ADD ESP 清除。依據：000354fe, 00035503, 0003550b, 00035517, 00035518

## 時序敏感
- 否：沒有直接存取硬體、沒有忙等迴圈，唯一的迴圈只寫 5 個旗標 byte；對話逐字輸出與等待按鍵的節奏在 fd2_display_dialog_scene 與 fd2_wait_for_input_dialog_with_blink 內。依據：00035572, 000355fb, 00035621-00035633

## 計算類函式
- 否：依背包是否已滿顯示固定的文字頁，否則以格事件編號查 5 項道具 ID 表把道具放進背包，不計算遊戲數值。依據：0003554b, 000355b6, 00035610

## 痕跡候選
- 道具 ID 表只有 5 項（框架 −0x14～−0x10），索引是 fd2_read_tile_attribute_at_pos 寫出的格事件編號（0～0x1F），讀表前沒有範圍檢查，索引大於 4 時讀到表外的框架與入口以上的堆疊位置。依據：000355af, 000355b6, 00035606
- fd2_add_item_to_inventory 的回傳值（背包已滿時 −1）沒有被檢查；背包已滿已在 0x3554B 先判斷。依據：00035610, 00035615, 0003554b

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 8 byte 的格屬性輸出區塊：0x35598 MOV EAX,ESP（ESP 為入口 −0x1C）後推入，以第 3 個參數傳給 fd2_read_tile_attribute_at_pos；本函式只讀回 +2 word 的低 byte（框架 −0x1A，格事件編號）。依據：00035598, 0003559a, 000355a7, 000355af
