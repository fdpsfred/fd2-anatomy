# fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035c79-00035c7e | src/field/chevt2.c:1218-1219 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`。參數是事件處理表 0x51B91 第 0x4B 項的單一 dword cdecl 參數，由呼叫端（0x19518 `ADD ESP,4`）清除，結尾 `RET` 不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00035c83-00035c9c | src/field/chevt2.c:1220 | 行為相同 | `[ESP+4]` 是入口 +4 的參數；`SHL 2`、`ADD`、`SHL 4` 得索引 ×0x50（`runtime_char` 大小），加上 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）得元素位址，`CMP byte [EAX+6],0` 讀 `team`（uint8）與 `TEAM_ENEMY`（0）比，`JZ` 到 0x35D5F 的 `RET`：等於敵方時整個跳過，與 `&&` 第一項為假時不做任何事相同；只比相等，沒有號性問題 |
| 00035ca2-00035cac | src/field/chevt2.c:1221 | 行為相同 | `[0x53AD5]`（`data_fd2_field_map_tile_event_consumed_flags_ptr`）+0x11 的 byte 與 0 比，`JNZ` 到 `RET`；`&&` 的第二項在第一項為真之後才求值，與 asm 的順序相同 |
| 00035cb2-00035cb9 | src/field/chevt2.c:1222 | 行為相同 | EAX 仍是元素位址，`MOVZX EDX,byte [EAX+8]` 零擴展讀 `char_id`（uint8）與 9（`CHAR_YUNI`）比，`JZ 0x35D08` 走悠妮路徑；src/ 的 `!=` 為真時進入非悠妮的區塊，分支方向相同，只比相等 |
| 00035cbb-00035cc5 | src/field/chevt2.c:1223-1224 | 行為相同 | `MOVZX EAX,byte [EAX+7]` 零擴展讀 `form_id` 推入，`CALL 0x1956B`（`fd2_dialog_open_speaker_portrait`）、`ADD ESP,4`；與 src/ 把 uint8 欄位轉成 `uint32` 傳入相同，回傳值不使用 |
| 00035cc8-00035cec | src/field/chevt2.c:1225-1227 | 行為相同 | 由右到左推入第 9 到第 2 個參數：1（`blink_flag`）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA951F（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` = 0xA0000 + 119×0x140 + 95）、0（段落編號，依 `param_fd2_display_dialog_scene_1` 保留字面值），再推 `[0x53A79]`（`data_fd2_current_chapter_text_ptr`）當第 1 個參數，`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24`；與 src/ 的實參依序相同，回傳值不使用 |
| 00035cef-00035cf6 | src/field/chevt2.c:1228 | 行為相同 | `PUSH 0`、`CALL 0x16559`（`fd2_paint_portrait_to_dialog_area`）、`ADD ESP,4`，回傳值不使用 |
| 00035cf9-00035d00 | src/field/chevt2.c:1229 | 行為相同 | `PUSH 0`、`CALL 0x16C57`（`fd2_wait_for_input_dialog_with_blink`）、`ADD ESP,4`，回傳的掃描碼不使用 |
| 00035d03 | src/field/chevt2.c:1230-1231 | 行為相同 | `JMP 0x196CB`（`fd2_close_battle_dialog_with_slide_out` 的入口）：本函式沒有要還原的暫存器或堆疊配置，所以呼叫後返回由編譯器合併成尾跳躍，callee 的 `RET` 直接回到本函式的呼叫者；呼叫一次、沒有參數、之後不再做任何事，與 src/ 的呼叫加 `return` 相同。旗標第 0x11 項在這條路徑不寫入 |
| 00035d08-00035d2c | src/field/chevt2.c:1234-1235 | 行為相同 | 推入同一組參數，差別是第 3 個參數 0xA0000（`SCREEN_BASE`）與第 2 個參數 1（段落編號，保留字面值）；`CALL 0x15F84`、`ADD ESP,0x24`，與 src/ 的實參依序相同，回傳值不使用 |
| 00035d2f-00035d34 | src/field/chevt2.c:1236 | 行為相同 | 呼叫後重新讀 `[0x53AD5]`，`MOV byte [EAX+0x11],1`；byte 寫入，與 src/ 的 `uint8` 寫入相同 |
| 00035d38-00035d45 | src/field/chevt2.c:1237-1238 | 行為相同 | `MOV DL,[0x53BEF]` 讀 `data_fd2_battle_turn_counter` 的低 byte，`INC DL` 以 8 bit 加 1，寫到 `[0x53A55]`（`data_fd2_tile_event_data_table_ptr`）+6，即 `turn_events[1].turn`（回合事件表從 +3 起每項 3 byte）；src/ 的 `(uint8)(... + 1)` 截成 8 bit，結果的低 byte 相同 |
| 00035d48-00035d4d | src/field/chevt2.c:1239 | 行為相同 | 重新讀 `[0x53AD5]`，`MOV byte [EAX+0x10],4`；4 是 handler_4a 下一次載入的出場群組，依資料物件紀錄保留字面值 |
| 00035d51-00035d5c | src/field/chevt2.c:1240-1241 | 行為相同 | 讀 `[0x53A55]`，`MOV DL,[0x53BEF]` 讀回合計數低 byte 不加 1，寫到 +3，即 `turn_events[0].turn`；與 src/ 的 `(uint8)data_fd2_battle_turn_counter` 相同。寫入的順序（+0x11、+6、+0x10、+3）與 src/ 的敘述順序相同 |
| 00035d5f | src/field/chevt2.c:1242-1243 | 行為相同 | 敵方、已觸發與悠妮路徑都到這個 `RET`，沒有回傳值，與 `void` 函式結束相同 |
